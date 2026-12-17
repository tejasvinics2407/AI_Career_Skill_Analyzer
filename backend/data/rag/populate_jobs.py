
import csv
import json
from pathlib import Path

from add_jobs import load_dataset, validate_job, COLUMNS

DATASET_PATH = Path(__file__).parent / "job_descriptions.csv"


new_jobs = [
    {
        "job_id": "JOB003",
        "job_title": "Associate Software Engineer",
        "industry": "Technology & IT",
        "career_category": "Software Development",
        "description": "Contribute to software application development, coding, testing, debugging and troubleshooting.",
        "responsibilities": json.dumps([
            "Assist in developing software applications",
            "Collaborate with team members",
            "Debug and troubleshoot software defects",
            "Follow coding best practices"
        ]),
        "required_skills": json.dumps([
            "Java", "Python", "C++",
            "Programming Fundamentals", "Problem Solving"
        ]),
        "preferred_skills": json.dumps([
            "Web Development",
            "Software Development Lifecycle"
        ]),
        "qualifications": "Relevant bachelor's degree",
        "source_name": "Sagility",
        "source_url": "https://career.sagilityhealth.com/in/en/current-openings/REQ-010247"
    },
    {
        "job_id": "JOB004",
        "job_title": "Associate AI/ML Engineer – Generative AI",
        "industry": "Technology & IT",
        "career_category": "Artificial Intelligence and Machine Learning",
        "description": "Work on AI, machine learning and engineering data analytics solutions, including predictive analytics and deep learning.",
        "responsibilities": json.dumps([
            "Develop machine learning solutions",
            "Apply statistical methods",
            "Use predictive analytics and deep learning",
            "Support proof-of-concept development"
        ]),
        "required_skills": json.dumps([
            "Artificial Intelligence",
            "Machine Learning",
            "Python",
            "Data Analytics",
            "Deep Learning"
        ]),
        "preferred_skills": json.dumps([
            "Generative AI",
            "Large Language Models",
            "Natural Language Processing",
            "MLOps"
        ]),
        "qualifications": "Relevant bachelor's degree",
        "source_name": "Boeing",
        "source_url": "https://jobs.boeing.com/job/bengaluru/associate-ai-ml-engineer-generative-ai/185/101655559824"
    },
    {
        "job_id": "JOB005",
        "job_title": "Associate Data Scientist",
        "industry": "Technology & IT",
        "career_category": "Data Science",
        "description": "Entry-level data science role involving data preprocessing, exploratory analysis and assistance with machine learning models.",
        "responsibilities": json.dumps([
            "Collect and clean data",
            "Perform exploratory data analysis",
            "Assist in developing machine learning models",
            "Identify patterns in datasets",
            "Document findings"
        ]),
        "required_skills": json.dumps([
            "Python or R",
            "Pandas",
            "NumPy",
            "Machine Learning Fundamentals",
            "Data Analysis"
        ]),
        "preferred_skills": json.dumps([]),
        "qualifications": "Relevant bachelor's degree",
        "source_name": "V4C.ai",
        "source_url": "https://apply.workable.com/v4c/j/5ECD7A5EAB"
    },
    {
        "job_id": "JOB006",
        "job_title": "Associate Data Analyst",
        "industry": "Technology & IT",
        "career_category": "Data Analytics",
        "description": "Analytical and reporting support role involving data validation, maintaining data quality and producing routine insights.",
        "responsibilities": json.dumps([
            "Provide analytical support",
            "Maintain accurate data",
            "Produce reports",
            "Validate information",
            "Identify data discrepancies"
        ]),
        "required_skills": json.dumps([
            "Microsoft Office",
            "Data Analysis Fundamentals",
            "Reporting",
            "Data Quality"
        ]),
        "preferred_skills": json.dumps([
            "SQL", "Power BI", "Tableau", "Python", "R"
        ]),
        "qualifications": "Not specified in the retrieved job description",
        "source_name": "TriNet",
        "source_url": "https://fa-etgw-saasfaprod1.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/3004251"
    },

    {
        "job_id": "JOB007",
        "job_title": "Cloud Engineer",
        "industry": "Technology & IT",
        "career_category": "Cloud Engineering",
        "description": (
            "Cisco's Cloud Engineer role involves designing, building "
            "and implementing software features for cloud-based "
            "collaboration products. The work includes breaking down "
            "product requirements, implementing maintainable "
            "components, collaborating with engineering teams and "
            "improving product quality."
        ),
        "responsibilities": json.dumps([
            "Design and build software features",
            "Convert product requirements into technical tasks",
            "Implement maintainable software components",
            "Collaborate with engineers and product managers",
            "Test and validate software",
            "Debug and improve product functionality"
        ]),
        "required_skills": json.dumps([
            "Software Development",
            "Software Engineering",
            "Programming",
            "Git",
            "Problem Solving",
            "Test Automation",
            "Debugging",
            "Infrastructure"
        ]),
        "preferred_skills": json.dumps([]),
        "qualifications": (
            "Bachelor's degree in Computer Science, Electronic "
            "Engineering, Software Engineering or an analytical field."
        ),
        "source_name": "Cisco",
        "source_url": (
            "https://talentbridge.cisco.com/en/job/cloud-engineer-57683"
        )
    },
    {
        "job_id": "JOB008",
        "job_title": "Junior Database Administrator",
        "industry": "Technology & IT",
        "career_category": "Database Administration",
        "description": (
            "SRM Technologies' Junior Database Administrator role "
            "involves routine database operations, health monitoring, "
            "scheduled maintenance and first-line troubleshooting "
            "under the guidance of senior database administrators."
        ),
        "responsibilities": json.dumps([
            "Perform database health and resource checks",
            "Monitor database storage and performance",
            "Monitor database jobs and backups",
            "Participate in backup restoration tests",
            "Maintain database checklists and documentation",
            "Assist with data validation and migration tasks",
            "Troubleshoot database issues"
        ]),
        "required_skills": json.dumps([
            "SQL Server Administration",
            "PostgreSQL",
            "MySQL",
            "SQL Querying",
            "Stored Procedures",
            "Database Backup and Recovery",
            "Database Maintenance",
            "Database Monitoring",
            "Troubleshooting",
            "Indexes and Performance Metrics"
        ]),
        "preferred_skills": json.dumps([
            "Basic Programming",
            "PowerShell",
            "Python",
            "Database Replication"
        ]),
        "qualifications": (
            "Not specified in the retrieved job description."
        ),
        "source_name": "SRM Technologies",
        "source_url": (
            "https://hiredoor.in/jobs/junior-database-administrator-3fdbe9"
        )
    }

]


def main():
    df = load_dataset()
    existing_ids = set(df["job_id"].astype(str))

    valid_jobs = []

    for job in new_jobs:
        errors = validate_job(job, existing_ids)

        if errors:
            print(f"Skipping {job['job_id']}: {errors}")
            continue

        valid_jobs.append(job)
        existing_ids.add(job["job_id"])

    if valid_jobs:
        with DATASET_PATH.open(
            "a", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=COLUMNS
            )
            writer.writerows(valid_jobs)

    print("\nRecords added:", len(valid_jobs))
    print("Total records:", len(df) + len(valid_jobs))


if __name__ == "__main__":
    main()
