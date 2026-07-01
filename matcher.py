"""
matcher.py
-----------
AI/NLP scoring layer.

Two signals are combined into a final match score:
1. Semantic similarity — TF-IDF vectorization + cosine similarity between
   the job description and each resume's full text.
2. Skill-overlap score — exact/fuzzy match of a recruiter-supplied
   required-skills list against resume text.

final_score = 0.7 * semantic_similarity + 0.3 * skill_coverage
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from resume_parser import extract_candidate_info


def _skill_coverage(text: str, skills: list) -> tuple:
    if not skills:
        return 1.0, []
    text_lower = text.lower()
    matched = [s for s in skills if s in text_lower]
    coverage = len(matched) / len(skills)
    return coverage, matched


def compute_match_scores(job_description: str, resume_texts: list, skill_list: list, parsed_meta: list) -> list:
    corpus = [job_description] + resume_texts
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(corpus)

    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]
    similarities = cosine_similarity(jd_vector, resume_vectors).flatten()

    results = []
    for idx, (filename, info) in enumerate(parsed_meta):
        semantic_score = float(similarities[idx])
        skill_score, matched_skills = _skill_coverage(resume_texts[idx], skill_list)
        final_score = round((0.7 * semantic_score + 0.3 * skill_score) * 100, 2)

        results.append(
            {
                "filename": filename,
                "candidate_name": info["candidate_name"],
                "email": info["email"],
                "phone": info["phone"],
                "years_experience": info["years_experience"],
                "matched_skills": matched_skills,
                "skill_score": round(skill_score * 100, 2),
                "semantic_score": round(semantic_score * 100, 2),
                "match_score": final_score,
            }
        )
    return results
