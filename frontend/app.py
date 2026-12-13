
import streamlit as st
import requests
import networkx as nx
import plotly.graph_objects as go

from backend.engine.domain_database import (
    get_all_domains,
    get_all_roles,
    get_all_role_requirements
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Career Skill Twin",
    page_icon="🎯",
    layout="wide"
)


# =========================================================
# CUSTOM STYLING
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 45px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 18px;
        opacity: 0.8;
        margin-bottom: 30px;
    }

    .roadmap-step {
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(128,128,128,0.3);
        margin-bottom: 8px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# TITLE
# =========================================================

st.markdown(
    '<div class="main-title">🎯 AI Career Skill Twin</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze your resume, discover your skill gaps, '
    'test your skills, and build a personalized career roadmap.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# BACKEND
# =========================================================

BACKEND_URL = "http://127.0.0.1:8000"


# =========================================================
# SESSION STATE
# =========================================================

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "student_id" not in st.session_state:
    st.session_state.student_id = None

if "assessment_skill" not in st.session_state:
    st.session_state.assessment_skill = None

if "assessment_questions" not in st.session_state:
    st.session_state.assessment_questions = []

if "assessment_result" not in st.session_state:
    st.session_state.assessment_result = None


# =========================================================
# RESUME & CAREER TARGET
# =========================================================

st.header("📄 Resume & Career Target")

col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx"]
    )

with col2:
    domain = st.selectbox(
    "🌐 Select your career domain",
    get_all_domains()
)

role = st.selectbox(
    "🎯 Select your target career role",
    get_all_roles(domain)
)

st.write("")


# =========================================================
# ANALYZE RESUME
# =========================================================

if st.button(
    "🚀 Analyze My Skills",
    use_container_width=True
):

    if uploaded_file is None:
        st.warning(
            "⚠️ Please upload your resume first."
        )

    else:
        with st.spinner(
            "🔍 Analyzing your resume..."
        ):

            try:
                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                }

                data = {
                    "role": role,
                    "domain": domain
            }

                if st.session_state.student_id is not None:
                    data["student_id"] = st.session_state.student_id

                response = requests.post(
                    f"{BACKEND_URL}/analyze",
                    files=files,
                    data=data
                )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state.analysis_result = result

                    # Store database student ID
                    st.session_state.student_id = (
                        result.get("student_id")
                    )

                    # Reset assessment
                    st.session_state.assessment_skill = None
                    st.session_state.assessment_questions = []
                    st.session_state.assessment_result = None
                    # Clear Member 3 outputs when a new resume/role is analyzed.
                    for member3_key in [
                        "member3_roadmap", "member3_resources", "member3_active_quiz",
                        "member3_quiz_result", "member3_interview_questions", "member3_progress_data",
                    ]:
                        st.session_state.pop(member3_key, None)

                    st.success(
                        "🎉 Resume analysis completed successfully!"
                    )

                else:
                    st.error(
                        "❌ The backend returned an error."
                    )

                    st.code(
                        response.text
                    )

            except requests.exceptions.ConnectionError:
                st.error(
                    "❌ Cannot connect to the FastAPI backend."
                )

                st.info(
                    "Make sure the FastAPI server is running "
                    "on http://127.0.0.1:8000"
                )

            except Exception as e:
                st.error(
                    f"❌ An unexpected error occurred: {e}"
                )


# =====================================================
# DISPLAY ANALYSIS
# =====================================================

