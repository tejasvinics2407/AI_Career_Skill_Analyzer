
import json
import re
from functools import lru_cache
from pathlib import Path

import faiss
import pandas as pd
from sentence_transformers import SentenceTransformer

from .skill_taxonomy import (
    SKILL_ALIASES,
    RELATED_SKILLS,
    FOUNDATION_SKILLS,
    GENERIC_SKILLS,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).parent
VECTOR_DIR = BASE_DIR / "vector_store"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

INDEX_PATH = VECTOR_DIR / "job_index.faiss"
METADATA_PATH = VECTOR_DIR / "job_metadata.csv"
EXTRACTED_PATH = BASE_DIR / "extracted_jobs.csv"


# ============================================================
# QUERY PHRASE MAP
# Maps common user phrases to taxonomy skill names.
# ============================================================

QUERY_PHRASE_MAP = {
    "machine learning": ["machine learning"],
    "ml": ["machine learning"],
    "artificial intelligence": ["artificial intelligence"],
    "ai": ["artificial intelligence"],
    "data science": ["data analysis", "statistics"],
    "data analytics": ["data analysis", "digital analytics"],
    "data analysis": ["data analysis"],
    "data visualization": ["data analysis"],
    "python": ["python"],
    "sql": ["sql"],
    "database": ["database design"],
    "databases": ["database design"],
    "excel": ["excel"],
    "vba": ["vba"],
    "financial modelling": ["financial modelling"],
    "financial modeling": ["financial modeling"],
    "statistics": ["statistics"],
    "quantitative analysis": ["quantitative analysis"],
    "risk management": ["risk assessment"],
    "credit risk": ["credit risk"],
    "bookkeeping": ["bookkeeping"],
    "accounting": ["bookkeeping", "financial reporting"],
    "finance": ["financial reporting", "financial data analysis"],
    "marketing": ["digital marketing"],
    "digital marketing": ["digital marketing"],
    "seo": ["seo"],
    "social media": ["social media management"],
    "content creation": ["content creation"],
    "content writing": ["content writing"],
    "google analytics": ["google analytics"],
    "campaign management": ["campaign management"],
    "ui design": ["ui design"],
    "ux design": ["user experience design"],
    "ux research": ["ux research"],
    "wireframes": ["wireframing"],
    "web design": ["web design"],
    "html": ["html"],
    "css": ["css"],
    "javascript": ["javascript"],
    "web development": ["web development"],
    "software testing": ["software testing"],
    "gis": ["gis"],
    "arcgis": ["arcgis"],
    "qgis": ["qgis"],
    "spatial analysis": ["spatial analysis"],
    "remote sensing": ["remote sensing"],
    "electrical systems": ["industrial electrical systems"],
    "industrial electrical": ["industrial electrical systems"],
    "instrumentation": ["instrumentation"],
    "plc": ["plc"],
    "troubleshooting": ["troubleshooting"],
    "preventive maintenance": ["preventive maintenance"],
    "predictive maintenance": ["predictive maintenance"],
    "mechanical maintenance": ["mechanical maintenance"],
    "six sigma": ["six sigma"],
    "root cause analysis": ["root cause analysis"],
    "teaching": ["teaching"],
    "lesson planning": ["lesson planning"],
    "classroom management": ["classroom management"],
    "communication": ["communication"],
    "stakeholder communication": ["stakeholder communication"],
    "project management": ["project management"],
    "business analysis": ["business analysis"],
    "recruitment": ["recruitment"],
    "talent acquisition": ["talent acquisition"],
    "market research": ["market research"],
    "pharmaceutical sales": ["pharmaceutical sales"],
    "healthcare sales": ["healthcare sales"],
}


# ============================================================
# NORMALIZATION HELPERS
# ============================================================

