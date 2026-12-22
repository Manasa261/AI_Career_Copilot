"""Timed aptitude and coding quiz."""
import time

import streamlit as st

LIMIT = 300  # seconds

# (question, options, correct answer)
QUIZZES = {
    "Aptitude": [
        ("What is 15% of 200?", ["15", "30", "35", "45"], "30"),
        ("A train runs at 60 km/h. How far does it go in 45 minutes?",
         ["40 km", "45 km", "50 km", "60 km"], "45 km"),
        ("Next number: 2, 6, 12, 20, 30, ?", ["36", "40", "42", "44"], "42"),
        ("A does a job in 10 days, B in 15 days. Together they take:",
         ["5 days", "6 days", "8 days", "12 days"], "6 days"),
        ("Average of 10, 20, 30 and 40 is:", ["20", "25", "30", "35"], "25"),
        ("Bought for 400, sold for 500. Profit percentage is:",
         ["20%", "25%", "30%", "100%"], "25%"),
        ("Simple interest on 1000 at 10% a year for 2 years:",
         ["100", "200", "210", "300"], "200"),
        ("40 is split in the ratio 3:5. The smaller part is:",
         ["12", "15", "24", "25"], "15"),
    ],
    "Coding": [
        ("What is len([1, 2, 3] * 2) in Python?", ["3", "5", "6", "Error"], "6"),
        ("What type is the result of 5 / 2 in Python 3?",
         ["int", "float", "str", "bool"], "float"),
        ("Which SQL clause filters rows before grouping?",
         ["ORDER BY", "WHERE", "HAVING", "SELECT"], "WHERE"),
        ("Time complexity of binary search:",
         ["O(1)", "O(n)", "O(log n)", "O(n log n)"], "O(log n)"),
        ("Which data structure is Last In, First Out?",
         ["Queue", "Stack", "Tree", "Graph"], "Stack"),
        ('What does "abc"[::-1] return?', ["abc", "cba", "c", "Error"], "cba"),
        ("Which keyword defines a function in Python?",
         ["func", "def", "function", "lambda only"], "def"),
        ("Which Git command saves staged changes locally?",
         ["git push", "git commit", "git add", "git pull"], "git commit"),
    ],
}


def _finish():
    quiz = st.session_state.quiz
    quiz["answers"] = [st.session_state.get(f"q_{quiz['id']}_{i}")
                       for i in range(len(QUIZZES[quiz["topic"]]))]


def _reset():
    del st.session_state.quiz


@st.fragment(run_every=1)
def _timer():
    quiz = st.session_state.get("quiz")
    if not quiz or "answers" in quiz:
        return
    left = int(quiz["end"] - time.time())
    if left <= 0:
        st.rerun()
    st.metric("Time Left", f"{left // 60}:{left % 60:02d}")


def render():
    quiz = st.session_state.get("quiz")

    if not quiz:
        topic = st.radio("Choose a quiz", list(QUIZZES), horizontal=True)
        st.write("8 questions, 5 minutes.")
        if st.button("Start Quiz", type="primary"):
            now = time.time()
            st.session_state.quiz = {"topic": topic, "id": int(now), "end": now + LIMIT}
            st.rerun()
        return

    questions = QUIZZES[quiz["topic"]]
    if "answers" not in quiz and time.time() >= quiz["end"]:
        _finish()

    if "answers" in quiz:
        score = sum(a == q[2] for a, q in zip(quiz["answers"], questions))
        st.metric("Your Score", f"{score} / {len(questions)}")
        for answer, (question, _, correct) in zip(quiz["answers"], questions):
            box = st.success if answer == correct else st.error
            box(f"{question}\n\nYour answer: {answer or 'Not answered'} | "
                f"Correct: {correct}")
        st.button("Try Again", on_click=_reset)
        return

    _timer()
    for i, (question, options, _) in enumerate(questions):
        st.radio(f"{i + 1}. {question}", options, index=None,
                 key=f"q_{quiz['id']}_{i}")
    st.button("Submit Quiz", type="primary", on_click=_finish)