if st.session_state.analysis_result is not None:

    result = st.session_state.analysis_result

    # -----------------------------------------------------
    # GET DATA
    # -----------------------------------------------------

    career_role = result["career_role"]

    student_skills = result["student_skills"]

    required_skills = result["required_skills"]

    skills_you_have = result["skills_you_have"]

    skills_semantically_related = result.get(
        "skills_semantically_related",
        []
    )

    skills_missing = result["skills_missing"]

    minimum_skill_path = result.get(
        "minimum_skill_path",
        []
    )

    skill_evidence = result.get(
        "skill_evidence",
        {}
    )


    # =====================================================
    # MATCH PERCENTAGE
    # =====================================================

    total_skills = len(required_skills)

    matched_skills = len(skills_you_have)

    if total_skills > 0:
        match_percentage = (
            matched_skills / total_skills
        ) * 100

    else:
        match_percentage = 0


    # =====================================================
    # CAREER ANALYSIS
    # =====================================================

    st.header("🎯 Career Analysis")

    st.write(
        f"**Target Role:** {career_role}"
    )

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "Skills Matched",
            f"{matched_skills}/{total_skills}"
        )

    with metric2:
        st.metric(
            "Skills to Develop",
            len(skills_missing)
        )

    with metric3:
        st.metric(
            "Skill Match",
            f"{match_percentage:.0f}%"
        )

    st.write("### 📊 Skill Match Progress")

    st.progress(
        match_percentage / 100
    )

    st.write(
        f"You currently match "
        f"**{match_percentage:.0f}%** "
        f"of the skills listed for this career role."
    )

    st.divider()


    # =====================================================
    # WHAT-IF CAREER READINESS SIMULATOR
    # =====================================================

    st.header("🔮 What-If Career Readiness Simulator")

    st.write(
        "Explore how learning a missing skill could change "
        "your skill-match score for this career."
    )

    from backend.simulator.readiness_simulator import (
        simulate_learning_skill,
    )

    if skills_missing and required_skills:

        selected_skill = st.selectbox(
            "Which skill would you like to learn?",
            skills_missing,
            key="what_if_skill",
        )

        if st.button(
            "🚀 Simulate Learning This Skill",
            key="run_what_if_simulation",
            use_container_width=True,
        ):
            try:
                what_if_result = simulate_learning_skill(
                    required_skills=required_skills,
                    known_skills=skills_you_have,
                    skill_to_learn=selected_skill,
                )

                st.session_state["what_if_result"] = (
                    what_if_result
                )

            except (ValueError, TypeError) as error:
                st.session_state.pop(
                    "what_if_result",
                    None
                )

                st.error(
                    f"Unable to run simulation: {error}"
                )

        what_if_result = st.session_state.get(
            "what_if_result"
        )

        if what_if_result:

            st.subheader(
                "📊 Projected Career Readiness"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Current Score",
                f"{what_if_result['current_score']:.1f}%",
            )

            col2.metric(
                "Projected Score",
                f"{what_if_result['projected_score']:.1f}%",
                delta=f"+{what_if_result['improvement']:.1f}%",
            )

            col3.metric(
                "Skill Selected",
                what_if_result["skill_to_learn"],
            )

            st.progress(
                min(
                    max(
                        what_if_result["projected_score"] / 100,
                        0.0
                    ),
                    1.0,
                )
            )

            st.info(
                "This projection assumes you learn the selected skill. "
                "It estimates skill coverage; it does not measure "
                "actual proficiency or guarantee employability."
            )

    else:
        st.info(
            "The simulator requires a target role with required skills "
            "and at least one missing skill."
        )

    st.divider()


    # =====================================================
    # SKILL GAP
    # =====================================================

    st.header("🧠 Skill Gap Analysis")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("✅ Skills You Have")

        if skills_you_have:
            for skill in skills_you_have:
                st.success(
                    f"✓ {skill}"
                )

        else:
            st.info(
                "No matching skills detected."
            )

    with col2:

        st.subheader("⚠️ Skills to Develop")

        if skills_missing:
            for skill in skills_missing:
                st.warning(
                    f"• {skill}"
                )

        else:
            st.success(
                "No skill gaps detected!"
            )


    # -----------------------------------------------------
    # SEMANTICALLY RELATED SKILLS
    # -----------------------------------------------------

    st.subheader(
        "🔗 Semantically Related Skills"
    )

    if skills_semantically_related:

        st.write(
            "The AI identified skills in your resume "
            "that are semantically related to required skills."
        )

        for item in skills_semantically_related:

            st.info(
                f"≈ {item['related_skill']} "
                f"→ {item['required_skill']} "
                f"(Similarity: {item['similarity']:.3f})"
            )

    else:

        st.info(
            "No strong semantic relationships detected."
        )

    st.divider()


    # =====================================================
    # PRIORITY SKILLS
    # =====================================================

    st.header("🔥 Priority Skills")

    if skills_missing:

        st.write(
            "These skills are currently missing "
            "from the detected resume skills."
        )

        priority_skills = skills_missing[:3]

        for index, skill in enumerate(
            priority_skills,
            start=1
        ):
            st.info(
                f"Priority {index}: **{skill}**"
            )

    else:
        st.success(
            "🎉 No immediate skill gaps detected."
        )

    st.divider()


    # =====================================================
    # MINIMUM SKILL PATH
    # =====================================================

    st.header("🗺️ Your Minimum Skill Path")

    if minimum_skill_path:

        st.write(
            "Based on your current skills and the "
            "requirements of your target role, this "
            "is the suggested learning sequence."
        )

        for index, skill in enumerate(
            minimum_skill_path,
            start=1
        ):
            st.markdown(
                f"""
                <div class="roadmap-step">
                    <b>Step {index}</b>
                    → {skill}
                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.success(
            "🎉 No additional skills are currently required."
        )

    st.divider()


    # =====================================================
    # SKILL EVIDENCE
    # =====================================================

    st.header("🔬 Skill Evidence")

    st.write(
        "The system checks whether each detected skill "
        "has supporting evidence in the resume."
    )

    if skill_evidence:

        for skill, evidence_data in skill_evidence.items():

            if evidence_data["demonstrated"]:

                st.success(
                    f"✅ {skill} — Demonstrated"
                )

                with st.expander(
                    f"View evidence for {skill}"
                ):

                    evidence_list = evidence_data.get(
                        "evidence",
                        []
                    )

                    for evidence in evidence_list:
                        st.write(
                            f"• {evidence}"
                        )

            else:
                st.warning(
                    f"⚠️ {skill} — "
                    f"Claimed but not demonstrated"
                )

    else:
        st.info(
            "No skill evidence available."
        )

    st.divider()


    # =====================================================
    # SKILL DEPENDENCY GRAPH
    # =====================================================

    st.header("🕸️ Skill Dependency Graph")

    st.write(
        "This graph shows how the skills required for "
        "your target career are connected through "
        "prerequisites."
    )

    try:

        graph_response = requests.get(
            f"{BACKEND_URL}/skill-graph/{career_role}"
        )

        if graph_response.status_code == 200:

            graph_result = graph_response.json()

            graph_data = graph_result["graph"]

            nodes = graph_data["nodes"]

            edges = graph_data["edges"]

            if nodes:

                graph = nx.DiGraph()

                graph.add_nodes_from(nodes)

                for edge in edges:
                    graph.add_edge(
                        edge["source"],
                        edge["target"]
                    )

                positions = nx.spring_layout(
                    graph,
                    seed=42
                )

                edge_x = []
                edge_y = []

                for source, target in graph.edges():

                    x0, y0 = positions[source]

                    x1, y1 = positions[target]

                    edge_x.extend(
                        [x0, x1, None]
                    )

                    edge_y.extend(
                        [y0, y1, None]
                    )

                edge_trace = go.Scatter(
                    x=edge_x,
                    y=edge_y,
                    mode="lines",
                    hoverinfo="none"
                )

                node_x = []
                node_y = []
                node_text = []

                for node in graph.nodes():

                    x, y = positions[node]

                    node_x.append(x)

                    node_y.append(y)

                    node_text.append(node)

                node_trace = go.Scatter(
                    x=node_x,
                    y=node_y,
                    mode="markers+text",
                    text=node_text,
                    textposition="top center",
                    hoverinfo="text",
                    marker={
                        "size": 25
                    }
                )

                figure = go.Figure(
                    data=[
                        edge_trace,
                        node_trace
                    ]
                )

                figure.update_layout(
                    title="Career Skill Dependency Graph",
                    showlegend=False,
                    hovermode="closest",
                    margin=dict(
                        l=20,
                        r=20,
                        t=50,
                        b=20
                    ),
                    xaxis=dict(
                        showgrid=False,
                        zeroline=False,
                        showticklabels=False
                    ),
                    yaxis=dict(
                        showgrid=False,
                        zeroline=False,
                        showticklabels=False
                    )
                )

                st.plotly_chart(
                    figure,
                    use_container_width=True
                )

            else:
                st.info(
                    "No dependency graph is available."
                )

        else:
            st.warning(
                "Unable to load the skill dependency graph."
            )

    except requests.exceptions.ConnectionError:

        st.warning(
            "The dependency graph could not connect "
            "to the backend."
        )

    except Exception as e:

        st.warning(
            f"Unable to display dependency graph: {e}"
        )

    st.divider()


    # =====================================================
    # ADAPTIVE SKILL ASSESSMENT
    # =====================================================

    st.header("🧪 Adaptive Skill Assessment")

    st.write(
        "Test your knowledge of a skill detected as "
        "missing or needing development."
    )


    # -----------------------------------------------------
    # FIND AVAILABLE ASSESSMENTS
    # -----------------------------------------------------

    assessment_options = []

    for skill in skills_missing:

        try:

            check_response = requests.get(
                f"{BACKEND_URL}/assessment/{skill}"
            )

            if check_response.status_code == 200:

                check_data = check_response.json()

                if check_data.get("questions"):
                    assessment_options.append(skill)

        except Exception:
            pass


    # -----------------------------------------------------
    # ALSO CHECK STUDENT SKILLS
    # -----------------------------------------------------

    for skill in student_skills:

        if skill not in assessment_options:

            try:

                check_response = requests.get(
                    f"{BACKEND_URL}/assessment/{skill}"
                )

                if check_response.status_code == 200:

                    check_data = check_response.json()

                    if check_data.get("questions"):
                        assessment_options.append(skill)

            except Exception:
                pass


    # -----------------------------------------------------
    # SELECT SKILL
    # -----------------------------------------------------

    if assessment_options:

        selected_skill = st.selectbox(
            "🎯 Select a skill to assess",
            assessment_options
        )

        if st.button(
            "📝 Start Assessment",
            use_container_width=True
        ):

            try:

                assessment_response = requests.get(
                    f"{BACKEND_URL}/assessment/"
                    f"{selected_skill}"
                )

                if assessment_response.status_code == 200:

                    assessment_data = (
                        assessment_response.json()
                    )

                    questions = assessment_data.get(
                        "questions",
                        []
                    )

                    if questions:

                        st.session_state.assessment_skill = (
                            selected_skill
                        )

                        st.session_state.assessment_questions = (
                            questions
                        )

                        st.session_state.assessment_result = None

                        st.rerun()

                    else:
                        st.warning(
                            "No assessment is available "
                            "for this skill yet."
                        )

                else:
                    st.error(
                        "Unable to load the assessment."
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "❌ Cannot connect to the backend."
                )

            except Exception as e:

                st.error(
                    f"❌ Error loading assessment: {e}"
                )

    else:
        st.info(
            "No assessment is currently available "
            "for the detected skills."
        )


    # =====================================================
    # ACTIVE ASSESSMENT
    # =====================================================

    if st.session_state.assessment_questions:

        assessment_skill = (
            st.session_state.assessment_skill
        )

        questions = (
            st.session_state.assessment_questions
        )

        st.divider()

        st.subheader(
            f"📝 {assessment_skill} Assessment"
        )

        st.write(
            f"Answer all {len(questions)} questions."
        )

        user_answers = []

        for index, question in enumerate(questions):

            st.markdown(
                f"### Question {index + 1}"
            )

            st.write(
                question["question"]
            )

            selected_answer = st.radio(
                "Select your answer:",
                question["options"],
                index=None,
                key=(
                    f"{assessment_skill}_"
                    f"question_{index}"
                )
            )

            user_answers.append(
                selected_answer
            )

        # -------------------------------------------------
        # SUBMIT ASSESSMENT
        # -------------------------------------------------

        if st.button(
            "✅ Submit Assessment",
            use_container_width=True
        ):

            try:

                student_id = (
                    st.session_state.student_id
                )

                if student_id is None:

                    st.error(
                        "❌ Student profile not found. "
                        "Please analyze your resume again."
                    )

                else:

                    submit_response = requests.post(
                        f"{BACKEND_URL}/assessment/"
                        f"{assessment_skill}/submit",
                        params={
                            "student_id": student_id
                        },
                        json=user_answers
                    )

                    if submit_response.status_code == 200:

                        assessment_result = (
                            submit_response.json()
                        )

                        st.session_state.assessment_result = (
                            assessment_result
                        )

                        st.rerun()

                    else:

                        st.error(
                            "❌ Unable to submit assessment."
                        )

                        st.code(
                            submit_response.text
                        )

            except requests.exceptions.ConnectionError:

                st.error(
                    "❌ Cannot connect to the backend."
                )

            except Exception as e:

                st.error(
                    f"❌ Error submitting assessment: {e}"
                )


    # =====================================================
    # ASSESSMENT RESULT
    # =====================================================

    if st.session_state.assessment_result:

        assessment_result = (
            st.session_state.assessment_result
        )

        st.divider()

        st.subheader(
            "📊 Assessment Result"
        )

        result_col1, result_col2, result_col3 = (
            st.columns(3)
        )

        with result_col1:

            st.metric(
                "Score",
                f"{assessment_result['score']:.0f}%"
            )

        with result_col2:

            st.metric(
                "Correct Answers",
                f"{assessment_result['correct_answers']}/"
                f"{assessment_result['total_questions']}"
            )

        with result_col3:

            st.metric(
                "Proficiency",
                assessment_result["level"]
            )

        level = assessment_result["level"]

        if level == "Advanced":

            st.success(
                "🏆 Excellent! You demonstrated "
                "strong knowledge of this skill."
            )

        elif level == "Intermediate":

            st.info(
                "👍 Good progress! You have a "
                "reasonable understanding of this skill."
            )

        elif level == "Beginner":

            st.warning(
                "📚 You have some understanding, "
                "but more practice is recommended."
            )

        else:

            st.error(
                "📖 This skill needs more preparation. "
                "Consider learning the fundamentals first."
            )


    st.divider()


    # =====================================================
    # ALL DETECTED RESUME SKILLS
    # =====================================================

    st.header("🔎 All Detected Resume Skills")

    if student_skills:

        with st.expander(
            "View all detected skills"
        ):

            for skill in student_skills:
                st.write(
                    f"• {skill}"
                )

    else:
        st.info(
            "No skills were detected."
        )


    # =====================================================
    # REQUIRED SKILLS
    # =====================================================

    with st.expander(
        "📋 View All Skills Required for This Role"
    ):

        for skill in required_skills:

            if skill in skills_you_have:
                st.write(
                    f"✅ {skill}"
                )

            else:
                st.write(
                    f"⚠️ {skill}"
                )

    # =====================================================
    # MEMBER 3 - PERSONALIZED LEARNING & ASSESSMENT ASSISTANT
    # =====================================================

    st.header("🎓 Personalized Learning & Assessment Assistant")
    st.caption("Turn your skill gaps into a weekly plan, practice resources, quizzes and interview preparation.")

    # -------------------- MODULE 1: ROADMAP --------------------
    st.subheader("🗺️ 1. Personalized Learning Roadmap")
    roadmap_duration = st.selectbox(
        "Choose your learning duration",
        [2, 4, 6, 8],
        index=1,
        format_func=lambda value: f"{value} weeks",
        key="member3_roadmap_duration",
    )
    if st.button("✨ Generate My Learning Roadmap", key="member3_generate_roadmap", use_container_width=True):
        with st.spinner("Building your roadmap from your skill gaps..."):
            try:
                roadmap_response = requests.post(
                    f"{BACKEND_URL}/learning-assistant/roadmap",
                    json={
                        "student_id": st.session_state.student_id,
                        "career_role": career_role,
                        "missing_skills": skills_missing,
                        "known_skills": student_skills,
                        "learning_path": minimum_skill_path,
                        "duration_weeks": roadmap_duration,
                    },
                    timeout=90,
                )
                if roadmap_response.ok:
                    st.session_state.member3_roadmap = roadmap_response.json()
                    st.success("Your personalized roadmap is ready.")
                else:
                    st.error(f"Roadmap generation failed: {roadmap_response.text}")
            except requests.RequestException as error:
                st.error(f"Could not connect to the learning assistant: {error}")

    roadmap_result = st.session_state.get("member3_roadmap")
    if roadmap_result:
        if roadmap_result.get("weeks"):
            st.caption(f"Generation method: {roadmap_result.get('generation_method', 'AI')}")
            for week in roadmap_result["weeks"]:
                with st.expander(f"Week {week['week']}: {week['title']}", expanded=True):
                    if week.get("skills"):
                        st.write("**Skills:** " + ", ".join(week["skills"]))
                    st.write("**Topics to learn**")
                    for topic in week.get("topics", []):
                        st.write(f"• {topic}")
                    st.write("**Learning objectives**")
                    for objective in week.get("objectives", []):
                        st.write(f"• {objective}")
                    st.write("**Tasks**")
                    for task_index, task in enumerate(week.get("tasks", [])):
                        st.checkbox(task, key=f"member3_task_{week['week']}_{task_index}")
                    st.info(f"Deliverable: {week.get('deliverable', 'Complete the weekly tasks.')}")
            if st.button("Save Completed Roadmap Tasks", key="member3_save_topics", use_container_width=True):
                topic_payload = []
                for week in roadmap_result["weeks"]:
                    skill_name = ", ".join(week.get("skills", [])) or None
                    for task_index, task in enumerate(week.get("tasks", [])):
                        topic_payload.append({
                            "skill": skill_name,
                            "topic": task,
                            "completed": bool(st.session_state.get(f"member3_task_{week['week']}_{task_index}", False)),
                        })
                try:
                    saved = requests.put(
                        f"{BACKEND_URL}/learning-assistant/progress/{st.session_state.student_id}/topics",
                        json={"topics": topic_payload}, timeout=30,
                    )
                    if saved.ok:
                        st.success(f"Saved {saved.json().get('completed_topics', 0)} completed roadmap tasks.")
                    else:
                        st.error(saved.text)
                except requests.RequestException as error:
                    st.error(f"Could not save roadmap progress: {error}")
        else:
            st.info(roadmap_result.get("message", "No roadmap tasks are required."))

    st.divider()

    # -------------------- MODULE 2: RESOURCES --------------------
    st.subheader("📚 2. Learning Resource Recommendations")
    resource_skills = skills_missing or required_skills
    if st.button("Find Learning Resources", key="member3_resources_button", use_container_width=True):
        try:
            resource_response = requests.post(
                f"{BACKEND_URL}/learning-assistant/resources",
                json={"skills": resource_skills},
                timeout=30,
            )
            if resource_response.ok:
                st.session_state.member3_resources = resource_response.json().get("recommendations", [])
            else:
                st.error(resource_response.text)
        except requests.RequestException as error:
            st.error(f"Unable to load resources: {error}")

    for item in st.session_state.get("member3_resources", []):
        with st.expander(f"Resources for {item['skill']}"):
            for resource in item.get("resources", []):
                st.markdown(f"**{resource['title']}** — {resource['provider']} ({resource['type']})  \n[Open resource]({resource['url']})")

    st.divider()

    # -------------------- MODULES 3 & 4: QUIZ + FEEDBACK --------------------
    st.subheader("🧪 3–4. AI Skill Quiz, Evaluation & Feedback")
    quiz_skills = list(dict.fromkeys((skills_missing or []) + student_skills))
    if quiz_skills:
        quiz_skill = st.selectbox("Choose a skill to practise", quiz_skills, key="member3_quiz_skill")
        if st.button("Generate Skill Quiz", key="member3_create_quiz", use_container_width=True):
            try:
                quiz_response = requests.post(
                    f"{BACKEND_URL}/learning-assistant/quiz",
                    json={"student_id": st.session_state.student_id, "skill": quiz_skill, "count": 5},
                    timeout=90,
                )
                if quiz_response.ok:
                    st.session_state.member3_active_quiz = quiz_response.json()
                    st.session_state.member3_quiz_result = None
                    st.success("Quiz generated. Answer all questions below.")
                else:
                    st.error(f"Quiz generation failed: {quiz_response.text}")
            except requests.RequestException as error:
                st.error(f"Unable to generate quiz: {error}")

        active_quiz = st.session_state.get("member3_active_quiz")
        if active_quiz and active_quiz.get("skill") == quiz_skill and not st.session_state.get("member3_quiz_result"):
            st.caption(f"Quiz ID: {active_quiz['quiz_id']} · {active_quiz.get('generation_method', 'AI')} generated")
            quiz_answers = []
            for index, question in enumerate(active_quiz["questions"]):
                st.markdown(f"**Q{index + 1}. {question['question']}**")
                answer = st.radio("Select one answer", question["options"], index=None,
                                  key=f"member3_quiz_{active_quiz['quiz_id']}_{index}", label_visibility="collapsed")
                quiz_answers.append(answer)
            if st.button("Submit Quiz & Get Feedback", key=f"member3_submit_{active_quiz['quiz_id']}", use_container_width=True):
                if any(answer is None for answer in quiz_answers):
                    st.warning("Please answer every question before submitting.")
                else:
                    try:
                        evaluation = requests.post(
                            f"{BACKEND_URL}/learning-assistant/quiz/{active_quiz['quiz_id']}/submit",
                            json={"answers": quiz_answers},
                            timeout=30,
                        )
                        if evaluation.ok:
                            st.session_state.member3_quiz_result = evaluation.json()
                            st.rerun()
                        else:
                            st.error(evaluation.text)
                    except requests.RequestException as error:
                        st.error(f"Unable to submit quiz: {error}")

        quiz_result = st.session_state.get("member3_quiz_result")
        if quiz_result and quiz_result.get("skill") == quiz_skill:
            st.metric("Quiz score", f"{quiz_result['score']:.0f}%", f"{quiz_result['level']}")
            st.write(f"**Correct answers:** {quiz_result['correct_answers']} / {quiz_result['total_questions']}")
            for item in quiz_result.get("feedback", []):
                if item["is_correct"]:
                    st.success(f"Q{item['question_number']}: Correct — {item['explanation']}")
                else:
                    st.error(f"Q{item['question_number']}: Correct answer: {item['correct_answer']}. {item['explanation']}")
            if st.button("Try another quiz", key="member3_new_quiz"):
                st.session_state.member3_active_quiz = None
                st.session_state.member3_quiz_result = None
                st.rerun()
    else:
        st.info("No skills are available for quiz practice yet.")

    st.divider()

    # -------------------- MODULE 5: INTERVIEW PRACTICE --------------------
    st.subheader("🎤 5. Technical Interview Preparation")
    if st.button("Generate Role-Specific Interview Questions", key="member3_interview", use_container_width=True):
        try:
            interview_response = requests.post(
                f"{BACKEND_URL}/learning-assistant/interview",
                json={"career_role": career_role, "skills": skills_missing or required_skills, "count": 8},
                timeout=90,
            )
            if interview_response.ok:
                st.session_state.member3_interview_questions = interview_response.json().get("questions", [])
            else:
                st.error(interview_response.text)
        except requests.RequestException as error:
            st.error(f"Unable to generate interview questions: {error}")

    for index, item in enumerate(st.session_state.get("member3_interview_questions", []), 1):
        with st.expander(f"Question {index} · {item.get('difficulty', 'Practice')} · {item.get('skill', 'General')}"):
            st.write(item["question"])
            if item.get("what_to_cover"):
                st.write("**Points to include in your answer:**")
                for point in item["what_to_cover"]:
                    st.write(f"• {point}")
            st.text_area("Draft your answer", key=f"member3_interview_answer_{index}", height=100)

    st.divider()

    # -------------------- MODULE 6: PROGRESS TRACKING --------------------
    st.subheader("📈 6. Learning Progress Dashboard")
    if st.button("Refresh My Learning Progress", key="member3_progress", use_container_width=True):
        try:
            progress_response = requests.get(
                f"{BACKEND_URL}/learning-assistant/progress/{st.session_state.student_id}",
                timeout=30,
            )
            if progress_response.ok:
                st.session_state.member3_progress_data = progress_response.json()
            else:
                st.error(progress_response.text)
        except requests.RequestException as error:
            st.error(f"Unable to load progress: {error}")

    progress_data = st.session_state.get("member3_progress_data")
    if progress_data:
        pcol1, pcol2, pcol3, pcol4 = st.columns(4)
        pcol1.metric("Skills tracked", progress_data.get("skills_tracked", 0))
        pcol2.metric("Completed skills", progress_data.get("completed_skills", 0))
        pcol3.metric("Average quiz score", f"{progress_data.get('average_assessment_score', 0):.1f}%")
        pcol4.metric("Completed roadmap tasks", f"{progress_data.get('completed_topics', 0)}/{progress_data.get('total_topics', 0)}")
        st.caption(f"Assessment attempts: {progress_data.get('assessment_attempts', 0)}")
        for record in progress_data.get("progress", []):
            st.write(f"**{record['skill']}** — {record['status']}")
            st.progress(max(0.0, min(1.0, float(record.get("progress_percentage", 0)) / 100)))
        if progress_data.get("assessment_history"):
            with st.expander("View assessment history"):
                for attempt in progress_data["assessment_history"]:
                    st.write(f"{attempt['skill']}: {attempt['score']:.0f}% ({attempt['level']})")
