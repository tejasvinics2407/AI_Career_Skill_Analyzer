
import pandas as pd
import json
from pathlib import Path

BASE = Path(__file__).parent

FILES = {
    "metadata": BASE / "vector_store" / "job_metadata.csv",
    "extracted": BASE / "extracted_jobs.csv",
}

print("\n========== DATASET VERIFICATION ==========\n")

data = {}

for name, path in FILES.items():
    print(f"\nChecking {name}: {path.name}")

    if not path.exists():
        print("ERROR: File not found")
        continue

    df = pd.read_csv(path)
    data[name] = df

    print("Rows:", len(df))
    print("Columns:", list(df.columns))

    if "job_id" in df.columns:
        print("Duplicate job IDs:", df["job_id"].duplicated().sum())
        print("Missing job IDs:", df["job_id"].isna().sum())

if "metadata" in data:
    df = data["metadata"]

    print("\n========== METADATA CHECKS ==========")

    for col in ["title", "review_category"]:
        if col in df.columns:
            print(f"Missing {col}:", df[col].isna().sum())

    if "review_category" in df.columns:
        print("\nCategory distribution:")
        print(df["review_category"].value_counts().to_string())

    if "verification_status" in df.columns:
        print("\nVerification status:")
        print(df["verification_status"].value_counts().to_string())

    if "is_current_vacancy" in df.columns:
        print("\nCurrent vacancy flags:")
        print(df["is_current_vacancy"].value_counts().to_string())

if "extracted" in data:
    df = data["extracted"]

    print("\n========== GEMINI EXTRACTION CHECKS ==========")

    fields = [
        "responsibilities",
        "required_technical_skills",
        "required_soft_skills",
        "preferred_skills",
        "tools_and_technologies",
        "qualifications",
    ]

    for field in fields:
        if field not in df.columns:
            print(f"{field}: COLUMN MISSING")
            continue

        missing = df[field].isna().sum()
        empty = df[field].astype(str).str.strip().isin(
            ["", "[]", "{}", "nan", "None"]
        ).sum()

        print(
            f"{field}: missing={missing}, "
            f"empty_or_unpopulated={empty}"
        )

    if "job_id" in df.columns and "metadata" in data:
        metadata_ids = set(data["metadata"]["job_id"].dropna().astype(str))
        extracted_ids = set(df["job_id"].dropna().astype(str))

        print("\nMetadata records without extraction:",
              len(metadata_ids - extracted_ids))

        print("Extraction records without metadata:",
              len(extracted_ids - metadata_ids))

print("\n========== VERIFICATION COMPLETE ==========")