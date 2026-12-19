import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).parent

INPUT_PATH = BASE_DIR / "mapped_candidates.csv"
EXISTING_PATH = BASE_DIR / "job_descriptions.csv"
OUTPUT_PATH = BASE_DIR / "shortlist_review.csv"

# Additional records needed in each category.
QUOTAS = {
    "Finance & Banking": 5,
    "Healthcare & Life Sciences": 5,
    "Engineering & Manufacturing": 5,
    "Business & Management": 5,
    "Marketing, Design & Media": 4,
    "Education & Research": 4,
    "Law, Public Services & Safety": 2,
    "Other": 2,
}

def normalize_title(title):
    return re.sub(r"\s+", " ", str(title).strip().lower())


def quality_score(row):
    title = str(row["title"]).strip().lower()
    description = str(row["description"]).strip()
    requirements = str(row.get("requirements", "")).strip()

    score = 0

    # Prefer records with substantial job information.
    score += min(len(description) / 250, 10)
    score += min(len(requirements) / 150, 5)

    # Prefer clearly identifiable professional roles.
    if len(title) >= 8:
        score += 2

    # Give preference to early-career roles.
    early_career = [
        "junior", "entry level", "entry-level",
        "associate", "graduate", "trainee", "intern"
    ]
    if any(term in title for term in early_career):
        score += 4

    # Rank very senior roles lower, but do not remove them.
    senior_terms = [
        "senior", "director", "vice president",
        "vp ", "chief", "head of", "principal"
    ]
    if any(term in title for term in senior_terms):
        score -= 4

    return round(score, 2)


def main():
    df = pd.read_csv(INPUT_PATH).fillna("")

    # Remove records without usable titles or descriptions.
    df = df[
        df["title"].astype(str).str.strip().ne("")
        & df["description"].astype(str).str.strip().ne("")
    ].copy()

    # Exclude exact title duplicates already in the final dataset.
    if EXISTING_PATH.exists():
        existing = pd.read_csv(EXISTING_PATH).fillna("")
        existing_titles = {
            normalize_title(title)
            for title in existing["job_title"]
            if str(title).strip()
        }

        df = df[
            ~df["title"].apply(normalize_title).isin(existing_titles)
        ].copy()

    df["quality_score"] = df.apply(quality_score, axis=1)

    selected = []

    for category, quota in QUOTAS.items():
        category_df = df[
            df["mapped_category"] == category
        ].copy()

        category_df = category_df.sort_values(
            by=["quality_score", "title"],
            ascending=[False, True]
        )

        # Keep up to twice the target as a review pool.
        review_count = quota * 2
        selected.append(category_df.head(review_count))

        print(
            f"{category}: "
            f"{len(category_df)} available, "
            f"{min(len(category_df), review_count)} shortlisted"
        )

    result = pd.concat(selected, ignore_index=True)

    columns = [
        "job_id",
        "title",
        "industry",
        "mapped_category",
        "description",
        "requirements",
        "benefits",
        "employment_type",
        "required_education",
        "function",
        "quality_score",
    ]

    result = result[columns]
    result.to_csv(OUTPUT_PATH, index=False)

    print("\nTotal records in review pool:", len(result))
    print("Saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
