from flask import Flask, render_template, request, redirect, url_for, session
import pickle
import sqlite3
import requests
import os
import pickle
import sqlite3
import uuid
from dotenv import load_dotenv
from PyPDF2 import PdfReader

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
def fetch_google_jobs(skills,city=""):
    params = {
        "engine": "google_jobs",
        "q": skills + " jobs",
        "location": city if city else "India",
        "api_key": SERPAPI_KEY
    }

    try:
        response = requests.get(
            "https://serpapi.com/search.json",
            params=params,
            timeout=30
        )

        print("API STATUS:", response.status_code)

        response.raise_for_status()

        data = response.json()

        print("API RESPONSE:", data)

        if "error" in data:
            print("SERPAPI ERROR:", data["error"])
            return []

        jobs = data.get("jobs_results", [])

        print("TOTAL JOBS FOUND:", len(jobs))

        return jobs

    except requests.RequestException as e:
        print("GOOGLE JOBS ERROR:", e)
        return []

app = Flask(__name__)
# Load Machine Learning Model

MODEL_PATH = os.path.join(app.root_path, "career_model.pkl")

with open(MODEL_PATH, "rb") as file:
    ml_model = pickle.load(file)

app.secret_key = os.getenv("FLASK_SECRET_KEY", "careerai-dev-secret-key")

def init_db():
    conn = sqlite3.connect("careerai.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS saved_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            job_key TEXT NOT NULL,
            title TEXT,
            company TEXT,
            location TEXT,
            via TEXT,
            description TEXT,
            apply_link TEXT,
            share_link TEXT,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, job_key)
        )
    """)

    conn.commit()
    conn.close()


init_db()

def get_user_id():
    if "user_id" not in session:
        session["user_id"] = str(uuid.uuid4())
    return session["user_id"]

@app.route("/")
def home():
  return render_template("index.html")

@app.route("/get-started")
def get_started():
    return render_template("features.html")
@app.route("/skill-gap", methods=["GET", "POST"])
def skill_gap():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        skills = request.form.get("skills", "").strip()
        role = request.form.get("role", "").strip()

        if not skills:
            return render_template(
                "skill_gap.html",
                error="Please enter your skills."
            )

        # First step: Search Google career roles
        if not role:

            career_roles = fetch_career_roles(skills)

            return render_template(
                "skill_gap.html",
                career_roles=career_roles,
                name=name,
                skills=skills
            )

        # Second step: Analyze selected career
        required = career_skills.get(role)

        if required is None:
            return render_template(
                "skill_gap.html",
                error="This career role is not supported for analysis yet.",
                career_roles=fetch_career_roles(skills),
                name=name,
                skills=skills
            )

        user_skills = [
            s.strip().lower()
            for s in skills.split(",")
            if s.strip()
        ]

        matched = [
            s for s in required
            if s.lower() in user_skills
        ]

        missing = [
            s for s in required
            if s.lower() not in user_skills
        ]

        percentage = round(
            len(matched) / len(required) * 100
        ) if required else 0

        recommendation = (
            "You should learn: " + ", ".join(missing)
            if missing else
            "Congratulations! You have all required skills."
        )

        result = {
            "name": name,
            "role": role,
            "career": role,
            "percentage": percentage,
            "matched": matched,
            "missing": missing,
            "recommendation": recommendation
        }

        return render_template(
            "skill_result.html",
            result=result
        )

    return render_template(
        "skill_gap.html",
        career_roles=[]
    )


@app.route("/job-recommendation")
def job_recommendation():
    return render_template("job_intro.html")


@app.route("/how-it-works")
def how_it_works():
    return render_template("how_it_works.html")


@app.route("/jobs", methods=["GET", "POST"])
def jobs():
    print("JOBS ROUTE HIT:", request.method)
    if request.method == "POST":
        skills = request.form.get("skills", "").strip()
        city = request.form.get("city", "").strip()

        if not skills:
            return render_template(
                "jobs.html",
                error="Please enter your skills.",
                searched_skills=skills,
                searched_city=city
            )

        jobs_list = fetch_google_jobs(skills, city)
        print("SEARCHED SKILLS:", skills)
        print("JOBS RECEIVED:", len(jobs_list))

        return render_template(
            "jobs.html",
            jobs=jobs_list,
            searched_skills=skills,
            searched_city=city
        )

    return render_template("jobs.html")

@app.route("/save-job", methods=["POST"])
def save_job():
    user_id = get_user_id()

    title = request.form.get("title")
    company = request.form.get("company")
    location = request.form.get("location")
    via = request.form.get("via")
    description = request.form.get("description")
    apply_link = request.form.get("apply_link")
    share_link = request.form.get("share_link")

    job_key = share_link or f"{title}|{company}|{location}"

    conn = sqlite3.connect("careerai.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO saved_jobs (user_id, job_key, title, company, location, via, description, apply_link, share_link)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, job_key, title, company, location, via, description, apply_link, share_link))

    conn.commit()
    conn.close()

    return redirect(request.referrer or url_for("jobs"))

@app.route("/saved-jobs")
def saved_jobs():
    user_id = get_user_id()

    conn = sqlite3.connect("careerai.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM saved_jobs
        WHERE user_id = ?
        ORDER BY saved_at DESC
    """, (user_id,))

    jobs_list = cursor.fetchall()
    conn.close()

    return render_template("saved_jobs.html", jobs=jobs_list)

