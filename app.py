from html import escape

import streamlit as st

from utils import auth, account_page, job_match, mock_interview, progress, roadmap, quiz, tracker
from utils.resume_analyzer import extract_resume_text, identify_skills
from utils.job_recommender import recommend_jobs
from utils.skill_gap import analyze_skill_gap
from utils.interview_prep import get_interview_questions

st.set_page_config(page_title="AI Career Copilot", page_icon="🚀",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""<style>
.stApp {background:#F4F7FC; color:#172554;}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {background:#14213D;}
[data-testid="stSidebar"] * {color:#E8EEFC;}
[data-testid="stSidebar"] .stButton button {background:#315BC4; border:1px solid #5278D1;}
.stButton button {border-radius:9px; font-weight:650; min-height:42px;}
.main-title {color:#172554; font-size:32px; font-weight:800;}
.subtitle {color:#64748B; font-size:15px; margin-bottom:20px;}
.hero {background:linear-gradient(120deg,#142B59,#315BC4); padding:40px; border-radius:20px; margin-bottom:25px; color:white;}
.hero h1 {color:white; font-size:34px; font-weight:800;}
.hero p {color:#E1EAFE; line-height:1.7;}
.card {background:white; color:#172554; padding:22px; border-radius:15px; border:1px solid #E4EAF4; min-height:130px; margin-bottom:15px;}
.card h3 {color:#23458F; font-size:19px;}
.card p, .card small {color:#64748B;}
.card b {display:block; color:#254AA5; font-size:28px;}
.profile {background:linear-gradient(135deg,#243B60,#315BC4); border-radius:14px; padding:18px; margin-bottom:12px; overflow-wrap:anywhere;}
div[data-testid="stMetric"] {background:white; border:1px solid #E4EAF4; border-radius:12px; padding:16px;}
.footer {text-align:center; color:#94A3B8; font-size:12px; padding:25px 0;}
[data-testid="stSidebar"] div[role="radiogroup"] {gap:6px;}
[data-testid="stSidebar"] div[role="radiogroup"] label {width:100%; padding:9px 10px; border-radius:9px;}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {background:#1F3158;}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {background:#315BC4; font-weight:700;}
</style>""", unsafe_allow_html=True)

defaults = {
    "candidate_skills": [], "resume_text": "", "logged_in": False,
    "show_account": False, "last_gap": None,
    "profile": {"name": "", "email": "", "education": "", "target_role": "Data Analyst"},
}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

ROLES = ["Python Developer", "Data Analyst", "AI Engineer",
         "Machine Learning Engineer", "Web Developer"]


def page_header(title, description):
    st.markdown(f'<div class="main-title">{title}</div>'
                f'<div class="subtitle">{description}</div>', unsafe_allow_html=True)


def close_account():
    st.session_state.show_account = False


def open_account():
    st.session_state.show_account = True


with st.sidebar:
    st.markdown("# 🚀 Career Copilot")
    st.caption("Your personal career workspace")
    st.divider()
    navigation = {"Dashboard": "Dashboard",
                  "Resume Analyzer": "Resume Analyzer",
                  "Job Recommendations": "Job Recommendations",
                  "Skill Gap Analysis": "Skill Gap Analysis",
                  "Interview Preparation": "Interview Preparation",
                  "Aptitude & Coding Quiz": "Quiz",
                  "Application Tracker": "Tracker"}
    selected = st.radio("Navigation", list(navigation), key="main_navigation",
                        on_change=close_account, label_visibility="collapsed")
    st.divider()
    logged_in = st.session_state.logged_in
    profile = st.session_state.profile
    name = escape(profile["name"]) if logged_in else "Guest User"
    detail = escape(profile["email"]) if logged_in else "Not signed in"
    st.markdown(f'<div class="profile">👤<br><b>{name}</b><br><small>{detail}</small></div>',
                unsafe_allow_html=True)
    st.button("✏️ View / Edit Profile" if logged_in else "🔐 Sign In / Create Account",
              on_click=open_account, use_container_width=True)

page = "My Account" if st.session_state.show_account else navigation[selected]
skills = st.session_state.candidate_skills

if page == "Dashboard":
    st.html(f"""<div class="hero"><h1>Welcome to AI Career Copilot 👋</h1>
    <p>Hello {name if logged_in else "there"}! Analyze your resume, discover job roles,
    find skill gaps and prepare for interviews, all in one place.</p></div>""")

    status = "Analyzed" if st.session_state.resume_text else "Pending"
    for col, (label, number) in zip(st.columns(3), [
            ("Career tools", "07"), ("Identified skills", len(skills)),
            ("Resume status", status)]):
        col.html(f'<div class="card"><small>{label}</small><b>{number}</b></div>')

    progress.render()

    st.markdown("### Explore Your Career Tools")
    modules = [
        ("📄 Resume Analyzer", "Upload your resume and identify your technical skills."),
        ("💼 Job Recommendations", "Explore career opportunities that match your skills."),
        ("🎯 Skill Gap Analysis", "See what to learn for your target role."),
        ("🎤 Interview Preparation", "Practice technical interview questions."),
    ]
    cols = st.columns(2)
    for i, (title, text) in enumerate(modules):
        cols[i % 2].html(f'<div class="card"><h3>{title}</h3><p>{text}</p></div>')

    if st.session_state.resume_text:
        st.success("Your resume has been analyzed!")
        st.write(", ".join(skills))
    else:
        st.info("Start with Resume Analyzer and upload your PDF resume.")

elif page == "Resume Analyzer":
    page_header("📄 Resume Analyzer", "Analyze your resume and discover your technical skills.")
    with st.container(border=True):
        uploaded_file = st.file_uploader("Choose your resume PDF", type=["pdf"])
        if st.button("Analyze Resume", type="primary"):
            if uploaded_file is None:
                st.warning("Please upload your PDF resume.")
            else:
                try:
                    text = extract_resume_text(uploaded_file)
                    if not text.strip():
                        st.warning("No readable text found in this PDF.")
                    else:
                        skills = identify_skills(text)
                        st.session_state.resume_text = text
                        st.session_state.candidate_skills = skills
                        st.session_state.last_gap = None
                        if st.session_state.logged_in:
                            auth.save_resume(st.session_state.profile["email"], skills, text)
                        st.success("Resume analyzed successfully!")
                except Exception as error:
                    st.error(f"Resume analysis failed: {error}")

    if st.session_state.resume_text:
        st.metric("Skills Identified", len(skills))
        for skill in skills:
            st.success(skill)
        if not skills:
            st.info("No matching skills identified.")
    else:
        st.info("Upload your PDF resume to begin.")

    job_match.render()

elif page == "Job Recommendations":
    page_header("💼 Job Recommendations", "Discover opportunities based on your skills.")
    if not skills:
        st.warning("Please analyze your resume first.")
    else:
        st.write("**Your skills:**", ", ".join(skills))
        for job in recommend_jobs(skills):
            with st.container(border=True):
                if not isinstance(job, dict):
                    st.markdown(f"### 💼 {job}")
                    continue
                st.markdown(f"### 💼 {job.get('job', job.get('role', 'Recommended Role'))}")
                match = job.get("match", 0)
                st.progress(max(0, min(100, int(match))), text=f"{match}% Skill Match")
                left, right = st.columns(2)
                left.markdown("**Matched Skills**")
                for skill in job.get("matched_skills", []):
                    left.write(f"✓ {skill}")
                right.markdown("**Skills to Learn**")
                for skill in job.get("missing_skills", []):
                    right.write(f"• {skill}")

elif page == "Skill Gap Analysis":
    page_header("🎯 Skill Gap Analysis", "Discover the skills you need for your target role.")
    if not skills:
        st.warning("Please analyze your resume first.")
    else:
        target = st.selectbox("Select Your Target Job Role", ROLES)
        if st.button("Analyze Skill Gap", type="primary"):
            st.session_state.last_gap = analyze_skill_gap(skills, target)
        result = st.session_state.last_gap
        if result is not None:
            labels = [("Required Skills", "required_skills"),
                      ("Matched Skills", "matched_skills"),
                      ("Missing Skills", "missing_skills")]
            for col, (label, key) in zip(st.columns(3), labels):
                col.metric(label, len(result[key]))
            percent = result["match_percentage"]
            st.progress(max(0, min(100, int(percent))), text=f"{percent}% Match")
            left, right = st.columns(2)
            left.markdown("### ✓ Matched Skills")
            for skill in result["matched_skills"]:
                left.success(skill)
            right.markdown("### 📚 Skills to Learn")
            for skill in result["missing_skills"]:
                right.warning(skill)
            roadmap.render(result["missing_skills"])

elif page == "Interview Preparation":
    page_header("🎤 Interview Preparation", "Practice technical questions and build confidence.")
    role = st.selectbox("Select Job Role", ROLES)
    questions = get_interview_questions(role)
    if not questions:
        st.info("No questions available for this role.")
    else:
        practice, bank = st.tabs(["Mock Interview", "Question Bank"])
        with practice:
            mock_interview.render(role, questions)
        with bank:
            for i, item in enumerate(questions):
                with st.container(border=True):
                    st.markdown(f"### Question {i + 1}")
                    st.write(item["question"])
                    with st.expander("View Sample Answer"):
                        st.info(item["answer"])
                    st.checkbox("I have practiced this question",
                                key=f"practice_{role}_{i}")

    st.markdown("### 💡 Interview Preparation Tips")
    for tip in ["Understand concepts instead of memorizing answers.",
                "Practice speaking in clear English.",
                "Give practical examples wherever possible.",
                "Maintain professional communication.",
                "Learn the fundamentals of your selected job role."]:
        st.write("✓", tip)

elif page == "Quiz":
    page_header("📝 Aptitude & Coding Quiz", "Practice for campus placements.")
    quiz.render()

elif page == "Tracker":
    page_header("📌 Application Tracker", "Keep track of the jobs you apply to.")
    tracker.render()

elif page == "My Account":
    account_page.render(defaults, page_header, close_account)

st.markdown('<div class="footer"><hr>AI Career Copilot | Smart Career Development Platform</div>',
            unsafe_allow_html=True)