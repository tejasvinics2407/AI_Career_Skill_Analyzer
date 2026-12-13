
import time
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from google import genai

from classify_missing_industries import classify_batch, CATEGORIES, MODEL


BASE_DIR = Path(__file__).parent
INPUT_PATH = BASE_DIR / "classified_candidates.csv"

BATCH_SIZE = 3
MAX_RETRIES = 3


def main():

    load_dotenv()

    import os
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    client = genai.Client(api_key=api_key)

    df = pd.read_csv(INPUT_PATH).fillna("")

    # Only retry records that still have no classification
    pending = df[
        (df["industry"].astype(str).str.strip() == "")
        & (df["career_category"].astype(str).str.strip() == "")
    ]

    print("Records to retry:", len(pending))

    batches = [
        pending.iloc[i:i + BATCH_SIZE]
        for i in range(0, len(pending), BATCH_SIZE)
    ]

    for number, batch in enumerate(batches, start=1):

        print(f"\nRetrying batch {number}/{len(batches)}")

        for attempt in range(1, MAX_RETRIES + 1):

            try:
                results = classify_batch(client, batch)

                for result in results:

                    job_id = str(result.get("job_id", ""))
                    category = result.get("career_category", "")

                    if category not in CATEGORIES:
                        continue

                    mask = df["job_id"].astype(str) == job_id

                    if not mask.any():
                        continue

                    df.loc[mask, "ai_industry"] = result.get(
                        "ai_industry", "Unknown"
                    )
                    df.loc[mask, "career_category"] = category
                    df.loc[mask, "classification_confidence"] = result.get(
                        "confidence", "Not specified"
                    )
                    df.loc[mask, "classification_reason"] = result.get(
                        "reason", ""
                    )

                df.to_csv(INPUT_PATH, index=False)
                print("Batch processed successfully.")
                break

            except Exception as error:
                print(f"Attempt {attempt} failed: {error}")

                if attempt < MAX_RETRIES:
                    wait_time = 5 * attempt
                    print(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    print("Batch left for manual review.")

    print("\n--- RETRY SUMMARY ---")

    remaining = df[
        (df["industry"].astype(str).str.strip() == "")
        & (df["career_category"].astype(str).str.strip() == "")
    ]

    print("Still unclassified:", len(remaining))
    print("Classified:", len(df) - len(remaining))


if __name__ == "__main__":
    main()
