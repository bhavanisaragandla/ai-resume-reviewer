from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import os
from skills_matcher import extract_keywords
from matcher import match_skills
from resume_parser import extract_resume_text
from database import get_connection

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# HOME
@app.route('/')
def index():
    return render_template('index.html')


# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        user = cursor.fetchone()

        
        return redirect(url_for('upload'))

    return render_template('login.html')


# UPLOAD PAGE
@app.route('/upload')
def upload():
    return render_template('upload.html')


# ANALYZE
@app.route('/analyze', methods=['POST'])
def analyze():

    conn = get_connection()
    cursor = conn.cursor()

    # clear old results (optional)
    cursor.execute("DELETE FROM candidates")
    conn.commit()

    files = request.files.getlist('resumes')
    job_desc = request.form.get('jd')
    skills = request.form.get('skills')

    job_text = (job_desc or "") + " " + (skills or "")
    job_keywords = extract_keywords(job_text)

    for file in files:

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        resume_text = extract_resume_text(open(filepath, "rb"))
        resume_skills = extract_keywords(resume_text)

        matched, score = match_skills(resume_skills, job_keywords)

        missing = list(set(job_keywords) - set(matched))
        status = "Shortlisted" if score >= 60 else "Rejected"

        cursor.execute("""
            INSERT INTO candidates
            (filename, score, matched_skills, missing_skills, status)
            VALUES (%s,%s,%s,%s,%s)
                       """, (
            file.filename,
            score,
            ", ".join(matched),
            ", ".join(missing),
            status
        ))

    conn.commit()

    # FETCH RESULTS
    cursor.execute("SELECT * FROM candidates ORDER BY score DESC")
    data = cursor.fetchall()

    results = []
    for row in data:
        results.append({
            "name": row[1],
            "score": row[2],
            "matched_skills": row[3].split(", ") if row[3] else [],
            "missing_skills": row[4].split(", ") if row[4] else [],
            "shortlisted": row[5] == "Shortlisted"
        })

    total = len(results)
    shortlisted = len([r for r in results if r['shortlisted']])
    rejected = total - shortlisted
    top_score = results[0]['score'] if total > 0 else 0

    return render_template(
        "result.html",
        results=results,
        total=total,
        shortlisted=shortlisted,
        rejected=rejected,
        top_score=top_score
    )


# VIEW RESUME
@app.route('/view/<filename>')
def view_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


# DOWNLOAD RESUME
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True)