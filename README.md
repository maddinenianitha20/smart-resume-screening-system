# Smart Resume Screening System

An AI-powered web application that automatically parses, analyzes, and ranks
candidate resumes against a job description using NLP (TF-IDF + cosine
similarity) and rule-based skill/entity extraction.

## Features
- Upload multiple resumes at once (PDF, DOCX, TXT)
- Paste any job description + optional required-skills list
- Automatic extraction of candidate name, email, phone, years of experience
- AI relevance scoring: 70% semantic similarity (TF-IDF/cosine) + 30% skill
  coverage
- Ranked, color-coded dashboard of candidates (best match first)
- All screening runs and candidate results persisted in SQLite

## Tech Stack
| Layer     | Technology                                   |
|-----------|-----------------------------------------------|
| AI/NLP    | scikit-learn (TF-IDF, cosine similarity), regex-based NER |
| Backend   | Flask (Python)                                |
| Database  | SQLite                                        |
| Frontend  | HTML5, CSS3, Vanilla JavaScript               |
| Parsing   | pdfplumber (PDF), python-docx (DOCX)          |

## Project Structure
```
resume_screener/
├── app.py                # Flask app, routes, DB setup
├── resume_parser.py      # Text extraction + metadata extraction (NER-lite)
├── matcher.py             # TF-IDF + cosine similarity scoring engine
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── sample_data/
│   ├── job_description_sample.txt
│   └── resume_sample.txt
└── uploads/               # runtime resume storage (auto-created)
```

## Setup & Run

```bash
# 1. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# 4. Open in browser
http://127.0.0.1:5000
```

The SQLite database (`database.db`) is created automatically on first run.

## How It Works
1. Recruiter enters a job title, job description, and (optionally) a
   comma-separated required-skills list, then uploads one or more resumes.
2. `resume_parser.py` extracts raw text from each file and pulls out
   candidate name, email, phone number, and years of experience using
   regex-based pattern matching.
3. `matcher.py` vectorizes the job description and all resumes with
   TF-IDF, computes cosine similarity for each resume against the JD, and
   combines it with a skill-overlap score to produce a final 0–100 match
   score.
4. Results are stored in SQLite and returned to the frontend, which renders
   a ranked, color-coded list of candidates (green = strong match, yellow =
   moderate, red = weak).

## Future Enhancements
- Replace TF-IDF with contextual embeddings (Sentence-BERT) for deeper
  semantic matching
- Add spaCy-based Named Entity Recognition for more robust info extraction
- Add authentication and multi-recruiter support
- Export ranked shortlist to CSV/PDF
- Bias/fairness auditing on scoring model
