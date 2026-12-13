import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent

INPUT_PATH = BASE_DIR / "approved_shortlist.csv"
OUTPUT_PATH = BASE_DIR / "approved_shortlist_metadata.csv"

def classify_seniority(title):
    title = str(title).lower()

    if any(x in title for x in [
        "intern", "trainee", "graduate"
    ]):
        return "Internship"

    if any(x in title for x in [
        "junior", "associate", "entry level"
    ]):
        return "Early Career"

    if any(x in title for x in [
        "director", "chief", "head of", "lead",
        "supervisor", "manager", "team leader"
    ]):
        return "Experienced / Leadership"

    return "Not specified"


def main():
    df = pd.read_csv(INPUT_PATH).fillna("")

    df["seniority_label"] = df["title"].apply(classify_seniority)

    df["source_dataset"] = "GPLSI Fake Job Postings Balanced Dataset"

    df["verification_status"] = "Pending source and content review"

    df["is_current_vacancy"] = False

    df.to_csv(OUTPUT_PATH, index=False)

    print("Records:", len(df))
    print("\nSeniority distribution:")
    print(df["seniority_label"].value_counts().to_string())
    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
