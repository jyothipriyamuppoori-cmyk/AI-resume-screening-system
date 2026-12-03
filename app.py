from flask import Flask, render_template_string, request
from matcher import evaluate_resume, parse_skills
from parser import extract_resume_text

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>AI Resume Screening System</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 920px; margin: 30px auto; padding: 0 16px; background: #f8fafc; color: #0f172a; }
    textarea, input[type=text] { width: 100%; padding: 10px; margin: 8px 0 16px; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
    button { background: #2563eb; color: white; border: none; padding: 12px 20px; border-radius: 6px; cursor: pointer; font-size: 15px; }
    button:hover { background: #1d4ed8; }
    table { width: 100%; border-collapse: collapse; margin-top: 24px; background: white; }
    th, td { border: 1px solid #e2e8f0; padding: 10px; text-align: left; }
    th { background: #eff6ff; }
    .error { color: #b91c1c; background: #fef2f2; padding: 10px; border-radius: 6px; margin-top: 12px; }
  </style>
</head>
<body>
  <h1>AI Resume Screening System</h1>
  <form method="POST" enctype="multipart/form-data">
    <label><b>Job Description</b></label>
    <textarea name="job_description" rows="5" placeholder="Paste job description here..." required>{{ job_description }}</textarea>

    <label><b>Required Skills (comma separated)</b></label>
    <input type="text" name="skills" value="{{ skills }}" placeholder="python, machine learning, sql, html, css">

    <label><b>Upload Resumes (PDF, DOCX, or TXT)</b></label><br>
    <input type="file" name="resumes" accept=".pdf,.docx,.txt" multiple required><br><br>

    <button type="submit">Screen Resumes</button>
  </form>

  {% for err in errors %}
    <div class="error">{{ err }}</div>
  {% endfor %}

  {% if results %}
    <h2>Ranked Candidates</h2>
    <table>
      <tr>
        <th>Rank</th>
        <th>File</th>
        <th>Match Score (%)</th>
        <th>TF-IDF Similarity (%)</th>
        <th>Skill Match (%)</th>
        <th>Matched Skills</th>
        <th>Missing Skills</th>
      </tr>
      {% for row in results %}
      <tr>
        <td>{{ loop.index }}</td>
        <td>{{ row.filename }}</td>
        <td><b>{{ row.final_score }}%</b></td>
        <td>{{ row.semantic_score }}%</td>
        <td>{{ row.skill_score }}%</td>
        <td>{{ ", ".join(row.matched_skills) or "None" }}</td>
        <td>{{ ", ".join(row.missing_skills) or "None" }}</td>
      </tr>
      {% endfor %}
    </table>
  {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    job_description = ""
    skills_raw = ""
    results = []
    errors = []

    if request.method == "POST":
        job_description = request.form.get("job_description", "").strip()
        skills_raw = request.form.get("skills", "").strip()
        files = request.files.getlist("resumes")
        required_skills = parse_skills(skills_raw)

        for f in files:
            if not f or not f.filename:
                continue
            try:
                text = extract_resume_text(f.filename, f.read())
                if not text:
                    errors.append(f"No readable text found in {f.filename}.")
                    continue
                metrics = evaluate_resume(job_description, text, required_skills)
                results.append({
                    "filename": f.filename,
                    **metrics,
                })
            except Exception as exc:
                errors.append(f"Error reading {f.filename}: {exc}")

        results.sort(key=lambda x: x["final_score"], reverse=True)

    return render_template_string(
        HTML_PAGE,
        job_description=job_description,
        skills=skills_raw,
        results=results,
        errors=errors,
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
