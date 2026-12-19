
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent

SOURCE_PATH = BASE_DIR / "source_jobs.csv"
OUTPUT_PATH = BASE_DIR / "candidate_jobs.csv"


def main():

    # Load original dataset
    df = pd.read_csv(SOURCE_PATH)

    print("Original records:", len(df))

    # Remove fraudulent-labelled records
    df = df[df["fraudulent"] == 0].copy()
    print("After fraud filtering:", len(df))

    # Remove records without job titles
    df = df[
        df["title"].notna()
        & (df["title"].astype(str).str.strip() != "")
    ].copy()

    # Remove records without descriptions
    df = df[
        df["description"].notna()
        & (df["description"].astype(str).str.strip() != "")
    ].copy()

    # Remove duplicate job IDs
    df = df.drop_duplicates(subset=["job_id"])

    # Keep missing industries for Gemini to classify later
    df["industry"] = df["industry"].fillna("")

    # Save cleaned candidates separately
    df.to_csv(OUTPUT_PATH, index=False)

    print("\n--- FILTERING RESULTS ---")
    print("Clean candidate records:", len(df))
    print("Output file:", OUTPUT_PATH.name)

    print("\nIndustry distribution:")
    print(
        df["industry"]
        .replace("", "Missing / To be classified")
        .value_counts()
        .head(20)
    )


if __name__ == "__main__":
    main()
