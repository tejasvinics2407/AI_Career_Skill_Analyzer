
import json
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types


BASE_DIR = Path(__file__).parent
INPUT_PATH = BASE_DIR / "candidate_jobs.csv"
OUTPUT_PATH = BASE_DIR / "classified_candidates.csv"

MODEL = "gemini-3.5-flash-lite"
BATCH_SIZE = 10

CATEGORIES = [
    "Technology & IT",
    "Finance & Banking",
    "Healthcare & Life Sciences",
    "Engineering & Manufacturing",
    "Business & Management",
    "Marketing, Design & Media",
    "Education & Research",
    "Law, Public Services & Safety",
    "Other",
]


def classify_batch(client, batch):

    records = []

    for _, row in batch.iterrows():
        records.append({
            "job_id": str(row["job_id"]),
            "title": str(row["title"]),
            "description": str(row["description"])[:700]
        })

    prompt = f"""
Classify each job posting into the most appropriate industry
and career category.

Allowed career categories:
{CATEGORIES}

Rules:
- Use the job title and description as evidence.
- Do not guess when the information is insufficient.
- Use "Unknown" when classification is not possible.
- Preserve the original job title.
- Do not invent skills or qualifications.
- Return one result for every supplied job_id.

Return a JSON array in this format:

[
  {{
    "job_id": "123",
    "ai_industry": "Healthcare",
    "career_category": "Healthcare & Life Sciences",
    "confidence": "High",
    "reason": "The role focuses on clinical data."
  }}
]

Jobs:
{json.dumps(records, ensure_ascii=False)}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    return json.loads(response.text)


def main():

    load_dotenv()

    api_key = __import__("os").getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    client = genai.Client(api_key=api_key)

    df = pd.read_csv(INPUT_PATH).fillna("")

    # Preserve original industry values
    df["ai_industry"] = df["industry"]
    df["career_category"] = ""
    df["classification_confidence"] = ""
    df["classification_reason"] = ""

    # Only classify records with missing industry
    missing = df[df["industry"].astype(str).str.strip() == ""]

    print("Total candidate records:", len(df))
    print("Records needing classification:", len(missing))

    batches = [
        missing.iloc[i:i + BATCH_SIZE]
        for i in range(0, len(missing), BATCH_SIZE)
    ]

    for batch_number, batch in enumerate(batches, start=1):

        print(
            f"\nProcessing batch {batch_number}/{len(batches)}..."
        )

        try:
            results = classify_batch(client, batch)

            for result in results:

                job_id = str(result.get("job_id", ""))

                if result.get("career_category") not in CATEGORIES:
                    continue

                mask = df["job_id"].astype(str) == job_id

                df.loc[mask, "ai_industry"] = result.get(
                    "ai_industry", "Unknown"
                )

                df.loc[mask, "career_category"] = result.get(
                    "career_category", "Unknown"
                )

                df.loc[mask, "classification_confidence"] = result.get(
                    "confidence", "Not specified"
                )

                df.loc[mask, "classification_reason"] = result.get(
                    "reason", ""
                )

        except Exception as error:
            print("Batch failed:", error)

        # Save progress after every batch
        df.to_csv(OUTPUT_PATH, index=False)

    print("\n--- CLASSIFICATION COMPLETE ---")
    print("Output file:", OUTPUT_PATH.name)

    print("\nCareer category distribution:")
    print(
        df["career_category"]
        .replace("", "Not classified")
        .value_counts()
    )

    print("\nRecords still needing review:")
    print(
        (df["career_category"] == "").sum()
    )


if __name__ == "__main__":
    main()
