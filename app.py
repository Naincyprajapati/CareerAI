from flask import Flask, render_template, request
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from PyPDF2 import PdfReader

app = Flask(__name__)
app.secret_key = "careerai_secret_key"


# Database connection
def get_db():
    conn = sqlite3.connect("careerai.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        skills = request.form.get("skills", "")
        skills = [s.strip().lower() for s in skills.split(",") if s.strip()]

        jobs = {
            "Python Developer": ["python", "sql", "git"],
            "Java Developer": ["java", "sql", "oops"],
            "Data Analyst": ["python", "sql", "excel", "power bi"],
            "Web Developer": ["html", "css", "javascript"],
            "Machine Learning Engineer": ["python", "machine learning", "pandas"]
        }

        recommendations = []

        for job, required_skills in jobs.items():

            matched = [s for s in required_skills if s in skills]
            missing = [s for s in required_skills if s not in skills]

            if matched:
                recommendations.append({
                    "job": job,
                    "matched": matched,
                    "missing": missing
                })

        return render_template(
            "result.html",
            skills=skills,
            recommendations=recommendations
        )

    return render_template("index.html")

@app.route('/resume')
def resume():
    return render_template('resume.html')
@app.route('/analyze-resume', methods=['POST'])
def analyze_resume():

    file = request.files['resume']

    reader = PdfReader(file)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    text = text.lower()

    skills_list = [
        "python", "java", "c", "c++", "sql",
        "html", "css", "javascript", "flask",
        "django", "machine learning", "pandas",
        "numpy", "excel", "power bi", "aws",
        "docker", "git", "linux"
    ]

    detected_skills = []

    for skill in skills_list:
        if skill in text:
            detected_skills.append(skill)

    return render_template(
        "resume_result.html",
        skills=detected_skills
    )
@app.route('/features')
def features():
    return render_template('features.html')
if __name__ == "__main__":
    create_table()
    app.run(debug=True) 