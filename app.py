from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from groq import Groq
import os, json, re

app = Flask(__name__)
app.secret_key = "careercraft_secret_2025"

# ============================================================
#   PASTE YOUR GROQ API KEY BELOW (between the quotes)
#   Get it free from: https://console.groq.com
# ============================================================
GROQ_API_KEY = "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"
# ============================================================

client = Groq(api_key=GROQ_API_KEY)
MODEL  = "llama-3.1-8b-instant"

def ask_groq(system_msg, user_msg, max_tokens=2500):
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user",   "content": user_msg}
            ],
            max_tokens=max_tokens,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[GROQ ERROR] {e}")
        return None

def extract_json(text):
    if not text:
        return None
    text = re.sub(r"```json|```", "", text).strip()
    start = 9999
    if text.find('{') != -1:
        start = min(start, text.find('{'))
    if text.find('[') != -1:
        start = min(start, text.find('['))
    if start < 9999:
        text = text[start:]
    return json.loads(text)

# ── test your API key ────────────────────────────────────────
@app.route("/test-api")
def test_api():
    result = ask_groq("You are helpful.", "Reply with exactly: API KEY WORKS!")
    if result:
        return f"<h2 style='color:green;font-family:sans-serif'>✅ {result}</h2><p style='font-family:sans-serif'>Your Groq API key is working perfectly!</p><a href='/'>← Go Home</a>"
    return "<h2 style='color:red;font-family:sans-serif'>❌ API Key NOT working</h2><p style='font-family:sans-serif'>Open app.py and paste your correct Groq key</p>", 500

# ── pages ────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        session["user"] = {k: request.form.get(k, "") for k in
            ["name","age","class_year","college","branch",
             "skills","career_goal","location","work_pref","interests"]}
        return redirect(url_for("dashboard"))
    return render_template("profile.html")

@app.route("/dashboard")
def dashboard():
    if not session.get("user"): return redirect(url_for("profile"))
    return render_template("dashboard.html", user=session["user"])

@app.route("/career")
def career():
    if not session.get("user"): return redirect(url_for("profile"))
    return render_template("career.html", user=session["user"])

@app.route("/roadmap")
def roadmap():
    if not session.get("user"): return redirect(url_for("profile"))
    return render_template("roadmap.html", user=session["user"])

@app.route("/internships")
def internships():
    if not session.get("user"): return redirect(url_for("profile"))
    return render_template("internships.html", user=session["user"])

@app.route("/resume")
def resume():
    if not session.get("user"): return redirect(url_for("profile"))
    return render_template("resume.html", user=session["user"])

@app.route("/resources")
def resources():
    if not session.get("user"): return redirect(url_for("profile"))
    return render_template("resources.html", user=session["user"])

# ── AI APIs ──────────────────────────────────────────────────
@app.route("/api/career", methods=["POST"])
def api_career():
    u = session.get("user", {})
    system = """You are an expert career counselor for Indian college students.
Return ONLY a raw valid JSON object. No markdown, no backticks, no explanation.
Exact structure:
{
  "match_score": 75,
  "verdict": "You are 75% ready for your career goal. Focus on missing skills.",
  "next_step": "Start learning Python on CS50P this week.",
  "strengths": ["Good communication", "Basic Python"],
  "gaps": ["Need TensorFlow", "Need cloud skills"],
  "job_roles": [
    {
      "title": "Machine Learning Engineer",
      "match": 80,
      "salary": "6-18 LPA",
      "demand": "Very High",
      "description": "Build and deploy ML models for production systems.",
      "your_skills": ["Python"],
      "missing_skills": ["TensorFlow", "Docker"]
    }
  ]
}
Generate exactly 4 job_roles relevant to Indian job market."""
    prompt = f"Name:{u.get('name')} Goal:{u.get('career_goal')} Skills:{u.get('skills')} Branch:{u.get('branch')} Year:{u.get('class_year')} Interests:{u.get('interests')}"
    raw = ask_groq(system, prompt, 2000)
    if not raw:
        return jsonify({"error": "Groq API failed. Check your API key in app.py"}), 500
    try:
        return jsonify(extract_json(raw))
    except:
        return jsonify({"error": "AI response error. Click the button again!"}), 500

