# =========================================================
# AI CAREER SKILL TWIN - FASTAPI BACKEND
# =========================================================

from fastapi import FastAPI, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException

import os
import shutil


# =========================================================
# NLP
# =========================================================

from backend.nlp.resume_parser import extract_resume_text
from backend.nlp.skill_extractor import extract_skills
from backend.nlp.evidence_analyzer import analyze_skill_evidence
from backend.nlp.semantic_matcher import SemanticSkillMatcher
from backend.ai_resume.resume_analyzer import analyze_resume as analyze_resume_with_gemini

# =========================================================
# SKILL ENGINE
# =========================================================

from backend.engine.domain_database import get_all_role_requirements

from backend.engine.skill_gap_analyzer import (
    analyze_skill_gap
)

from backend.engine.minimum_skill_path import (
    calculate_minimum_skill_path
)

from backend.engine.assessment_engine import (
    get_questions,
    calculate_score
)

from backend.engine.skill_dependency_graph import (
    get_graph_data
)


# =========================================================
# DATABASE
# =========================================================

from database.database import get_db

from database.models import (
    Student,
    SkillRecord,
    AssessmentResult
)

from database.progress_manager import (
    save_progress,
    get_student_progress
)


# =========================================================
# CREATE FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="AI Career Skill Twin API",
    description="AI-powered career skill gap analysis system",
    version="1.0.0"
)
semantic_matcher = SemanticSkillMatcher()


# =========================================================
# UPLOAD FOLDER
# =========================================================

UPLOAD_FOLDER = "uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "message": "AI Career Skill Twin API is running!"
    }


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# =========================================================
# RESUME ANALYSIS
# =========================================================

@app.post("/analyze")
async def analyze_resume(

    file: UploadFile = File(...),
    role: str = Form(...),
    domain: str = Form(...),
    student_id: int | None = Form(None),
    db: Session = Depends(get_db)

):

    # -----------------------------------------------------
    # SAVE UPLOADED FILE
    # -----------------------------------------------------

    file_path = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    with open(
        file_path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )


    # -----------------------------------------------------
    # EXTRACT RESUME TEXT
    # -----------------------------------------------------

    resume_text = extract_resume_text(
        file_path
    )


    # -----------------------------------------------------
    # EXTRACT SKILLS
    # -----------------------------------------------------

    student_skills = extract_skills(
        resume_text
    )


    # -----------------------------------------------------
    # GET TARGET ROLE REQUIREMENTS
    # -----------------------------------------------------

    required_skills = get_all_role_requirements(
    domain,
    role
)
    semantic_analysis = semantic_matcher.analyze_skills(
    student_skills,
    required_skills
)


    # -----------------------------------------------------
    # ANALYZE SKILL GAP
    # -----------------------------------------------------

    skill_gap = analyze_skill_gap(
        student_skills,
        required_skills
    )


    # -----------------------------------------------------
    # CALCULATE MINIMUM SKILL PATH
    # -----------------------------------------------------

    minimum_skill_path = (
        calculate_minimum_skill_path(
            student_skills,
            required_skills
        )
    )


    # -----------------------------------------------------
    # ANALYZE SKILL EVIDENCE
    # -----------------------------------------------------

    skill_evidence = analyze_skill_evidence(
        resume_text,
        student_skills
    )
    # GEMINI RESUME INTELLIGENCE

    gemini_analysis = analyze_resume_with_gemini(
        resume_text,
        role
    )

    # =====================================================
    # CREATE STUDENT RECORD
    # =====================================================



    if student_id is not None:
        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="Student not found."
            )

        student.target_role = role
        db.commit()
        db.refresh(student)

    else:
        student = Student(
            target_role=role
        )

        db.add(student)
        db.commit()
        db.refresh(student)




    # =====================================================
    # SAVE SKILL RECORDS
    # =====================================================

    for skill in student_skills:

        evidence = skill_evidence.get(
            skill,
            {}
        )

        if evidence.get(
            "demonstrated"
        ):

            status = "demonstrated"

        else:

            status = "claimed"


        skill_record = SkillRecord(

            student_id=student.id,

            skill=skill,

            status=status,

            source="resume"

        )

        db.add(
            skill_record
        )


    db.commit()


    # =====================================================
    # CREATE INITIAL LEARNING PROGRESS
    # =====================================================

    # Skills already detected in the resume
    # are initially marked as completed.

    for skill in student_skills:

        save_progress(

            db=db,

            student_id=student.id,

            skill=skill,

            status="Completed",

            progress_percentage=100,

            notes="Skill detected from resume."

        )


    # =====================================================
    # CREATE PROGRESS RECORDS FOR MISSING SKILLS
    # =====================================================

    for skill in skill_gap["skills_missing"]:

        save_progress(

            db=db,

            student_id=student.id,

            skill=skill,

            status="Not Started",

            progress_percentage=0,

            notes="Skill identified as missing for target role."

        )


    # =====================================================
    # RETURN ANALYSIS
    # =====================================================

    return {

        "student_id": student.id,

        "career_role": role,

        "student_skills": student_skills,

        "required_skills": required_skills,

        "skills_you_have": (
    skill_gap["skills_you_have"]
),

"skills_semantically_related": (
    skill_gap["skills_semantically_related"]
),

"skills_missing": (
    skill_gap["skills_missing"]
),

        "minimum_skill_path": (
            minimum_skill_path
        ),

        "skill_evidence": skill_evidence,
        "semantic_analysis": semantic_analysis,
        "gemini_analysis": gemini_analysis
    }


