from flask import Flask, render_template, request, redirect, url_for, session
import requests
import os
import sqlite3
import uuid

from dotenv import load_dotenv
load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
print("SerpAPI Key Loaded:", bool(SERPAPI_KEY))
def fetch_google_jobs(skills, city=""):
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
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        return data.get("jobs_results", [])

    except requests.RequestException as e:
        print("Google Jobs API Error:", e)
        return []

app = Flask(__name__)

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


@app.route("/job-recommendation")
def job_recommendation():
    return render_template("job_intro.html")


@app.route("/how-it-works")
def how_it_works():
    return render_template("how_it_works.html")


@app.route("/jobs", methods=["GET", "POST"])
def jobs():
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
    return render_template("resume.html")

if __name__ == "__main__":
   app.run(debug=True)