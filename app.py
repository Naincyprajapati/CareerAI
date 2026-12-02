from flask import Flask, render_template, request
import requests
import os
from dotenv import load_dotenv
load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
print("SerpAPI Key Loaded:", bool(SERPAPI_KEY))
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

@app.route("/")
def home():
  return render_template("index.html")

@app.route("/get-started")
def get_started():
    return render_template("features.html")


@app.route("/job-recommendation")
def job_recommendation():
    return render_template("job_intro.html")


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
    return render_template("resume.html")

if __name__ == "__main__":
   app.run(debug=True)