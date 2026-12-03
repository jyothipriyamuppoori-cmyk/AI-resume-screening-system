import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def parse_skills(skills_input: str) -> list[str]:
    return [s.strip().lower() for s in re.split(r"[,\n]+", skills_input) if s.strip()]


def evaluate_resume(job_description: str, resume_text: str, required_skills: list[str]) -> dict:
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform([job_description, resume_text])
    similarity = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    semantic_score = max(0.0, min(100.0, similarity * 100.0))

    resume_lower = resume_text.lower()
    matched = []
    missing = []

    for skill in required_skills:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, resume_lower):
            matched.append(skill)
        else:
            missing.append(skill)

    if required_skills:
        skill_score = (len(matched) / len(required_skills)) * 100.0
        final_score = round((0.45 * semantic_score) + (0.55 * skill_score), 2)
    else:
        skill_score = 100.0
        final_score = round(semantic_score, 2)

    return {
        "final_score": final_score,
        "semantic_score": round(semantic_score, 2),
        "skill_score": round(skill_score, 2),
        "matched_skills": matched,
        "missing_skills": missing,
    }
