import os
import json
import time
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).parent

INPUT_PATH = BASE_DIR / "approved_shortlist_metadata.csv"
OUTPUT_PATH = BASE_DIR / "extracted_jobs.csv"

load_dotenv(BASE_DIR.parents[2] / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"


def extract_job_information(row):
    prompt = f"""
You are a structured job-description information extraction system.

Extract information ONLY from the supplied job description and requirements.
Do not invent skills, qualifications, tools, or responsibilities.
If information is unavailable, return an empty list.

JOB TITLE:
{row['title']}

CAREER CATEGORY:
{row['review_category']}

JOB DESCRIPTION:
{row['description']}

JOB REQUIREMENTS:
{row['requirements']}

Return ONLY valid JSON using this exact structure:

{{
    "responsibilities": [],
    "required_technical_skills": [],
    "required_soft_skills": [],
    "preferred_skills": [],
    "tools_and_technologies": [],
    "qualifications": []
}}

Rules:
1. Keep skills specific and concise.
2. Separate technical skills from soft skills.
3. Do not treat generic personality traits as technical skills.
4. Preferred skills must be explicitly optional or preferred.
5. Do not add information based on the job title alone.
6. Return JSON only, without Markdown formatting.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    text = response.text.strip()

    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0].strip()

    data = json.loads(text)

    expected_keys = [
        "responsibilities",
        "required_technical_skills",
        "required_soft_skills",
        "preferred_skills",
        "tools_and_technologies",
        "qualifications"
    ]

    for key in expected_keys:
        if key not in data or not isinstance(data[key], list):
            raise ValueError(f"Invalid or missing field: {key}")

    return data


def main():
    df = pd.read_csv(INPUT_PATH).fillna("")

    if OUTPUT_PATH.exists():
        existing = pd.read_csv(OUTPUT_PATH).fillna("")
        results = existing.to_dict("records")
        completed_ids = set(existing["job_id"].astype(str))
    else:
        results = []
        completed_ids = set()

    for _, row in df.iterrows():
        job_id = str(row["job_id"])

        if job_id in completed_ids:
            continue

        print(f"\nExtracting {job_id}: {row['title']}")

        for attempt in range(3):
            try:
                extracted = extract_job_information(row)

                record = row.to_dict()

                for key, value in extracted.items():
                    record[key] = json.dumps(value, ensure_ascii=False)

                results.append(record)

                pd.DataFrame(results).to_csv(
                    OUTPUT_PATH,
                    index=False
                )

                completed_ids.add(job_id)
                print("Extraction successful.")
                break

            except Exception as error:
                print(f"Attempt {attempt + 1}/3 failed: {error}")

                if attempt < 2:
                    wait_time = 5 * (2 ** attempt)
                    print(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    print(f"Giving up on {job_id} for now.")

        time.sleep(3)


if __name__ == "__main__":
    main()