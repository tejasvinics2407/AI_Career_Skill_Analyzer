import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent

INPUT_PATH = BASE_DIR / "shortlist_review.csv"
OUTPUT_PATH = BASE_DIR / "approved_shortlist.csv"

APPROVED = {
    # Finance & Banking
    12726: "Finance & Banking",
    8880: "Finance & Banking",
    1293: "Finance & Banking",

    # Healthcare & Life Sciences
    17412: "Healthcare & Life Sciences",

    # Engineering & Manufacturing
    12811: "Engineering & Manufacturing",
    16105: "Technology & IT",
    15073: "Engineering & Manufacturing",
    8959: "Engineering & Manufacturing",
    10670: "Engineering & Manufacturing",

    # Business & Management
    9311: "Business & Management",
    16081: "Business & Management",
    4620: "Business & Management",
    89: "Business & Management",
    12626: "Business & Management",
    14496: "Business & Management",
    11433: "Business & Management",
    8318: "Business & Management",

    # Marketing, Design & Media
    6729: "Marketing, Design & Media",
    2208: "Marketing, Design & Media",
    11564: "Marketing, Design & Media",
    10454: "Marketing, Design & Media",
    1806: "Marketing, Design & Media",
    9592: "Marketing, Design & Media",
    11865: "Marketing, Design & Media",
    3092: "Marketing, Design & Media",

    # Education & Research
    635: "Education & Research",

    # Other
    10350: "Business & Management",
}

def main():
    df = pd.read_csv(INPUT_PATH).fillna("")

    df["job_id"] = pd.to_numeric(df["job_id"], errors="coerce")

    approved = df[df["job_id"].isin(APPROVED)].copy()

    approved["review_category"] = approved["job_id"].map(APPROVED)

    approved = approved.sort_values(
        ["review_category", "title"]
    )

    approved.to_csv(OUTPUT_PATH, index=False)

    print("Approved candidates:", len(approved))
    print("\nCorrected category distribution:")
    print(approved["review_category"].value_counts().to_string())
    print("\nSaved to:", OUTPUT_PATH)

if __name__ == "__main__":
    main()
