"""Member 3 learning and assessment services.

Gemini is used when configured. Every feature has a deterministic fallback so
local development and demos still work without an API key or network access.
"""
from __future__ import annotations
import json
import re
from typing import Any


def _ask_ai(prompt: str) -> str | None:
    """Call the existing Gemini client lazily; never fail app startup."""
    try:
        from backend.ai_resume.gemini_client import ask_gemini
        response = ask_gemini(prompt)
        if response and not response.lower().startswith("gemini is temporarily unavailable"):
            return response
    except Exception:
        return None
    return None


def _extract_json(text: str) -> Any | None:
    if not text:
        return None
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(cleaned[start:end + 1])
            except json.JSONDecodeError:
                return None
    return None


def _unique(values: list[str]) -> list[str]:
    seen, result = set(), []
    for value in values or []:
        if isinstance(value, str) and value.strip() and value.casefold() not in seen:
            seen.add(value.casefold())
            result.append(value.strip())
    return result


def generate_roadmap(career_role: str, missing_skills: list[str], known_skills: list[str] | None = None,
                     learning_path: list[str] | None = None, duration_weeks: int = 4) -> dict:
    """Create a weekly roadmap based only on the student's actual skill gaps."""
    if not 1 <= duration_weeks <= 12:
        raise ValueError("duration_weeks must be between 1 and 12")
    known = {s.casefold() for s in _unique(known_skills or [])}
    gaps = _unique(missing_skills)
    gap_lookup = {s.casefold(): s for s in gaps}
    ordered = _unique(learning_path or [])
    skills = [gap_lookup[s.casefold()] for s in ordered if s.casefold() in gap_lookup]
    skills += [s for s in gaps if s.casefold() not in {x.casefold() for x in skills}]
    skills = [s for s in skills if s.casefold() not in known]
    if not skills:
        return {"career_role": career_role, "duration_weeks": duration_weeks, "weeks": [],
                "message": "No missing skills were provided. Your current resume analysis shows no learning gaps for this roadmap."}

    prompt = f"""Create a practical {duration_weeks}-week learning roadmap for career role {career_role}.
Only cover these missing skills in this preferred prerequisite order: {skills}.
Known skills (do not schedule as beginner topics): {list(known)}.
Return ONLY valid JSON with key weeks, an array of exactly {duration_weeks} objects.
Each object must contain title, skills (array), topics (2-4 strings), objectives (2-3 strings),
tasks (2-4 actionable strings), and deliverable (string). Distribute all missing skills sensibly.
Do not invent certifications or claim the student has completed anything."""
    parsed = _extract_json(_ask_ai(prompt) or "")
    candidates = parsed.get("weeks") if isinstance(parsed, dict) else None
    if isinstance(candidates, list) and len(candidates) == duration_weeks:
        weeks = []
        for i, item in enumerate(candidates, 1):
            if not isinstance(item, dict):
                break
            weeks.append({"week": i, "title": str(item.get("title") or f"Week {i}: Skill development"),
                          "skills": _unique(item.get("skills", [])), "topics": _unique(item.get("topics", [])),
                          "objectives": _unique(item.get("objectives", [])), "tasks": _unique(item.get("tasks", [])),
                          "deliverable": str(item.get("deliverable") or "Complete the week's practice tasks.")})
        if len(weeks) == duration_weeks:
            return {"career_role": career_role, "duration_weeks": duration_weeks, "weeks": weeks, "generation_method": "gemini"}

    buckets = [[] for _ in range(duration_weeks)]
    for index, skill in enumerate(skills):
        buckets[min(index * duration_weeks // len(skills), duration_weeks - 1)].append(skill)
    weeks = []
    for i, bucket in enumerate(buckets, 1):
        if not bucket:
            weeks.append({"week": i, "title": f"Week {i}: Practice and consolidation", "skills": [],
                          "topics": ["Review earlier concepts", "Solve applied exercises"],
                          "objectives": ["Strengthen previously introduced concepts"],
                          "tasks": ["Revise notes", "Complete a practice exercise"],
                          "deliverable": "A short revision exercise and learning notes."})
        else:
            weeks.append({"week": i, "title": f"Week {i}: {', '.join(bucket)}", "skills": bucket,
                          "topics": [f"Fundamentals of {s}" for s in bucket] + [f"Practical applications of {s}" for s in bucket],
                          "objectives": [f"Explain the core concepts of {s}" for s in bucket],
                          "tasks": [f"Study the fundamentals of {s}" for s in bucket] + [f"Complete a hands-on exercise using {s}" for s in bucket],
                          "deliverable": f"A mini exercise demonstrating learning in {', '.join(bucket)}."})
    return {"career_role": career_role, "duration_weeks": duration_weeks, "weeks": weeks, "generation_method": "fallback"}


RESOURCE_CATALOG = {
    "python": [{"title": "Python Tutorial", "provider": "Python Docs", "url": "https://docs.python.org/3/tutorial/", "type": "Documentation"}, {"title": "Scientific Computing with Python", "provider": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/", "type": "Course"}],
    "sql": [{"title": "SQL Tutorial", "provider": "SQLBolt", "url": "https://sqlbolt.com/", "type": "Interactive tutorial"}, {"title": "PostgreSQL Tutorial", "provider": "PostgreSQL", "url": "https://www.postgresql.org/docs/current/tutorial.html", "type": "Documentation"}],
    "machine learning": [{"title": "Machine Learning Crash Course", "provider": "Google", "url": "https://developers.google.com/machine-learning/crash-course", "type": "Course"}, {"title": "Scikit-learn User Guide", "provider": "Scikit-learn", "url": "https://scikit-learn.org/stable/user_guide.html", "type": "Documentation"}],
    "statistics": [{"title": "Statistics and Probability", "provider": "Khan Academy", "url": "https://www.khanacademy.org/math/statistics-probability", "type": "Course"}],
    "numpy": [{"title": "NumPy Quickstart", "provider": "NumPy", "url": "https://numpy.org/doc/stable/user/quickstart.html", "type": "Documentation"}],
    "pandas": [{"title": "10 minutes to pandas", "provider": "Pandas", "url": "https://pandas.pydata.org/docs/user_guide/10min.html", "type": "Tutorial"}],
    "deep learning": [{"title": "Deep Learning Specialization", "provider": "DeepLearning.AI", "url": "https://www.deeplearning.ai/courses/deep-learning-specialization/", "type": "Course"}, {"title": "PyTorch Tutorials", "provider": "PyTorch", "url": "https://pytorch.org/tutorials/", "type": "Documentation"}],
    "tensorflow": [{"title": "TensorFlow Tutorials", "provider": "TensorFlow", "url": "https://www.tensorflow.org/tutorials", "type": "Documentation"}],
    "pytorch": [{"title": "PyTorch Tutorials", "provider": "PyTorch", "url": "https://pytorch.org/tutorials/", "type": "Documentation"}],
    "git": [{"title": "Pro Git Book", "provider": "Git", "url": "https://git-scm.com/book/en/v2", "type": "Book"}],
    "javascript": [{"title": "JavaScript Guide", "provider": "MDN", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "type": "Documentation"}],
    "html": [{"title": "HTML Learn", "provider": "MDN", "url": "https://developer.mozilla.org/en-US/docs/Learn/HTML", "type": "Tutorial"}],
    "css": [{"title": "CSS Learn", "provider": "MDN", "url": "https://developer.mozilla.org/en-US/docs/Learn/CSS", "type": "Tutorial"}],
}


def recommend_resources(skills: list[str]) -> dict:
    from urllib.parse import quote_plus
    result = []
    for skill in _unique(skills):
        resources = RESOURCE_CATALOG.get(skill.casefold())
        if not resources:
            resources = [{"title": f"{skill} learning resources", "provider": "Search suggestion",
                          "url": "https://www.google.com/search?q=" + quote_plus(skill + " official documentation tutorial"), "type": "Curated search"}]
        result.append({"skill": skill, "resources": resources})
    return {"recommendations": result}


def _fallback_quiz(skill: str, count: int) -> list[dict]:
    bank = {
        "python": [
            ("Which Python type stores an ordered, changeable collection?", ["list", "tuple", "set", "str"], "list", "A list preserves order and can be modified."),
            ("Which keyword defines a function in Python?", ["func", "def", "function", "lambda"], "def", "The def keyword begins a standard function definition."),
            ("What does len(values) return for a list?", ["The final index", "The number of elements", "The memory size", "The data type"], "The number of elements", "len() returns the number of items in a collection."),
            ("Which structure stores unique values?", ["list", "tuple", "set", "string"], "set", "A set stores distinct hashable elements."),
            ("Which block handles an exception?", ["catch", "except", "error", "rescue"], "except", "Python uses try/except blocks to handle exceptions."),
        ],
        "sql": [
            ("Which clause filters rows before grouping?", ["WHERE", "ORDER BY", "HAVING", "LIMIT"], "WHERE", "WHERE filters individual rows before aggregation."),
            ("Which command retrieves records?", ["INSERT", "SELECT", "UPDATE", "DELETE"], "SELECT", "SELECT queries data from one or more tables."),
            ("Which clause filters aggregated groups?", ["WHERE", "HAVING", "FROM", "DISTINCT"], "HAVING", "HAVING applies conditions to grouped results."),
            ("Which join returns matching rows from both tables?", ["INNER JOIN", "CROSS JOIN", "FULL JOIN", "SELF JOIN"], "INNER JOIN", "INNER JOIN returns rows satisfying the join condition."),
            ("Which function counts rows?", ["SUM()", "AVG()", "COUNT()", "ROUND()"], "COUNT()", "COUNT() returns the number of rows or non-NULL values, depending on its argument."),
        ],
        "machine learning": [
            ("What is supervised learning based on?", ["Labeled examples", "No data", "Only rewards", "Manual rules only"], "Labeled examples", "Supervised models learn from examples containing target labels."),
            ("Which task predicts a category?", ["Regression", "Classification", "Clustering", "Compression"], "Classification", "Classification predicts discrete class labels."),
            ("What is overfitting?", ["Poor training fit", "Memorizing training patterns and generalizing poorly", "No model parameters", "Missing labels"], "Memorizing training patterns and generalizing poorly", "An overfit model performs well on training data but poorly on unseen data."),
            ("Why use a test set?", ["Tune every parameter", "Estimate performance on unseen data", "Increase training labels", "Remove features"], "Estimate performance on unseen data", "A held-out test set estimates generalization to unseen examples."),
            ("Which metric is common for classification?", ["Accuracy", "Mean squared error only", "R-squared only", "Silhouette only"], "Accuracy", "Accuracy is the fraction of predictions that are correct."),
        ],
    }
    generic = [
        (f"What is a good first step when learning {skill}?", ["Understand its core concepts", "Skip fundamentals", "Avoid practice", "Memorize unrelated facts"], "Understand its core concepts", f"Learning the fundamentals of {skill} provides a foundation for practical work."),
        (f"How can you build practical ability in {skill}?", ["Complete a small project", "Only read titles", "Avoid feedback", "Skip examples"], "Complete a small project", "A focused project helps apply concepts and reveal knowledge gaps."),
        (f"What should you do when an exercise in {skill} fails?", ["Review the error and revise", "Ignore the result", "Delete all work", "Guess randomly"], "Review the error and revise", "Debugging and reflection turn mistakes into learning opportunities."),
        (f"How should you compare two approaches to a {skill} problem?", ["Compare evidence and trade-offs", "Choose randomly", "Ignore requirements", "Use the longest approach"], "Compare evidence and trade-offs", "Compare correctness, constraints, maintainability and performance."),
        (f"How can you check whether your {skill} solution works?", ["Test it against expected cases", "Assume it works", "Skip validation", "Only rename variables"], "Test it against expected cases", "Validation against expected cases helps identify errors and limitations."),
    ]
    rows = list(bank.get(skill.casefold(), generic))
    while len(rows) < count:
        rows.append(generic[len(rows) % len(generic)])
    return [{"question": q, "options": opts, "answer": ans, "explanation": exp} for q, opts, ans, exp in rows[:count]]


def generate_quiz(skill: str, count: int = 5) -> dict:
    if not 1 <= count <= 10:
        raise ValueError("count must be between 1 and 10")
    prompt = f"Create {count} multiple-choice questions assessing practical beginner-to-intermediate knowledge of {skill}. Return only JSON: {{\"questions\":[{{\"question\":string,\"options\":[four strings],\"answer\":one exact option,\"explanation\":string}}]}}. Questions must be unambiguous and distinct."
    parsed = _extract_json(_ask_ai(prompt) or "")
    candidates = parsed.get("questions") if isinstance(parsed, dict) else None
    valid = []
    if isinstance(candidates, list):
        for q in candidates:
            if isinstance(q, dict) and isinstance(q.get("question"), str) and isinstance(q.get("options"), list) and len(q["options"]) == 4 and q.get("answer") in q["options"]:
                valid.append({"question": q["question"], "options": [str(x) for x in q["options"]], "answer": q["answer"], "explanation": str(q.get("explanation") or f"The correct answer is {q['answer']}.")})
    method = "gemini" if len(valid) >= count else "fallback"
    if len(valid) < count:
        valid = _fallback_quiz(skill, count)
    return {"skill": skill, "questions": valid[:count], "generation_method": method}


def evaluate_quiz(questions: list[dict], answers: list[str]) -> dict:
    if not questions:
        raise ValueError("No quiz questions were supplied")
    if len(answers) != len(questions):
        raise ValueError("Please submit exactly one answer for every question")
    feedback, correct = [], 0
    for index, (question, answer) in enumerate(zip(questions, answers), 1):
        expected = question.get("answer")
        is_correct = answer == expected
        correct += int(is_correct)
        feedback.append({"question_number": index, "question": question.get("question", ""), "your_answer": answer,
                         "correct_answer": expected, "is_correct": is_correct,
                         "explanation": question.get("explanation", "Review the concept and try another practice question.")})
    total = len(questions)
    score = round(correct / total * 100, 2)
    level = "Advanced" if score >= 80 else "Intermediate" if score >= 60 else "Beginner" if score >= 40 else "Needs Improvement"
    return {"score": score, "correct_answers": correct, "total_questions": total, "level": level, "feedback": feedback}


def generate_interview_questions(career_role: str, skills: list[str], count: int = 8) -> dict:
    if not 1 <= count <= 15:
        raise ValueError("count must be between 1 and 15")
    selected = _unique(skills)[:8]
    prompt = f"Generate {count} role-specific technical interview practice questions for {career_role}. Skill areas: {selected}. Return only JSON {{\"questions\":[{{\"question\":string,\"skill\":string,\"difficulty\":\"Beginner|Intermediate|Advanced\",\"what_to_cover\":[string]}}]}}. Include conceptual, practical and scenario questions. Do not include answers."
    parsed = _extract_json(_ask_ai(prompt) or "")
    candidates = parsed.get("questions") if isinstance(parsed, dict) else None
    valid = []
    if isinstance(candidates, list):
        for item in candidates:
            if isinstance(item, dict) and isinstance(item.get("question"), str):
                valid.append({"question": item["question"], "skill": str(item.get("skill") or "General"),
                              "difficulty": str(item.get("difficulty") or "Intermediate"), "what_to_cover": _unique(item.get("what_to_cover", []))})
    method = "gemini" if len(valid) >= count else "fallback"
    templates = [
        ("Explain the core concepts of {skill} and where they are used.", "Beginner", ["Definition", "Main concepts", "Example application"]),
        ("Describe a practical problem you could solve using {skill}. How would you approach it?", "Intermediate", ["Problem framing", "Approach", "Trade-offs"]),
        ("What common mistakes occur when working with {skill}, and how would you detect them?", "Intermediate", ["Failure cases", "Debugging or validation", "Prevention"]),
        ("How would you evaluate whether your solution using {skill} is effective?", "Advanced", ["Evaluation criteria", "Metrics", "Limitations"]),
    ]
    skills_for_questions = selected or [career_role]
    while len(valid) < count:
        idx = len(valid)
        skill = skills_for_questions[idx % len(skills_for_questions)]
        template = templates[idx % len(templates)]
        valid.append({"question": template[0].format(skill=skill), "skill": skill, "difficulty": template[1], "what_to_cover": template[2]})
    return {"career_role": career_role, "questions": valid[:count], "generation_method": method}
