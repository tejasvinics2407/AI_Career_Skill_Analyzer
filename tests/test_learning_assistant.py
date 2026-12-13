"""Tests for Member 3 learning assistant features."""
import json

from fastapi.testclient import TestClient

from backend.main import app
from database.database import SessionLocal
from database.models import Student, GeneratedQuiz

client = TestClient(app)


def _student_id():
    db = SessionLocal()
    try:
        student = Student(target_role="Machine Learning Engineer")
        db.add(student)
        db.commit()
        db.refresh(student)
        return student.id
    finally:
        db.close()


def test_personalized_roadmap_uses_missing_skills_only():
    response = client.post("/learning-assistant/roadmap", json={
        "career_role": "Machine Learning Engineer",
        "missing_skills": ["Python", "Statistics", "Machine Learning"],
        "known_skills": ["SQL"],
        "learning_path": ["Python", "Statistics", "Machine Learning"],
        "duration_weeks": 4,
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data["weeks"]) == 4
    assert "SQL" not in str(data["weeks"])
    assert "Python" in str(data["weeks"])


def test_resources_return_links_for_each_skill():
    response = client.post("/learning-assistant/resources", json={"skills": ["Python", "Statistics"]})
    assert response.status_code == 200
    data = response.json()["recommendations"]
    assert len(data) == 2
    assert all(item["resources"][0]["url"].startswith("https://") for item in data)


def test_quiz_keeps_answers_server_side_and_evaluates():
    student_id = _student_id()
    created = client.post("/learning-assistant/quiz", json={"student_id": student_id, "skill": "Python", "count": 5})
    assert created.status_code == 200
    quiz = created.json()
    assert len(quiz["questions"]) == 5
    assert all("answer" not in q for q in quiz["questions"])

    db = SessionLocal()
    try:
        stored = db.query(GeneratedQuiz).filter(GeneratedQuiz.id == quiz["quiz_id"]).first()
        answers = [q["answer"] for q in json.loads(stored.questions_json)]
    finally:
        db.close()

    submitted = client.post(f"/learning-assistant/quiz/{quiz['quiz_id']}/submit", json={"answers": answers})
    assert submitted.status_code == 200
    result = submitted.json()
    assert result["score"] == 100
    assert len(result["feedback"]) == 5
    assert result["progress_status"] == "Completed"


def test_interview_questions_are_role_specific_and_counted():
    response = client.post("/learning-assistant/interview", json={
        "career_role": "Machine Learning Engineer", "skills": ["Python", "Machine Learning"], "count": 8
    })
    assert response.status_code == 200
    assert len(response.json()["questions"]) == 8


def test_topic_progress_is_saved_and_returned():
    student_id = _student_id()
    saved = client.put(f"/learning-assistant/progress/{student_id}/topics", json={"topics": [
        {"skill": "Python", "topic": "Complete Python practice", "completed": True},
        {"skill": "Python", "topic": "Build a small script", "completed": False},
    ]})
    assert saved.status_code == 200
    dashboard = client.get(f"/learning-assistant/progress/{student_id}")
    assert dashboard.status_code == 200
    data = dashboard.json()
    assert data["completed_topics"] == 1
    assert data["total_topics"] == 2
