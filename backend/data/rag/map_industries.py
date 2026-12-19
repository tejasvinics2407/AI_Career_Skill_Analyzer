import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent
INPUT_PATH = BASE_DIR / "classified_candidates.csv"
OUTPUT_PATH = BASE_DIR / "mapped_candidates.csv"

INDUSTRY_MAP = {
    "Technology & IT": [
        "Information Technology and Services", "Computer Software",
        "Internet", "Telecommunications", "Computer Games",
        "Computer Hardware", "Computer Networking", "Consumer Electronics",
        "Information Services",
    ],
    "Finance & Banking": [
        "Financial Services", "Banking", "Accounting", "Insurance",
        "Venture Capital & Private Equity", "Investment Management",
    ],
    "Healthcare & Life Sciences": [
        "Hospital & Health Care", "Health, Wellness and Fitness",
        "Medical Practice", "Pharmaceuticals", "Biotechnology",
        "Medical Devices", "Veterinary",
    ],
    "Engineering & Manufacturing": [
        "Oil & Energy", "Construction", "Automotive",
        "Electrical/Electronic Manufacturing", "Building Materials",
        "Mechanical or Industrial Engineering", "Civil Engineering",
        "Aviation & Aerospace", "Chemicals", "Defense & Space",
        "Furniture", "Food Production",
    ],
    "Business & Management": [
        "Management Consulting", "Consumer Services", "Human Resources",
        "Staffing and Recruiting", "Real Estate", "Warehousing",
        "Logistics and Supply Chain", "Retail", "Facilities Services",
        "Business Supplies and Equipment", "Outsourcing/Offshoring",
        "Package/Freight Delivery",
    ],
    "Marketing, Design & Media": [
        "Marketing and Advertising", "Design",
        "Public Relations and Communications", "Online Media",
        "Graphic Design", "Broadcast Media", "Publishing",
        "Entertainment", "Media Production", "Market Research",
        "Writing and Editing", "Apparel & Fashion",
    ],
    "Education & Research": [
        "Education Management", "E-Learning", "Research",
    ],
    "Law, Public Services & Safety": [
        "Legal Services", "Law Practice", "Nonprofit Organization Management",
        "Civic & Social Organization", "Environmental Services",
        "Individual & Family Services",
    ],
}


def map_industry(industry):
    industry = str(industry).strip()

    for category, industries in INDUSTRY_MAP.items():
        if industry in industries:
            return category

    return "Other"


def main():
    df = pd.read_csv(INPUT_PATH).fillna("")

    df["mapped_category"] = df["industry"].apply(map_industry)

    missing = df["industry"].astype(str).str.strip() == ""

    df.loc[missing, "mapped_category"] = (
        df.loc[missing, "career_category"]
        .replace("", "Other")
    )

    df.to_csv(OUTPUT_PATH, index=False)

    print("Mapped records:", len(df))
    print("\nCategory distribution:")
    print(df["mapped_category"].value_counts().to_string())
    print("\nOutput saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
