"""
Smart Resume Screening System
------------------------------
A Flask-based AI web application that automatically screens and ranks
candidate resumes against a given job description using NLP techniques
(text extraction, keyword/skill matching, and TF-IDF cosine similarity).

Author: <Your Name>
"""

import os
import re
import sqlite3
import datetime
from flask import Flask, render_template, request, jsonify, g
from werkzeug.utils import secure_filename

from resume_parser import extract_text_from_file, extract_candidate_info
from matcher import compute_match_scores

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
DB_PATH = os.path.join(BASE_DIR, "database.db")
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB total upload cap

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS screening_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT,
                job_description TEXT,
                created_at TEXT
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER,
                filename TEXT,
                candidate_name TEXT,
                email TEXT,
                phone TEXT,
                skills TEXT,
                years_experience REAL,
                match_score REAL,
                skill_score REAL,
                FOREIGN KEY (run_id) REFERENCES screening_runs (id)
            )
            """
        )
        db.commit()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/screen", methods=["POST"])
def screen_resumes():
    """
    Accepts a job description + a batch of resume files.
    Parses each resume, computes a match score against the JD,
    stores results, and returns a ranked JSON list.
    """
    job_title = request.form.get("job_title", "Untitled Position")
    job_description = request.form.get("job_description", "").strip()
    required_skills = request.form.get("required_skills", "")
    files = request.files.getlist("resumes")

    if not job_description:
        return jsonify({"error": "Job description is required."}), 400
    if not files:
        return jsonify({"error": "At least one resume file is required."}), 400

    skill_list = [s.strip().lower() for s in required_skills.split(",") if s.strip()]

    db = get_db()
    cur = db.execute(
        "INSERT INTO screening_runs (job_title, job_description, created_at) VALUES (?, ?, ?)",
        (job_title, job_description, datetime.datetime.utcnow().isoformat()),
    )
    run_id = cur.lastrowid

    results = []
    resume_texts = []
    parsed_meta = []

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{run_id}_{filename}")
            file.save(save_path)

            text = extract_text_from_file(save_path)
            info = extract_candidate_info(text, filename)
            resume_texts.append(text)
            parsed_meta.append((filename, info))

    if not resume_texts:
        return jsonify({"error": "No valid resume files (.pdf, .docx, .txt) were uploaded."}), 400

    scored = compute_match_scores(job_description, resume_texts, skill_list, parsed_meta)

    for item in scored:
        db.execute(
            """
            INSERT INTO candidates
            (run_id, filename, candidate_name, email, phone, skills, years_experience, match_score, skill_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                item["filename"],
                item["candidate_name"],
                item["email"],
                item["phone"],
                ",".join(item["matched_skills"]),
                item["years_experience"],
                item["match_score"],
                item["skill_score"],
            ),
        )
        results.append(item)
    db.commit()

    results.sort(key=lambda x: x["match_score"], reverse=True)
    for rank, r in enumerate(results, start=1):
        r["rank"] = rank

    return jsonify({"run_id": run_id, "job_title": job_title, "candidates": results})


@app.route("/api/history", methods=["GET"])
def history():
    db = get_db()
    runs = db.execute(
        "SELECT id, job_title, created_at FROM screening_runs ORDER BY id DESC LIMIT 20"
    ).fetchall()
    return jsonify([dict(r) for r in runs])


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
