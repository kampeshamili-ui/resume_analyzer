from flask import Flask, render_template, request
from docx import Document
from PyPDF2 import PdfReader
import re
from collections import Counter

app = Flask(__name__)

# --- Resume Parsing ---
def extract_text_from_docx(path):
    doc = Document(path)
    return " ".join([para.text for para in doc.paragraphs])

def extract_text_from_pdf(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + " "
    return text

# --- Keyword Extraction ---
def extract_keywords(text):
    words = re.findall(r'\b\w+\b', text.lower())
    return Counter(words)

def score_resume(resume_text, job_description):
    resume_words = extract_keywords(resume_text)
    job_words = extract_keywords(job_description)
    overlap = sum((resume_words & job_words).values())
    total_keywords = sum(job_words.values())
    score = (overlap / total_keywords) * 100 if total_keywords > 0 else 0
    return round(score, 2), list((resume_words & job_words).keys())

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # If resume upload for analysis
        if "resume" in request.files and request.files["resume"].filename != "":
            resume_file = request.files["resume"]
            job_description = request.form.get("job_description", "")

            if resume_file.filename.endswith(".docx"):
                resume_file.save("uploaded.docx")
                resume_text = extract_text_from_docx("uploaded.docx")
            elif resume_file.filename.endswith(".pdf"):
                resume_file.save("uploaded.pdf")
                resume_text = extract_text_from_pdf("uploaded.pdf")
            else:
                return "Unsupported file format"

            score, matched_keywords = score_resume(resume_text, job_description)
            return f"""
                <h2>Analysis Results</h2>
                <p><strong>Match Score:</strong> {score}%</p>
                <p><strong>Matched Keywords:</strong> {', '.join(matched_keywords)}</p>
                <a href="/">Back</a>
            """

        # If resume builder form
        else:
            name = request.form.get("name")
            email = request.form.get("email")
            phone = request.form.get("phone")
            skills = request.form.get("skills").split(",")
            experience = request.form.get("experience")
            education = request.form.get("education")
            template_choice = request.form.get("template")

            return render_template(
                f"{template_choice}.html",
                name=name,
                email=email,
                phone=phone,
                skills=skills,
                experience=experience,
                education=education
            )

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
