
import requests
import json
import time
from pathlib import Path

API_URL = "http://127.0.0.1:8000/career-recommendations"

TEST_QUERIES = {
    "Business & Management": (
        "I have experience in project management, recruitment, "
        "stakeholder communication, Excel and business analysis."
    ),
    "Marketing, Design & Media": (
        "I have skills in digital marketing, SEO, social media "
        "management, content creation and Google Analytics."
    ),
    "Engineering & Manufacturing": (
        "I have knowledge of PLCs, instrumentation, troubleshooting, "
        "preventive maintenance and industrial electrical systems."
    ),
    "Finance & Banking": (
        "I have knowledge of finance, financial modelling, Excel, "
        "financial reporting and quantitative analysis."
    ),
    "Education & Research": (
        "I have teaching skills, subject knowledge, classroom "
        "management, lesson planning and communication abilities."
    ),
    "Healthcare & Life Sciences": (
        "I have knowledge of healthcare, pharmaceutical products, "
        "clinical information and medical product communication."
    ),
    "Technology & IT": (
        "I have experience with Python, SQL, JavaScript, database "
        "design, software testing and GIS."
    )
}

all_results = {}
summary = []

print("\nSTARTING SEVEN-CATEGORY API VALIDATION\n")

for category, query in TEST_QUERIES.items():

    print(f"\nTesting: {category}")

    try:
        start = time.perf_counter()

        response = requests.post(
            API_URL,
            json={"query": query, "top_k": 5},
            timeout=180
        )

        elapsed = round(time.perf_counter() - start, 3)

        if response.status_code == 200:
            data = response.json()
            recommendations = data.get("recommendations", [])

            all_results[category] = data

            summary.append({
                "category": category,
                "status": "PASS",
                "http_status": response.status_code,
                "recommendations": len(recommendations),
                "response_time_seconds": elapsed
            })

            print("Status: PASS")
            print("Recommendations:", len(recommendations))
            print("Response time:", elapsed, "seconds")

            for rank, job in enumerate(recommendations, 1):
                print(
                    f"{rank}. {job.get('title')} | "
                    f"{job.get('category')} | "
                    f"Score: {job.get('final_score')}"
                )

        else:
            summary.append({
                "category": category,
                "status": "FAIL",
                "http_status": response.status_code,
                "error": response.text
            })

            print("Status: FAIL")
            print(response.text)

    except Exception as error:
        summary.append({
            "category": category,
            "status": "ERROR",
            "error": str(error)
        })

        print("ERROR:", error)

output_dir = Path(__file__).parent / "validation_results"
output_dir.mkdir(exist_ok=True)

with open(output_dir / "seven_category_results.json", "w",
          encoding="utf-8") as file:
    json.dump(all_results, file, indent=4)

with open(output_dir / "validation_summary.json", "w",
          encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

passed = sum(item["status"] == "PASS" for item in summary)

print("\n========== FINAL SUMMARY ==========")
print(f"Passed: {passed}/7")
print(f"Failed or errored: {7 - passed}/7")
print("Results saved in:", output_dir)