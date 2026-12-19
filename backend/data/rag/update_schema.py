import pandas as pd
from pathlib import Path

DATASET_PATH = Path(__file__).parent / "job_descriptions.csv"

df = pd.read_csv(DATASET_PATH).fillna("")

# Remove experience-related columns
df = df.drop(
    columns=["experience", "preferred_experience"],
    errors="ignore"
)

df.to_csv(DATASET_PATH, index=False)

print("Experience columns removed successfully!")
print("Columns:", df.columns.tolist())
print("Total records:", len(df))