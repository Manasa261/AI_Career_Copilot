"""Mock interview: type answers and get a similarity score."""
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils import progress


def score_answer(answer, sample):
    try:
        m = TfidfVectorizer(stop_words="english").fit_transform([answer, sample])
    except ValueError:  # no meaningful words to compare
        return 0
    return round(float(cosine_similarity(m[0], m[1])[0][0]) * 100)


def restart(key):
    st.session_state.pop(key, None)
    for name in list(st.session_state):
        if name.startswith(f"{key}_"):
            del st.session_state[name]


def render(role, questions):
    key = f"mock_{role}"
    scores = st.session_state.setdefault(key, [])
    number = st.session_state.get(f"{key}_n", 0)

    if number >= len(questions):
        st.success("Interview completed!")
        st.metric("Average Score", f"{sum(scores) / len(scores):.0f}%")
        weak = [q["question"] for q, s in zip(questions, scores) if s < 40]
        if weak:
            st.markdown("**Practice these again:**")
            for question in weak:
                st.write("•", question)
        st.button("Start Again", on_click=restart, args=(key,))
        return

    item = questions[number]
    st.progress(number / len(questions),
                text=f"Question {number + 1} of {len(questions)}")
    st.markdown(f"### {item['question']}")

    submitted = len(scores) > number
    answer = st.text_area("Your answer", key=f"{key}_a{number}",
                          disabled=submitted)

    if not submitted:
        if st.button("Submit Answer", type="primary"):
            if answer.strip():
                scores.append(score_answer(answer, item["answer"]))
                st.rerun()
            st.warning("Type your answer first.")
    else:
        st.metric("Similarity Score", f"{scores[number]}%")
        st.info(f"Sample answer: {item['answer']}")
        if st.button("Next", type="primary"):
            st.session_state[f"{key}_n"] = number + 1
            if number + 1 == len(questions):
                progress.record("Mock Interview", sum(scores) / len(scores))
            st.rerun()