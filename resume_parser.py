"""
resume_parser.py
-----------------
Handles raw text extraction from uploaded resume files (PDF / DOCX / TXT)
and lightweight rule-based extraction of candidate metadata:
name, email, phone number, and total years of experience.
"""

import os
import re

import pdfplumber
import docx


def extract_text_from_file(filepath: str) -> str:
    """Dispatch extraction based on file extension."""
    ext = filepath.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        return _extract_pdf(filepath)
    if ext == "docx":
        return _extract_docx(filepath)
    if ext == "txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    return ""


def _extract_pdf(filepath: str) -> str:
    text_chunks = []
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_chunks.append(page_text)
    return "\n".join(text_chunks)


def _extract_docx(filepath: str) -> str:
    document = docx.Document(filepath)
    return "\n".join(p.text for p in document.paragraphs)


# ---------------------------------------------------------------------------
# Lightweight regex-based metadata extraction
# (kept dependency-free / offline so it always runs; can be swapped for a
#  spaCy NER pipeline for more robust extraction in a production build)
# ---------------------------------------------------------------------------
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d{1,3}[-.\s]?)?(\(?\d{3,4}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}")
EXPERIENCE_RE = re.compile(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs|year)\s*(?:of)?\s*experience", re.IGNORECASE)


def extract_candidate_info(text: str, filename: str) -> dict:
    email_match = EMAIL_RE.search(text)
    phone_match = PHONE_RE.search(text)
    exp_match = EXPERIENCE_RE.search(text)

    # naive name guess: first non-empty line that looks like a name
    name_guess = os.path.splitext(filename)[0].replace("_", " ").title()
    for line in text.splitlines()[:5]:
        line = line.strip()
        if 2 <= len(line.split()) <= 4 and line.replace(" ", "").isalpha():
            name_guess = line.title()
            break

    return {
        "candidate_name": name_guess,
        "email": email_match.group(0) if email_match else "Not found",
        "phone": phone_match.group(0) if phone_match else "Not found",
        "years_experience": float(exp_match.group(1)) if exp_match else 0.0,
    }
