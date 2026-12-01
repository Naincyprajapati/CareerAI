from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
  return render_template("index.html")

@app.route("/get-started")
def get_started():
  return render_template("features.html")

@app.route("/resume-analyzer")
def resume_analyzer():
  return render_template("resume.html")

if __name__ == "__main__":
   app.run(debug=True)