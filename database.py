import mysql.connector

# =========================
# CONNECT DATABASE
# =========================
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Bhavani@2006$",   # 🔁 change this
        database="ai_resume"        # 🔁 change this
    )

# =========================
# REGISTER USER
# =========================
def register_user(name, password):
    try:
        if not name or not password:
            return False

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO users (name, password) VALUES (%s, %s)"
        cursor.execute(query, (name, password))

        conn.commit()
        cursor.close()
        conn.close()

        return True

    except Exception as e:
        print("Register Error:", e)
        return False


# =========================
# CHECK LOGIN
# =========================
def check_login(name, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM users WHERE name=%s AND password=%s"
        cursor.execute(query, (name, password))

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        return user

    except Exception as e:
        print("Login Error:", e)
        return None


# =========================
# INSERT RESUME DATA
# =========================
def save_resume(file, analysis):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        insert_query = """
        INSERT INTO resumes 
        (name, score, matched_skills, missing_skills, shortlisted)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            file.filename,
            float(analysis.get("score", 0)),
            ", ".join(analysis.get("matched_skills", [])),
            ", ".join(analysis.get("missing_skills", [])),
            int(analysis.get("shortlisted", 0))
        )

        cursor.execute(insert_query, values)
        conn.commit()

        cursor.close()
        conn.close()

        return True

    except Exception as e:
        print("Resume Insert Error:", e)
        return False