@app.route("/delete-saved-job/<int:job_id>", methods=["POST"])
def delete_saved_job(job_id):

    user_id = get_user_id()

    conn = sqlite3.connect("careerai.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM saved_jobs
        WHERE id = ? AND user_id = ?
    """, (job_id, user_id))

    conn.commit()
    conn.close()

    return redirect(url_for("saved_jobs"))

@app.route("/resume-analyzer", methods=["GET", "POST"])
def resume_analyzer():

    if request.method == "POST":

        file = request.files.get("resume")

        if not file or file.filename == "":
            return "Please upload your resume PDF"

        if not file.filename.lower().endswith(".pdf"):
            return "Please upload PDF format only"

        try:
            # Step 1: Read PDF
            pdf = PdfReader(file)

            # Step 2: Extract text
            resume_text = ""

            for page in pdf.pages:
                resume_text += page.extract_text() or ""

            if not resume_text.strip():
                return render_template(
                "resume.html",
                 error="No readable text found in PDF. Please upload a readable PDF."
    )


            print("Resume Text:", resume_text)

            # Step 3: Detect Skills

            skill_list = [
    "Python", "Java", "C++", "SQL",
    "HTML", "CSS", "JavaScript",
    "Flask", "Django", "Machine Learning",
    "Data Analysis", "Excel", "Power BI",
    "AWS", "Git", "Pandas",
    "TensorFlow", "Deep Learning", "NLP",
    "Scikit-learn", "Statistics", "Tableau",
    "Spring Boot", "OOP", "Hibernate",
    "REST API", "Docker", "Linux",
    "Kubernetes", "Jenkins", "EC2",
    "S3", "React", "Bootstrap",
    "Neural Networks"
]

            detected_skills = []

            for skill in skill_list:
             if skill.lower() in resume_text.lower():
              detected_skills.append(skill)

     # Job Skills Database

            job_skills = {

                "Software Developer": [
                    "Python", "Java", "C++", "SQL", "OOP",
                    "Git"
                ],

                "C++ Developer": [
                    "C++", "OOP", "SQL", "Git"
                ],

                "Cloud Support Engineer": [
                    "AWS", "Linux", "SQL", "Git", "EC2"
                ],

                "Full Stack Developer": [
                    "HTML", "CSS", "JavaScript",
                    "Python", "SQL", "React"
                ],

                "Python Developer": [
                    "Python", "SQL", "Flask", "Django"
                ],

                "Backend Developer": [
                    "Python", "SQL", "Flask",
                    "REST API", "Git"
                ],

                "Data Engineer": [
                    "Python", "SQL", "AWS",
                    "Pandas", "Linux"
                ],

                "Cloud Engineer": [
                    "AWS", "Linux", "Docker",
                    "Kubernetes", "EC2"
                ],

                "Java Developer": [
                    "Java", "OOP", "SQL",
                    "Spring Boot", "Hibernate"
                ],

                "Data Analyst": [
                    "Python", "SQL", "Excel",
                    "Power BI", "Statistics"
                ],

                "AI Engineer": [
                    "Python", "Machine Learning",
                    "Deep Learning", "NLP"
                ],

                "DevOps Engineer": [
                    "Linux", "Docker", "Jenkins",
                    "Kubernetes", "AWS"
                ],

                "Machine Learning Engineer": [
                    "Python", "Machine Learning",
                    "Pandas", "TensorFlow",
                    "Scikit-learn", "Deep Learning", "NLP"
                ],

                "Web Developer": [
                    "HTML", "CSS", "JavaScript",
                    "Bootstrap", "Flask"
                ],

                "Frontend Developer": [
                    "HTML", "CSS", "JavaScript",
                    "React", "Bootstrap"
                ]
            }


            # Step 4: ML Job Role Prediction

            predicted_role = None
            job_recommendations = []

            if detected_skills:

                skills_text = " ".join(detected_skills)

                predicted_role = ml_model.predict([skills_text])[0]

                detected_lower = [
                    skill.lower() for skill in detected_skills
                ]

                # Calculate Career Matches

                for role, required_skills in job_skills.items():

                    matched_skills = [
                        skill for skill in required_skills
                        if skill.lower() in detected_lower
                    ]

                    missing_skills = [
                        skill for skill in required_skills
                        if skill.lower() not in detected_lower
                    ]

                    match_percentage = round(
                        (len(matched_skills) / len(required_skills)) * 100,
                        2
                    )

                    if match_percentage > 0:

                        job_recommendations.append({

                            "role": role,

                            "match_percentage": match_percentage,

                            "matched_skills": matched_skills,

                            "missing_skills": missing_skills,

                            "is_predicted": role == predicted_role

                        })

                # Sort by highest matching skills

                job_recommendations.sort(
                    key=lambda x: x["match_percentage"],
                    reverse=True
                )


            # Step 5: Display Result

            return render_template(
                "resume_result.html",
                skills=detected_skills,
                predicted_role=predicted_role,
                job_recommendations=job_recommendations
            )



        except Exception as e:

            print("Resume Error:", e)

            return f"Error analyzing resume: {str(e)}"

    return render_template("resume.html")

            

    

if __name__ == "__main__":
   app.run(debug=True)