"""Learning roadmap for missing skills."""
import sqlite3
from contextlib import closing

import streamlit as st

from utils import auth

# skill: (what to study, free resource, practice project)
GUIDE = {
    "python": ("Syntax, functions, lists, dictionaries, files",
               "https://docs.python.org/3/tutorial/", "Build an expense tracker"),
    "sql": ("SELECT, WHERE, JOIN, GROUP BY",
            "https://www.w3schools.com/sql/", "Design a student database"),
    "machine learning": ("Regression, classification, model evaluation",
                         "https://developers.google.com/machine-learning/crash-course",
                         "Predict house prices"),
    "pandas": ("DataFrames, cleaning, grouping",
               "https://pandas.pydata.org/docs/getting_started/", "Analyze sales data"),
    "numpy": ("Arrays, indexing, array maths",
              "https://numpy.org/learn/", "Analyze exam marks"),
    "scikit-learn": ("Train, test and evaluate models",
                     "https://scikit-learn.org/stable/getting_started.html",
                     "Build a spam classifier"),
    "git": ("Commit, branch, merge, push",
            "https://git-scm.com/doc", "Put this project on GitHub"),
    "javascript": ("Variables, functions, DOM, events",
                   "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
                   "Build a to-do list"),
}


def _query(sql, args):
    with closing(sqlite3.connect(auth.DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS done "
                    "(email TEXT, skill TEXT, UNIQUE(email, skill))")
        return con.execute(sql, args).fetchall()


def _toggle(email, skill, key):
    if st.session_state[key]:
        _query("INSERT OR IGNORE INTO done VALUES (?,?)", (email, skill))
    else:
        _query("DELETE FROM done WHERE email=? AND skill=?", (email, skill))


def render(missing):
    st.markdown("### 🗺️ Your Learning Roadmap")
    if not missing:
        st.success("No missing skills for this role.")
        return

    logged_in = st.session_state.logged_in
    email = st.session_state.profile["email"] if logged_in else ""
    if not logged_in:
        st.info("Sign in to save your completed skills.")
    saved = {row[0] for row in _query("SELECT skill FROM done WHERE email=?", (email,))}

    completed = 0
    for skill in missing:
        study, link, project = GUIDE.get(skill.lower(), (
            f"The basics of {skill}",
            "https://www.freecodecamp.org/",
            f"Make a small project that uses {skill}"))
        with st.expander(skill):
            st.write("**Study:**", study)
            st.write("**Practice project:**", project)
            st.link_button("Open free resource", link)
            key = f"done_{email}_{skill}"
            done = st.checkbox("Completed", value=skill in saved, key=key,
                               disabled=not logged_in,
                               on_change=_toggle, args=(email, skill, key))
            completed += done

    st.progress(completed / len(missing),
                text=f"{completed} of {len(missing)} skills completed")