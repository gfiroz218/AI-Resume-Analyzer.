import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
    "python", "java", "c", "c++", "c#", "javascript", "typescript", "html", "css",
    "react", "angular", "node.js", "django", "flask", "fastapi", "streamlit",
    "machine learning", "deep learning", "natural language processing", "nlp",
    "artificial intelligence", "data science", "data analysis", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "opencv", "sql", "mysql",
    "postgresql", "mongodb", "oracle", "aws", "azure", "google cloud", "docker",
    "kubernetes", "git", "linux", "unix", "cybersecurity", "networking",
    "communication", "project management", "problem solving", "excel",
    "power bi", "tableau", "rest api", "api", "software testing", "selenium",
    "agile", "scrum", "data structures", "algorithms", "computer networks",
    "operating systems", "dbms", "html5", "css3", "bootstrap", "php", "r",
    "matlab", "firebase", "gitHub", "leadership"
]

def preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def extract_skills(text):
    clean = preprocess(text)
    found = []
    for skill in SKILLS:
        term = preprocess(skill)
        if term and re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", clean):
            found.append(skill)
    return sorted(set(found), key=str.lower)

def tfidf_similarity(job_text, resume_text):
    try:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=12000)
        matrix = vec.fit_transform([preprocess(job_text), preprocess(resume_text)])
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError:
        return 0.0

def semantic_similarity(job_text, resume_text, use_bert=False):
    if not use_bert:
        return None, "Sentence-BERT disabled"
    try:
        from sentence_transformers import SentenceTransformer
        # Cached by Streamlit when invoked from UI.
        model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode([job_text, resume_text], normalize_embeddings=True)
        score = float((embeddings[0] @ embeddings[1]) * 100)
        return max(0.0, min(100.0, score)), "Sentence-BERT"
    except Exception as e:
        return None, f"Sentence-BERT unavailable: {e}"

def analyze(job_text, resume_text, use_bert=False, weights=(0.65, 0.35)):
    job_skills = set(extract_skills(job_text))
    resume_skills = set(extract_skills(resume_text))
    matched = sorted(job_skills & resume_skills, key=str.lower)
    missing = sorted(job_skills - resume_skills, key=str.lower)
    skill_score = (len(matched) / len(job_skills) * 100) if job_skills else 0.0
    tfidf = tfidf_similarity(job_text, resume_text)
    semantic, semantic_label = semantic_similarity(job_text, resume_text, use_bert)

    if semantic is not None:
        # When BERT is enabled: combine lexical and semantic text similarity.
        text_score = 0.4 * tfidf + 0.6 * semantic
        overall = weights[0] * text_score + weights[1] * skill_score
    else:
        text_score = tfidf
        overall = weights[0] * tfidf + weights[1] * skill_score

    return {
        "overall": round(overall, 2),
        "tfidf": round(tfidf, 2),
        "semantic": round(semantic, 2) if semantic is not None else None,
        "skill": round(skill_score, 2),
        "matched": matched,
        "missing": missing,
        "resume_skills": sorted(resume_skills, key=str.lower),
        "job_skills": sorted(job_skills, key=str.lower),
        "semantic_label": semantic_label,
    }