# =========================================================
# GET ASSESSMENT QUESTIONS
# =========================================================


@app.get("/assessment/{skill}")
def get_skill_assessment(skill: str):
    questions = get_questions(skill)

    if not questions:
        return {
            "skill": skill,
            "questions": [],
            "message": "No assessment is currently available for this skill."
        }

    safe_questions = [
        {
            "question": question["question"],
            "options": question["options"]
        }
        for question in questions
    ]

    return {
        "skill": skill,
        "questions": safe_questions
    }


# =========================================================
# SUBMIT ASSESSMENT
# =========================================================

@app.post(
    "/assessment/{skill}/submit"
)
def submit_skill_assessment(

    skill: str,

    answers: list[str],

    student_id: int,

    db: Session = Depends(get_db)

):

    # -----------------------------------------------------
    # CALCULATE SCORE
    # -----------------------------------------------------

    result = calculate_score(
        skill,
        answers
    )


    # -----------------------------------------------------
    # SAVE ASSESSMENT RESULT
    # -----------------------------------------------------

    assessment_record = AssessmentResult(

        student_id=student_id,

        skill=skill,

        score=result["score"],

        correct_answers=(
            result["correct_answers"]
        ),

        total_questions=(
            result["total_questions"]
        ),

        proficiency=result["level"]

    )


    db.add(
        assessment_record
    )

    db.commit()

    db.refresh(
        assessment_record
    )


    # =====================================================
    # UPDATE LEARNING PROGRESS
    # =====================================================

    score = result["score"]


    if score >= 80:

        status = "Completed"

    elif score >= 40:

        status = "In Progress"

    else:

        status = "Needs Improvement"


    save_progress(

        db=db,

        student_id=student_id,

        skill=skill,

        status=status,

        progress_percentage=score,

        notes=(
            f"Assessment completed with "
            f"{score:.0f}% score."
        )

    )


    # =====================================================
    # RETURN RESULT
    # =====================================================

    return {

        "assessment_id":
            assessment_record.id,

        "student_id":
            student_id,

        "skill":
            skill,

        "score":
            result["score"],

        "correct_answers":
            result["correct_answers"],

        "total_questions":
            result["total_questions"],

        "level":
            result["level"],

        "progress_status":
            status

    }


# =========================================================
# SKILL DEPENDENCY GRAPH
# =========================================================