def normalize_text(value):
    if value is None:
        return ""

    value = str(value).lower().strip()
    value = re.sub(r"[^a-z0-9+#]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def normalize_job_id(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value.endswith(".0"):
        value = value[:-2]

    return value


def contains_phrase(text, phrase):
    text = normalize_text(text)
    phrase = normalize_text(phrase)

    if not text or not phrase:
        return False

    return f" {phrase} " in f" {text} "


# ============================================================
# SKILL EXTRACTION
# ============================================================

def extract_skills(query):
    query_text = normalize_text(query)

    detected = set()

    # Detect common phrases and synonyms.
    for phrase, mapped_skills in QUERY_PHRASE_MAP.items():
        if contains_phrase(query_text, phrase):
            detected.update(mapped_skills)

    # Detect taxonomy skill names.
    taxonomy_phrases = set(SKILL_ALIASES.keys())

    # Include keys from related and foundation mappings.
    taxonomy_phrases.update(RELATED_SKILLS.keys())
    taxonomy_phrases.update(FOUNDATION_SKILLS.keys())

    # Longest-first matching reduces overlapping phrases.
    for skill in sorted(
        taxonomy_phrases,
        key=len,
        reverse=True
    ):
        if contains_phrase(query_text, skill):
            detected.add(skill)

    return sorted(detected)


# ============================================================
# PARSE STRUCTURED JOB FIELDS
# ============================================================

def parse_list(value):
    if isinstance(value, list):
        return value

    if value is None:
        return []

    if isinstance(value, float) and pd.isna(value):
        return []

    try:
        parsed = json.loads(str(value))

        if isinstance(parsed, list):
            return parsed

        if isinstance(parsed, str):
            return [parsed]

        return []

    except (json.JSONDecodeError, TypeError, ValueError):
        value = str(value).strip()

        if value.lower() in ("", "nan", "none", "[]", "{}"):
            return []

        return [value]


def get_job_skill_text(extracted_job):
    if extracted_job is None:
        return ""

    fields = [
        "responsibilities",
        "required_technical_skills",
        "required_soft_skills",
        "preferred_skills",
        "tools_and_technologies",
        "qualifications",
    ]

    parts = []

    for field in fields:
        if field not in extracted_job:
            continue

        values = parse_list(extracted_job[field])
        parts.extend(str(item) for item in values)

    return normalize_text(" ".join(parts))


# ============================================================
# HYBRID SKILL MATCHING
# ============================================================

def calculate_skill_match(query_skills, extracted_job):

    if not query_skills:
        return 0.0, [], [], []

    if extracted_job is None:
        return 0.0, [], [], []

    job_text = get_job_skill_text(extracted_job)

    exact = []
    related = []
    foundation = []

    skill_scores = []

    for skill in query_skills:

        best_score = 0.0
        matched_type = None
        matched_evidence = None

        # 1. Exact match
        if contains_phrase(job_text, skill):
            best_score = 1.0
            matched_type = "exact"
            matched_evidence = skill

        # 2. Alias match
        if best_score < 1.0:
            aliases = SKILL_ALIASES.get(skill, [])

            for alias in aliases:
                if contains_phrase(job_text, alias):
                    if 0.95 > best_score:
                        best_score = 0.95
                        matched_type = "related"
                        matched_evidence = alias

        # 3. Curated related-skill match
        if best_score < 1.0:
            related_mapping = RELATED_SKILLS.get(skill, {})

            for related_skill, weight in related_mapping.items():
                if contains_phrase(job_text, related_skill):
                    if weight > best_score:
                        best_score = weight
                        matched_type = "related"
                        matched_evidence = related_skill

        # 4. Conservative foundation match
        if best_score == 0.0:
            foundation_mapping = FOUNDATION_SKILLS.get(skill, [])

            for foundation_skill in foundation_mapping:
                if contains_phrase(job_text, foundation_skill):
                    best_score = 0.35
                    matched_type = "foundation"
                    matched_evidence = foundation_skill
                    break

        # Generic skills receive a lower weight.
        if skill in GENERIC_SKILLS and best_score > 0:
            best_score = min(best_score, 0.4)

        skill_scores.append(best_score)

        if matched_type == "exact":
            exact.append({
                "skill": skill,
                "evidence": matched_evidence,
                "score": best_score,
            })

        elif matched_type == "related":
            related.append({
                "skill": skill,
                "evidence": matched_evidence,
                "score": best_score,
            })

        elif matched_type == "foundation":
            foundation.append({
                "skill": skill,
                "evidence": matched_evidence,
                "score": best_score,
            })

    skill_score = sum(skill_scores) / len(query_skills)

    return (
        round(skill_score, 4),
        exact,
        related,
        foundation,
    )


# ============================================================
# CACHED RAG RESOURCES
# Loaded once per Python process.
# ============================================================

@lru_cache(maxsize=1)
def load_rag_resources():

    print("\nLoading RAG resources for the first time...")

    required_files = [
        INDEX_PATH,
        METADATA_PATH,
        EXTRACTED_PATH,
    ]

    for path in required_files:
        if not path.exists():
            raise FileNotFoundError(
                f"Required RAG file not found: {path}"
            )

    model = SentenceTransformer(MODEL_NAME)

    index = faiss.read_index(str(INDEX_PATH))

    metadata = pd.read_csv(
        METADATA_PATH
    ).fillna("")

    extracted = pd.read_csv(
        EXTRACTED_PATH
    ).fillna("")

    if index.ntotal != len(metadata):
        raise ValueError(
            "FAISS index and metadata row counts do not match."
        )

    extracted_by_id = {
        normalize_job_id(row["job_id"]): row
        for _, row in extracted.iterrows()
    }

    print("RAG resources loaded successfully.")
    print("Indexed jobs:", index.ntotal)

    return model, index, metadata, extracted_by_id


# ============================================================
# SEVEN-CATEGORY HYBRID JOB SEARCH
# ============================================================

def search_jobs(query, top_k=5):

    if not isinstance(query, str) or len(query.strip()) < 1:
        raise ValueError("Search query cannot be empty.")

    top_k = max(1, min(int(top_k), 10))

    model, index, metadata, extracted_by_id = (
        load_rag_resources()
    )

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype("float32")

    candidate_count = min(20, index.ntotal)

    scores, indices = index.search(
        query_embedding,
        candidate_count,
    )

    query_skills = extract_skills(query)

    print("\nSkills detected:", query_skills)

    if not query_skills:
        print(
            "No recognized skills detected. "
            "Results will rely on semantic retrieval."
        )

    results = []

    for semantic_score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        job = metadata.iloc[int(idx)]

        job_id = normalize_job_id(job["job_id"])

        extracted_job = extracted_by_id.get(job_id)

        (
            skill_score,
            exact,
            related,
            foundation,
        ) = calculate_skill_match(
            query_skills,
            extracted_job,
        )

        # Original hybrid weighting: 60% semantic, 40% skills.
        final_score = (
            0.6 * float(semantic_score)
            + 0.4 * skill_score
        )

        results.append({
            "job": job,
            "semantic_score": float(semantic_score),
            "skill_score": float(skill_score),
            "final_score": float(final_score),
            "exact": exact,
            "related": related,
            "foundation": foundation,
            "missing_record": extracted_job is None,
        })

    results.sort(
        key=lambda item: item["final_score"],
        reverse=True,
    )

    print("\n--- SEVEN-CATEGORY HYBRID JOB SEARCH ---")

    for rank, result in enumerate(results[:top_k], start=1):

        job = result["job"]

        print(f"\n{rank}. {job['title']}")
        print(f"Category: {job['review_category']}")
        print(f"Seniority: {job['seniority_label']}")

        print(
            f"Semantic score: "
            f"{result['semantic_score']:.4f}"
        )

        print(
            f"Skill score: "
            f"{result['skill_score']:.4f}"
        )

        print(
            f"Final score: "
            f"{result['final_score']:.4f}"
        )

        print("Exact matches:", result["exact"])
        print("Related matches:", result["related"])
        print("Foundation matches:", result["foundation"])

        print("Job ID:", job["job_id"])

        if result["missing_record"]:
            print("Warning: Structured job record not found.")

    print(
        "\nNote: Scores are prototype ranking scores, "
        "not probabilities."
    )

    print(
        "Job records have not all been independently verified."
    )

    # Required by the FastAPI endpoint.
    return results[:top_k]


# ============================================================
# STANDALONE TEST
# ============================================================

if __name__ == "__main__":

    user_query = input(
        "\nDescribe your skills or career interests: "
    )

    search_jobs(user_query)
