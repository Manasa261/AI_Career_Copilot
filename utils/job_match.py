"""Compare the resume with a pasted job description."""
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils import progress
from utils.resume_analyzer import identify_skills


def render():
    if not st.session_state.resume_text:
        return

    st.markdown("### Match With a Job Description")
    job = st.text_area("Paste the job description here", height=200)

    if st.button("Check Match") and job.strip():
        resume = st.session_state.resume_text
        matrix = TfidfVectorizer(stop_words="english").fit_transform([resume, job])
        similarity = cosine_similarity(matrix[0], matrix[1])[0][0]
        st.metric("Text Similarity", f"{similarity:.0%}")

        needed = identify_skills(job)
        have = identify_skills(resume)
        matched = [s for s in needed if s in have]
        missing = [s for s in needed if s not in have]

        if needed:
            percent = 100 * len(matched) / len(needed)
            progress.record("Job Match", percent)
            st.metric("Skill Match", f"{percent:.0f}%")
            st.write("**Matched:**", ", ".join(matched) or "None")
            st.write("**Missing:**", ", ".join(missing) or "None")
        else:
            st.info("No known skills found in this job description.")