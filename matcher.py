from nltk.corpus import wordnet
import nltk

nltk.download('wordnet')
nltk.download('omw-1.4')

def get_synonyms(word):
    synonyms = set()
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            synonyms.add(lemma.name().lower().replace("_", " "))
    return synonyms

def match_skills(resume_skills, job_keywords):
    matching = []

    for keyword in job_keywords:
        if keyword in resume_skills:
            matching.append(keyword)
        else:
            synonyms = get_synonyms(keyword)
            if any(s in resume_skills for s in synonyms):
                matching.append(keyword)

    percentage = (len(matching) / len(job_keywords)) * 100 if job_keywords else 0

    return matching, round(percentage, 2)