@app.route("/api/roadmap", methods=["POST"])
def api_roadmap():
    u = session.get("user", {})
    system = """You are a career mentor for Indian students.
Return ONLY raw valid JSON. No markdown, no backticks.
Exact structure:
{
  "goal": "AI Engineer",
  "total_weeks": 16,
  "phases": [
    {
      "phase": 1,
      "title": "Foundation",
      "weeks": "1-4",
      "color": "#8b5cf6",
      "emoji": "🏗️",
      "cards": [
        {
          "skill": "Python Programming",
          "level": "Beginner",
          "why": "Core language for AI and ML",
          "time": "2 weeks",
          "resources": [
            {"name": "CS50P Harvard Free", "url": "https://cs50.harvard.edu/python/", "type": "course"},
            {"name": "Python Docs", "url": "https://docs.python.org/3/tutorial/", "type": "docs"},
            {"name": "freeCodeCamp Python", "url": "https://www.youtube.com/watch?v=rfscVS0vtbw", "type": "video"}
          ]
        }
      ]
    }
  ]
}
Generate 4 phases with 3 cards each. Use real free resource URLs."""
    prompt = f"Goal:{u.get('career_goal')} Skills:{u.get('skills')} Branch:{u.get('branch')}"
    raw = ask_groq(system, prompt, 3000)
    if not raw:
        return jsonify({"error": "Groq API failed. Check your API key in app.py"}), 500
    try:
        return jsonify(extract_json(raw))
    except:
        return jsonify({"error": "AI response error. Click the button again!"}), 500

@app.route("/api/internships", methods=["POST"])
def api_internships():
    u = session.get("user", {})
    system = """You are an internship advisor for Indian students.
Return ONLY raw valid JSON. No markdown, no backticks.
Exact structure:
{
  "internships": [
    {
      "company": "Google",
      "role": "ML Intern",
      "type": "WFH",
      "location": "Remote",
      "stipend": "25000/month",
      "duration": "3 months",
      "skills_needed": ["Python", "ML"],
      "match": 85,
      "deadline": "April 30, 2025",
      "apply_url": "https://careers.google.com",
      "description": "Work on production ML systems with Google team."
    }
  ]
}
Generate 6 internships. Mix WFH and office. Use real Indian companies like Google, Microsoft, TCS, Infosys, Wipro, Flipkart, Zomato, CRED, startups."""
    prompt = f"Goal:{u.get('career_goal')} Skills:{u.get('skills')} Location:{u.get('location')} Pref:{u.get('work_pref')}"
    raw = ask_groq(system, prompt, 2000)
    if not raw:
        return jsonify({"error": "Groq API failed. Check your API key in app.py"}), 500
    try:
        return jsonify(extract_json(raw))
    except:
        return jsonify({"error": "AI response error. Click the button again!"}), 500

@app.route("/api/resume", methods=["POST"])
def api_resume():
    data = request.json or {}
    u = session.get("user", {})
    system = """You are a professional resume writer for Indian students.
Write an ATS-optimized resume in HTML with inline CSS only.
White background, black text, Georgia serif font, professional layout.
Sections: Header, Career Objective, Education, Technical Skills, Projects, Experience, Achievements.
Use bullet points starting with action verbs. Return ONLY the HTML."""
    prompt = f"""
Name: {data.get('name', u.get('name',''))}
Email: {data.get('email','')}
Phone: {data.get('phone','')}
LinkedIn: {data.get('links','')}
College: {data.get('college', u.get('college',''))}
Branch: {data.get('branch', u.get('branch',''))}
Year: {data.get('year', u.get('class_year',''))}
CGPA: {data.get('cgpa','')}
Career Goal: {data.get('goal', u.get('career_goal',''))}
Skills: {data.get('skills', u.get('skills',''))}
Projects: {data.get('projects','')}
Experience: {data.get('experience','')}
Achievements: {data.get('achievements','')}
"""
    html = ask_groq(system, prompt, 2500)
    if not html:
        return jsonify({"error": "Groq API failed. Check your API key in app.py"}), 500
    return jsonify({"html": html})

@app.route("/api/resources", methods=["POST"])
def api_resources():
    u = session.get("user", {})
    system = """You are a learning advisor for Indian students.
Return ONLY raw valid JSON. No markdown, no backticks.
Exact structure:
{
  "categories": [
    {
      "name": "Programming",
      "emoji": "💻",
      "color": "#8b5cf6",
      "resources": [
        {
          "title": "CS50P Python for Beginners",
          "platform": "Harvard edX",
          "url": "https://cs50.harvard.edu/python/",
          "type": "Free Course",
          "duration": "10 weeks",
          "level": "Beginner",
          "rating": 4.9,
          "description": "Best free Python course by Harvard."
        }
      ]
    }
  ]
}
Generate 5 categories with 3 resources each. ALL must be FREE with real working URLs from Coursera, edX, YouTube, Khan Academy, freeCodeCamp, NPTEL."""
    prompt = f"Goal:{u.get('career_goal')} Skills:{u.get('skills')} Branch:{u.get('branch')}"
    raw = ask_groq(system, prompt, 2500)
    if not raw:
        return jsonify({"error": "Groq API failed. Check your API key in app.py"}), 500
    try:
        return jsonify(extract_json(raw))
    except:
        return jsonify({"error": "AI response error. Click the button again!"}), 500

# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*55)
    print("  ✅  CareerCraft AI is starting...")
    print("  🌐  Open in browser: http://localhost:5000")
    print("  🔑  Test your API:   http://localhost:5000/test-api")
    print("="*55 + "\n")
    app.run(debug=True, port=5000)
