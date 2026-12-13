
import json
import numpy as np
import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).parent
INPUT_PATH = BASE_DIR / "extracted_jobs.csv"
OUTPUT_DIR = BASE_DIR / "vector_store"
OUTPUT_DIR.mkdir(exist_ok=True)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def parse_list(value):
    try:
        result = json.loads(value)
        return result if isinstance(result, list) else []
    except (json.JSONDecodeError, TypeError):
        return []


def create_job_document(row):
    fields = [
        ("Responsibilities", "responsibilities"),
        ("Required Technical Skills", "required_technical_skills"),
        ("Required Soft Skills", "required_soft_skills"),
        ("Preferred Skills", "preferred_skills"),
        ("Tools and Technologies", "tools_and_technologies"),
        ("Qualifications", "qualifications"),
    ]

    parts = [
        f"Job Title: {row['title']}",
        f"Career Category: {row['review_category']}",
        f"Seniority: {row['seniority_label']}",
        f"Job Description: {row['description']}",
    ]

    for label, column in fields:
        values = parse_list(row[column])
        parts.append(f"{label}: {', '.join(values)}")

    return " ".join(" ".join(parts).split())


def main():
    df = pd.read_csv(INPUT_PATH).fillna("")

    print("Loading Sentence Transformer model...")
    model = SentenceTransformer(MODEL_NAME)

    print("Preparing job documents...")
    documents = df.apply(create_job_document, axis=1).tolist()

    print("Generating embeddings...")
    embeddings = model.encode(
        documents,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    ).astype("float32")

    np.save(OUTPUT_DIR / "job_embeddings.npy", embeddings)

    metadata_columns = [
        "job_id",
        "title",
        "review_category",
        "seniority_label",
        "source_dataset",
        "verification_status",
        "is_current_vacancy"
    ]

    metadata = df[metadata_columns].copy()
    metadata["job_text"] = documents
    metadata.to_csv(OUTPUT_DIR / "job_metadata.csv", index=False)

    print("\n--- EMBEDDING SUMMARY ---")
    print("Total job records:", len(documents))
    print("Embedding shape:", embeddings.shape)
    print("Dimensions per job:", embeddings.shape[1])
    print("Normalized:", True)
    print("Saved embeddings and metadata to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
