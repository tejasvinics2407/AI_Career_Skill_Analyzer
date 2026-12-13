# Member 3 — AI Learning and Assessment Assistant

This implementation adds six connected features to AI Career Skill Twin:

1. **Personalized learning roadmap** — creates a week-by-week plan from the selected role, missing skills, known skills, and the existing minimum skill path. Already-known skills are filtered out.
2. **Learning resource recommendations** — returns documentation, tutorials, and courses for common skills, with a clearly labelled search suggestion when no curated resource is configured.
3. **AI skill quiz generation** — generates multiple-choice questions for a selected skill. Correct answers and explanations are stored on the server and are not sent to the browser before submission.
4. **Answer evaluation and feedback** — scores the submitted quiz, gives per-question explanations, and updates the student's learning progress.
5. **Technical interview preparation** — generates role- and skill-specific practice questions with difficulty labels and points to cover.
6. **Learning progress tracking** — records skill progress, quiz history, and completed roadmap tasks in SQLite.

## Setup

From the project root, install dependencies:

```bash
python -m pip install -r requirements.txt
```

Optional: create a `.env` file in the project root to enable Gemini generation:

```env
GEMINI_API_KEY=your_gemini_api_key
# Optional; defaults to gemini-2.5-flash
GEMINI_MODEL=gemini-2.5-flash
```

The application has deterministic fallback behavior when Gemini is not configured or unavailable. The fallback is intended to keep local demos usable; dynamic AI-generated content requires a valid API key and an available Gemini model.

Initialize the SQLite database (the FastAPI module also creates missing tables on import):

```bash
python -m database.init_db
```

Start the backend in one terminal:

```bash
uvicorn backend.main:app --reload
```

Start the Streamlit frontend in another terminal:

```bash
streamlit run frontend/app.py
```

## Member 3 API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/learning-assistant/roadmap` | Generate a personalized weekly roadmap |
| POST | `/learning-assistant/resources` | Recommend resources for skills |
| POST | `/learning-assistant/quiz` | Generate and store a quiz; returns questions without answers |
| POST | `/learning-assistant/quiz/{quiz_id}/submit` | Evaluate a quiz and return explanations |
| POST | `/learning-assistant/interview` | Generate technical interview practice questions |
| GET | `/learning-assistant/progress/{student_id}` | Retrieve skill, quiz, and topic progress |
| PUT | `/learning-assistant/progress/{student_id}/topics` | Save completed roadmap tasks |

Interactive API documentation is available at `http://127.0.0.1:8000/docs` while the backend is running.

## Validation performed

- Python syntax compilation passed for the new service, backend, database models, and Streamlit frontend.
- Five Member 3 API integration tests passed, covering roadmap, resources, secure quiz submission/evaluation, interview questions, and persisted topic progress.
- The complete available pytest suite passed after adding a non-personal sample resume fixture required by the repository's existing parser/extractor tests.

## Notes

- Existing teammate modules and the existing static assessment flow are retained.
- Database changes are additive: two new SQLite tables are used for generated quiz sessions and roadmap topic completion.
- O*NET CSV files are optional; the project's built-in role database remains available if the O*NET bundle is absent.
- Do not commit `.env`, real uploaded resumes, or the SQLite database.
