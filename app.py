from flask import Flask, render_template, request
import requests
import os
import pickle
with open("career_model.pkl", "rb") as file:
    ml_model = pickle.load(file)
from PyPDF2 import PdfReader
from dotenv import load_dotenv
load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
# Required Skills for Each Job Role

job_skills = {

    "Data Analyst": [
        "Python", "SQL", "Pandas", "Excel",
        "Power BI", "Statistics"
    ],

    "Machine Learning Engineer": [
        "Python", "Machine Learning", "TensorFlow",
        "Deep Learning", "NLP", "Scikit-learn",
        "Pandas"
    ],

    "Java Developer": [
        "Java", "Spring Boot", "SQL",
        "OOP", "Hibernate", "REST API"
    ],

    "Python Developer": [
        "Python", "Flask", "Django",
        "REST API", "SQL", "Git"
    ],

    "Cloud Engineer": [
        "AWS", "Docker", "Linux", "EC2", "S3"
    ],

    "DevOps Engineer": [
        "Docker", "Kubernetes", "AWS",
        "Git", "Linux", "Jenkins"
    ],

    "Web Developer": [
        "HTML", "CSS", "JavaScript",
        "React", "Bootstrap"
    ]
}

def fetch_google_jobs(skills):
    params = {
        "engine": "google_jobs",
        "q": skills + " jobs",
        "location": "India",
        "api_key": SERPAPI_KEY
    }

    try:
        response = requests.get(
            "https://serpapi.com/search.json",
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        return data.get("jobs_results", [])

    except requests.RequestException as e:
        print("Google Jobs API Error:", e)
        return []

app = Flask(__name__)
# Load Machine Learning Model

MODEL_PATH = os.path.join(app.root_path, "career_model.pkl")

with open(MODEL_PATH, "rb") as file:
    ml_model = pickle.load(file)

@app.route("/")
def home():
  return render_template("index.html")

@app.route("/get-started")
def get_started():
    return render_template("features.html")


@app.route("/jobs", methods=["GET", "POST"])
def jobs():
    if request.method == "POST":
        skills = request.form.get("skills", "").strip()

        if not skills:
            return render_template(
                "jobs.html",
                error="Please enter your skills."
            )

        jobs_list = fetch_google_jobs(skills)

        return render_template(
            "jobs.html",
            jobs=jobs_list,
            searched_skills=skills
        )

    return render_template("jobs.html")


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
                return "No readable text found in PDF"

            print("Resume Text:", resume_text)

            # Step 3: Detect Skills
            skill_list = [
    "Python",
    "Java",
    "C++",
    "SQL",
    "HTML",
    "CSS",
    "JavaScript",
    "Flask",
    "Django",
    "Machine Learning",
    "Data Analysis",
    "Excel",
    "Power BI",
    "AWS",
    "Git",
    "Pandas",
    "TensorFlow",
    "Deep Learning",
    "NLP",
    "Scikit-learn",
    "Statistics",
    "Tableau",
    "Spring Boot",
    "OOP",
    "Hibernate",
    "REST API",
    "Docker",
    "Linux",
    "Kubernetes",
    "Jenkins",
    "EC2",
    "S3",
    "React",
    "Bootstrap",
    "Neural Networks"
]

            detected_skills = []

            for skill in skill_list:
             if skill.lower() in resume_text.lower():
                detected_skills.append(skill)

         # ML Job Role Prediction
            predicted_role = None
            job_recommendations = []
 
            if detected_skills:

               skills_text = " ".join(detected_skills)

         # Existing ML Prediction
            predicted_role = ml_model.predict([skills_text])[0]

         # Convert detected skills into lowercase
            detected_lower = [
        s.lower() for s in detected_skills
    ]

         # Multiple Job Recommendations
            for role, required_skills in job_skills.items():

             matched_skills = [
            skill for skill in required_skills
            if skill.lower() in detected_lower
        ]

            missing_skills = [
            skill for skill in required_skills
            if skill.lower() not in detected_lower
        ]

            if required_skills:

             match_percentage = round(
                len(matched_skills) / len(required_skills) * 100,
                2
            )

            job_recommendations.append({
                "role": role,
                "match_percentage": match_percentage,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills
            })

          # Highest matching jobs first
            job_recommendations.sort(
        key=lambda x: x["match_percentage"],
        reverse=True
    )

          # Show top 6 jobs
            job_recommendations = job_recommendations[:6]


         # Show Result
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

            

    return render_template("resume.html")

if __name__ == "__main__":
   app.run(debug=True)