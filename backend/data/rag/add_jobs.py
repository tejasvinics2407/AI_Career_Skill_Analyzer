
import json
import pandas as pd

from pathlib import Path
from urllib.parse import urlparse


# Dataset location
DATASET_PATH = Path(__file__).parent / "job_descriptions.csv"


# Expected CSV columns
COLUMNS = [
    "job_id",
    "job_title",
    "industry",
    "career_category",
    "description",
    "responsibilities",
    "required_skills",
    "preferred_skills",
    "qualifications",
    "source_name",
    "source_url"
]

# Load existing dataset
def load_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH).fillna("")

    # Check CSV structure
    missing_columns = [
        col for col in COLUMNS if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    return df


# Validate an individual job record
def validate_job(job, existing_ids):
    errors = []

    # Required fields
    mandatory_fields = [
    "job_id",
    "job_title",
    "industry",
    "description",
    "source_name",
    "source_url"
]

    for field in mandatory_fields:
        if not str(job.get(field, "")).strip():
            errors.append(f"{field} cannot be empty")

    # Check duplicate job ID
    job_id = str(job.get("job_id", "")).strip()

    if job_id in existing_ids:
        errors.append("Duplicate job ID")

    # Validate skill lists
    for field in ["required_skills", "preferred_skills"]:
        try:
            skills = json.loads(job.get(field, "[]"))

            if not isinstance(skills, list):
                errors.append(f"{field} must be a JSON list")

            elif not all(
                isinstance(skill, str) and skill.strip()
                for skill in skills
            ):
                errors.append(
                    f"{field} must contain non-empty strings"
                )

        except (json.JSONDecodeError, TypeError):
            errors.append(f"{field} contains invalid JSON")

    # Validate source URL
    url = str(job.get("source_url", "")).strip()
    parsed_url = urlparse(url)

    if (
        parsed_url.scheme not in ["http", "https"]
        or not parsed_url.netloc
    ):
        errors.append("Invalid source URL")

    return errors


# Test validation using sample records
def test_validation():

    existing_ids = {"JOB001"}

    valid_job = {
        "job_id": "JOB002",
        "job_title": "Junior Data Analyst",
        "industry": "Technology & IT",
        "career_category": "Data Analytics",
        "description": "Analyse datasets and prepare reports.",
        "responsibilities": "Data analysis and reporting",
        "required_skills": '["Python", "SQL"]',
        "preferred_skills": '["Power BI"]',
        "qualifications": "Relevant bachelor's degree",
        "experience": "0-2 years",
        "source_name": "Example Source",
        "source_url": "https://example.com/jobs/123"
    }

    # Create an invalid record
    invalid_job = valid_job.copy()

    invalid_job["job_id"] = "JOB001"
    invalid_job["required_skills"] = "Python, SQL"

    # Run tests
    valid_errors = validate_job(valid_job, existing_ids)
    invalid_errors = validate_job(invalid_job, existing_ids)

    print("\n--- VALIDATION TEST RESULTS ---")

    print("\nValid job errors:", valid_errors)
    print("Invalid job errors:", invalid_errors)

    if not valid_errors and len(invalid_errors) == 2:
        print("\nAll validation tests passed!")
    else:
        print("\nSome validation tests failed.")


# Main execution
def main():

    df = load_dataset()

    print("Dataset loaded successfully.")
    print("Existing records:", len(df))
    print("Columns:", len(df.columns))

    print("\nValidation functions ready.")

    test_validation()


if __name__ == "__main__":
    main()
