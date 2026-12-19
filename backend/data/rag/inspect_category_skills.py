import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR / "extracted_jobs.csv"

SKILL_COLUMNS = [
    "required_technical_skills",
    "required_soft_skills",
    "preferred_skills",
    "tools_and_technologies"
]

df = pd.read_csv(INPUT_FILE).fillna("")

print("\n========== CATEGORY-WISE SKILL INVENTORY ==========")

for category, group in df.groupby("review_category"):

    print(f"\n\n{'=' * 65}")
    print(f"CATEGORY: {category}")
    print(f"NUMBER OF JOBS: {len(group)}")
    print("=" * 65)

    for column in SKILL_COLUMNS:

        unique_skills = set()

        for value in group[column]:

            try:
                parsed = json.loads(value)

                if isinstance(parsed, list):
                    for skill in parsed:
                        if isinstance(skill, str) and skill.strip():
                            unique_skills.add(skill.strip())

            except (json.JSONDecodeError, TypeError):
                continue

        print(f"\n{column.upper()} ({len(unique_skills)} unique skills):")

        for skill in sorted(unique_skills, key=str.lower):
            print(f"  - {skill}")

print("\n========== INVENTORY COMPLETE ==========")
