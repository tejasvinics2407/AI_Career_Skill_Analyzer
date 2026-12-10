
import pytest

from backend.ai_resume import resume_analyzer


def test_empty_resume_raises_error():
    with pytest.raises(ValueError, match="Resume text cannot be empty"):
        resume_analyzer.analyze_resume("", "Machine Learning Engineer")


def test_resume_analysis_calls_gemini(monkeypatch):
    captured = {}

    def fake_gemini(prompt):
        captured["prompt"] = prompt
        return "Mock Gemini resume analysis"

    monkeypatch.setattr(resume_analyzer, "ask_gemini", fake_gemini)

    result = resume_analyzer.analyze_resume(
        "Python, SQL and Machine Learning",
        "Machine Learning Engineer"
    )

    assert result == "Mock Gemini resume analysis"
    assert "Python, SQL and Machine Learning" in captured["prompt"]
    assert "Machine Learning Engineer" in captured["prompt"]
    assert "PROFESSIONAL SUMMARY" in captured["prompt"]
