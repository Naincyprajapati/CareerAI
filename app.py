from flask import Flask, render_template, request, redirect, url_for, session
import pickle
import sqlite3
import uuid
import requests
import os
import pickle
import sqlite3
import uuid
from dotenv import load_dotenv
<<<<<<< Updated upstream
from PyPDF2 import PdfReader
=======
from pypdf import PdfReader
>>>>>>> Stashed changes

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
def fetch_google_jobs(skills):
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

# Required skills for different career roles

career_skills = {

    "Python Developer": [
        "Python", "OOP", "DSA", "SQL", "MySQL",
        "Flask", "Django", "Git", "GitHub",
        "REST API", "JSON", "NumPy", "Pandas",
        "Pytest", "Debugging", "Data Structures",
        "Algorithms", "File Handling", "Exception Handling"
    ],

    "Web Developer": [
        "HTML", "CSS", "JavaScript", "Bootstrap",
        "Responsive Design", "React", "Angular",
        "Vue.js", "Node.js", "Express.js",
        "PHP", "Python", "Flask", "Django",
        "REST API", "Git", "GitHub", "JSON",
        "Web Design", "DOM"
    ],

    "Data Analyst": [
        "Python", "SQL", "Excel", "Advanced Excel",
        "Statistics", "Probability", "Pandas",
        "NumPy", "Power BI", "Tableau",
        "Data Visualization", "Matplotlib",
        "Seaborn", "MySQL", "Data Cleaning",
        "Data Analysis", "Pivot Tables",
        "Dashboard", "Business Intelligence"
    ],

    "Machine Learning Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "Statistics", "Probability", "Pandas",
        "NumPy", "Scikit-learn", "TensorFlow",
        "PyTorch", "Neural Networks", "NLP",
        "Computer Vision", "Feature Engineering",
        "Data Preprocessing", "Model Training",
        "Model Evaluation", "Matplotlib",
        "MLOps", "SQL"
    ],

    "Full Stack Developer": [
        "HTML", "CSS", "JavaScript", "React",
        "Angular", "Node.js", "Express.js",
        "Python", "Flask", "Django", "SQL",
        "MySQL", "MongoDB", "REST API",
        "Git", "GitHub", "Bootstrap", "JSON",
        "Frontend Development", "Backend Development",
        "Responsive Design", "Authentication"
    ],

    "Java Developer": [
        "Java", "Core Java", "Advanced Java",
        "OOP", "DSA", "SQL", "MySQL", "JDBC",
        "Hibernate", "Spring Boot", "Spring Framework",
        "Microservices", "REST API", "Maven",
        "Gradle", "Git", "GitHub", "JUnit",
        "Multithreading", "Collections Framework",
        "Exception Handling", "JSP", "Servlets"
    ],

    "Cloud Engineer": [
        "AWS", "Microsoft Azure", "Google Cloud",
        "Linux", "Networking", "Docker",
        "Kubernetes", "EC2", "S3", "IAM",
        "Terraform", "Cloud Computing", "CI/CD",
        "Cloud Security", "Load Balancing",
        "Virtual Machines", "Serverless Computing",
        "Monitoring", "Python", "Git"
    ],

    "Cyber Security Analyst": [
        "Networking", "Linux", "Python",
        "Cyber Security", "Ethical Hacking",
        "Cryptography", "Network Security",
        "SIEM", "Vulnerability Assessment",
        "Penetration Testing", "Firewall",
        "Incident Response", "Threat Intelligence",
        "Security Auditing", "Wireshark",
        "Nmap", "Kali Linux", "IDS",
        "IPS", "Security Monitoring"
    ],

    "Data Scientist": [
        "Python", "R", "Statistics", "Probability",
        "Machine Learning", "Deep Learning",
        "Pandas", "NumPy", "Matplotlib",
        "Seaborn", "SQL", "Scikit-learn",
        "TensorFlow", "PyTorch", "Tableau",
        "Power BI", "Data Visualization",
        "Feature Engineering", "Data Cleaning",
        "Predictive Modeling", "NLP",
        "Big Data", "Hypothesis Testing"
    ],

    "DevOps Engineer": [
        "Linux", "Docker", "Jenkins", "Kubernetes",
        "AWS", "Azure", "Git", "GitHub",
        "Terraform", "Ansible", "CI/CD",
        "Python", "Shell Scripting", "Bash",
        "Networking", "Monitoring", "Prometheus",
        "Grafana", "GitHub Actions", "Maven",
        "Nginx", "Infrastructure as Code",
        "Configuration Management"
    ],

    "AI Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "NLP", "TensorFlow", "PyTorch",
        "Neural Networks", "Scikit-learn",
        "Generative AI", "Large Language Models",
        "Computer Vision", "NumPy", "Pandas",
        "Hugging Face", "OpenAI API",
        "Prompt Engineering", "Transformers",
        "RAG", "LangChain", "Vector Database",
        "Model Deployment", "Fine Tuning"
    ],

    "Software Tester": [
        "Manual Testing", "Automation Testing",
        "Python", "Java", "Selenium", "Playwright",
        "API Testing", "Postman", "SQL", "JIRA",
        "Test Cases", "Bug Tracking",
        "Regression Testing", "SDLC", "STLC",
        "Functional Testing", "Non Functional Testing",
        "Performance Testing", "JMeter",
        "Test Automation", "Agile Testing"
    ],

    "Network Engineer": [
        "Networking", "CCNA", "TCP/IP", "Linux",
        "Routing", "Switching", "DNS", "DHCP",
        "LAN", "WAN", "Network Security",
        "VPN", "Firewall", "Subnetting",
        "OSI Model", "Cisco", "VLAN",
        "Wireless Networking", "IPv4", "IPv6",
        "Network Troubleshooting", "Wireshark"
    ],

    "Database Administrator": [
        "SQL", "MySQL", "Oracle", "PostgreSQL",
        "MongoDB", "Database Management",
        "Database Design", "Backup", "Recovery",
        "Indexing", "Database Security",
        "Performance Tuning", "Linux", "PL/SQL",
        "Database Administration", "Stored Procedures",
        "Triggers", "Normalization",
        "Query Optimization", "Replication",
        "Data Modeling", "Database Monitoring"
    ],

    "Android Developer": [
        "Java", "Kotlin", "Android Studio", "XML",
        "Firebase", "SQLite", "Jetpack Compose",
        "Android SDK", "REST API", "JSON",
        "Git", "GitHub", "Gradle",
        "Room Database", "Material Design",
        "Android UI", "MVVM Architecture",
        "Coroutines", "Retrofit",
        "App Development", "Activity Lifecycle",
        "RecyclerView", "Navigation Component"
    ]

}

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

        skills = request.form.get("skills", "").strip()
        role = request.form.get("role", "").strip()

        if not skills:
            return render_template(
                "skill_gap.html",
                error="Please enter your skills."
            )

        if not role or role not in career_skills:
            return render_template(
                "skill_gap.html",
                error="Please select a valid career role."
            )

        # Convert user skills into lowercase
        user_skills = [
            skill.strip().lower()
            for skill in skills.split(",")
            if skill.strip()
        ]

        # Get required skills
        required = career_skills[role]

        # Find matched skills
        matched = [
            skill for skill in required
            if skill.lower() in user_skills
        ]

        # Find missing skills
        missing = [
            skill for skill in required
            if skill.lower() not in user_skills
        ]

        # Calculate percentage
        percentage = round(
            len(matched) / len(required) * 100
        ) if required else 0

        # Generate recommendation
        recommendation = (
            "You should learn: " + ", ".join(missing)
            if missing else
            "Congratulations! You have all required skills."
        )

        result = {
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

    return render_template("skill_gap.html")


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

         # Convert detected skills to lowercase
            detected_lower = [
                skill.lower() for skill in detected_skills
            ]
            if detected_skills:

                skills_text = " ".join(detected_skills)

<<<<<<< Updated upstream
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
=======
             # ML Model Prediction
                predicted_role = ml_model.predict([skills_text])[0]


            # Calculate Career Matches 
            for role, required_skills in career_skills.items():

                matched_skills = [
                    skill for skill in required_skills
                    if skill.lower() in detected_lower
                ]

                missing_skills = [
                    skill for skill in required_skills
                    if skill.lower() not in detected_lower
                ]

                match_percentage = round(
                    (len(matched_skills) / len(required_skills)) * 100,2
                )

            job_recommendations.append({

                "role": role,

                "match_percentage": match_percentage,

                "matched_skills": matched_skills,

                "missing_skills": missing_skills,

                "is_predicted": role == predicted_role

            })

            # Sort by skill match percentage
            job_recommendations.sort(
                key=lambda x: x["match_percentage"],
                reverse=True
            )
>>>>>>> Stashed changes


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