@app.get("/skill-graph/{role}")
def get_skill_dependency_graph(
    role: str,
    domain: str = "Computer Science & AI"
):
    try:
        required_skills = get_all_role_requirements(
            domain,
            role
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    graph_data = get_graph_data(required_skills)

    return {
        "career_role": role,
        "domain": domain,
        "required_skills": required_skills,
        "graph": graph_data
    }


# =========================================================
# GET LEARNING PROGRESS
# =========================================================

@app.get(
    "/progress/{student_id}"
)
def get_learning_progress(

    student_id: int,

    db: Session = Depends(get_db)

):

    progress_records = (
        get_student_progress(
            db,
            student_id
        )
    )


    progress_data = []


    for record in progress_records:

        progress_data.append({

            "id":
                record.id,

            "student_id":
                record.student_id,

            "skill":
                record.skill,

            "status":
                record.status,

            "progress_percentage":
                record.progress_percentage,

            "notes":
                record.notes

        })


    return {

        "student_id":
            student_id,

        "progress":
            progress_data

    }


# =========================================================
# UPDATE LEARNING PROGRESS MANUALLY
# =========================================================

@app.put(
    "/progress/{student_id}/{skill}"
)
def update_learning_progress(

    student_id: int,

    skill: str,

    status: str,

    progress_percentage: float = 0,

    notes: str = None,

    db: Session = Depends(get_db)

):

    # -----------------------------------------------------
    # VALIDATE PROGRESS
    # -----------------------------------------------------

    if progress_percentage < 0:

        progress_percentage = 0


    if progress_percentage > 100:

        progress_percentage = 100


    # -----------------------------------------------------
    # SAVE PROGRESS
    # -----------------------------------------------------

    progress = save_progress(

        db=db,

        student_id=student_id,

        skill=skill,

        status=status,

        progress_percentage=(
            progress_percentage
        ),

        notes=notes

    )


    # -----------------------------------------------------
    # RETURN UPDATED DATA
    # -----------------------------------------------------

    return {

        "message":
            "Learning progress updated successfully.",

        "id":
            progress.id,

        "student_id":
            progress.student_id,

        "skill":
            progress.skill,

        "status":
            progress.status,

        "progress_percentage":
            progress.progress_percentage,

        "notes":
            progress.notes

    }

# =========================================================
# GET ASSESSMENT HISTORY
# =========================================================

@app.get("/assessment-history/{student_id}")
def get_assessment_history(
    student_id: int,
    db: Session = Depends(get_db)
):
    assessment_records = (
        db.query(AssessmentResult)
        .filter(AssessmentResult.student_id == student_id)
        .order_by(AssessmentResult.id.desc())
        .all()
    )

    return {
        "student_id": student_id,
        "assessment_history": [
            {
                "id": record.id,
                "skill": record.skill,
                "score": record.score,
                "correct_answers": record.correct_answers,
                "total_questions": record.total_questions,
                "proficiency": record.proficiency
            }
            for record in assessment_records
        ]
    }


# =========================================================
# MEMBER 3 - LEARNING & ASSESSMENT ASSISTANT
# =========================================================

from pydantic import BaseModel, Field
import json

from backend.learning_assistant.service import (
    generate_roadmap,
    recommend_resources,
    generate_quiz,
    evaluate_quiz,
    generate_interview_questions,
)
from database.models import GeneratedQuiz, LearningTopicProgress
# Create any newly introduced additive tables (existing tables are preserved).
from database import init_db as _database_init


class RoadmapRequest(BaseModel):
    student_id: int | None = None
    career_role: str = Field(min_length=1, max_length=160)
    missing_skills: list[str] = Field(default_factory=list)
    known_skills: list[str] = Field(default_factory=list)
    learning_path: list[str] = Field(default_factory=list)
    duration_weeks: int = Field(default=4, ge=1, le=12)


class ResourceRequest(BaseModel):
    skills: list[str] = Field(default_factory=list)


class QuizRequest(BaseModel):
    student_id: int
    skill: str = Field(min_length=1, max_length=120)
    count: int = Field(default=5, ge=1, le=10)


class QuizSubmitRequest(BaseModel):
    answers: list[str]


class TopicProgressItem(BaseModel):
    skill: str | None = None
    topic: str = Field(min_length=1, max_length=500)
    completed: bool = False


class TopicProgressRequest(BaseModel):
    topics: list[TopicProgressItem] = Field(default_factory=list)


class InterviewRequest(BaseModel):
    career_role: str = Field(min_length=1, max_length=160)
    skills: list[str] = Field(default_factory=list)
    count: int = Field(default=8, ge=1, le=15)


@app.post("/learning-assistant/roadmap")
def create_personalized_roadmap(payload: RoadmapRequest):
    """Generate a roadmap from the resume analyzer's skill-gap output."""
    try:
        result = generate_roadmap(
            career_role=payload.career_role,
            missing_skills=payload.missing_skills,
            known_skills=payload.known_skills,
            learning_path=payload.learning_path,
            duration_weeks=payload.duration_weeks,
        )
        result["student_id"] = payload.student_id
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/learning-assistant/resources")
def get_learning_resources(payload: ResourceRequest):
    return recommend_resources(payload.skills)


@app.post("/learning-assistant/quiz")
def create_generated_quiz(payload: QuizRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == payload.student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found. Analyze a resume first.")
    generated = generate_quiz(payload.skill, payload.count)
    quiz = GeneratedQuiz(
        student_id=payload.student_id,
        skill=payload.skill,
        questions_json=json.dumps(generated["questions"]),
        submitted=0,
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    # Correct answers and explanations remain on the server until submission.
    public_questions = [
        {"question": q["question"], "options": q["options"]}
        for q in generated["questions"]
    ]
    return {"quiz_id": quiz.id, "student_id": quiz.student_id, "skill": quiz.skill,
            "questions": public_questions, "generation_method": generated["generation_method"]}


@app.post("/learning-assistant/quiz/{quiz_id}/submit")
def submit_generated_quiz(quiz_id: int, payload: QuizSubmitRequest, db: Session = Depends(get_db)):
    quiz = db.query(GeneratedQuiz).filter(GeneratedQuiz.id == quiz_id).first()
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found.")
    if quiz.submitted:
        raise HTTPException(status_code=409, detail="This quiz has already been submitted.")
    questions = json.loads(quiz.questions_json)
    try:
        result = evaluate_quiz(questions, payload.answers)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    quiz.submitted = 1
    quiz.result_json = json.dumps(result)
    db.add(AssessmentResult(
        student_id=quiz.student_id,
        skill=quiz.skill,
        score=result["score"],
        correct_answers=result["correct_answers"],
        total_questions=result["total_questions"],
        proficiency=result["level"],
    ))
    status = "Completed" if result["score"] >= 80 else "In Progress" if result["score"] >= 40 else "Needs Improvement"
    save_progress(db=db, student_id=quiz.student_id, skill=quiz.skill, status=status,
                  progress_percentage=result["score"],
                  notes=f"Generated quiz completed with {result['score']:.0f}% score.")
    db.commit()
    return {"quiz_id": quiz.id, "student_id": quiz.student_id, "skill": quiz.skill, **result,
            "progress_status": status}


@app.post("/learning-assistant/interview")
def get_interview_practice(payload: InterviewRequest):
    try:
        return generate_interview_questions(payload.career_role, payload.skills, payload.count)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/learning-assistant/progress/{student_id}")
def get_learning_dashboard(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    progress = get_student_progress(db, student_id)
    assessments = (db.query(AssessmentResult)
                   .filter(AssessmentResult.student_id == student_id)
                   .order_by(AssessmentResult.id.desc()).all())
    records = [{"skill": p.skill, "status": p.status,
                "progress_percentage": p.progress_percentage, "notes": p.notes} for p in progress]
    topic_records = (db.query(LearningTopicProgress)
                     .filter(LearningTopicProgress.student_id == student_id).all())
    average = round(sum(a.score for a in assessments) / len(assessments), 2) if assessments else 0
    return {
        "student_id": student_id,
        "career_role": student.target_role,
        "skills_tracked": len(records),
        "completed_skills": sum(
    1 for p in records
    if str(p.get("status", "")).casefold() == "completed"
),
        "average_assessment_score": average,
        "assessment_attempts": len(assessments),
        "progress": records,
        "completed_topics": sum(1 for item in topic_records if item.completed),
        "total_topics": len(topic_records),
        "topic_progress": [{"skill": item.skill, "topic": item.topic, "completed": bool(item.completed)} for item in topic_records],
        "assessment_history": [{"skill": a.skill, "score": a.score, "level": a.proficiency,
                                "correct_answers": a.correct_answers, "total_questions": a.total_questions}
                               for a in assessments],
    }


@app.put("/learning-assistant/progress/{student_id}/topics")
def update_topic_progress(student_id: int, payload: TopicProgressRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    updated = 0
    for item in payload.topics:
        record = (db.query(LearningTopicProgress)
                  .filter(LearningTopicProgress.student_id == student_id,
                          LearningTopicProgress.topic == item.topic).first())
        if record is None:
            record = LearningTopicProgress(student_id=student_id, skill=item.skill,
                                           topic=item.topic, completed=int(item.completed))
            db.add(record)
        else:
            record.skill = item.skill
            record.completed = int(item.completed)
        updated += 1
    db.commit()
    return {"student_id": student_id, "topics_updated": updated,
            "completed_topics": db.query(LearningTopicProgress).filter(
                LearningTopicProgress.student_id == student_id,
                LearningTopicProgress.completed == 1).count()}
