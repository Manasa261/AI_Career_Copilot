"""Saves scores for signed-in users and shows them."""
import sqlite3
from contextlib import closing

import streamlit as st

from utils import auth


def _connect():
    con = sqlite3.connect(auth.DB)
    con.execute("CREATE TABLE IF NOT EXISTS scores (email TEXT, kind TEXT, score INTEGER)")
    return con


def record(kind, score):
    if st.session_state.logged_in:
        with closing(_connect()) as con, con:
            con.execute("INSERT INTO scores VALUES (?,?,?)",
                        (st.session_state.profile["email"], kind, round(score)))


def render():
    st.markdown("### Your Progress")
    if not st.session_state.logged_in:
        st.info("Sign in to save and see your progress.")
        return

    with closing(_connect()) as con:
        rows = con.execute("SELECT kind, score FROM scores WHERE email=? ORDER BY rowid",
                           (st.session_state.profile["email"],)).fetchall()

    for col, kind in zip(st.columns(2), ["Mock Interview", "Job Match"]):
        scores = [s for k, s in rows if k == kind]
        with col:
            st.markdown(f"**{kind}**")
            if scores:
                st.metric("Latest Score", f"{scores[-1]}%")
                st.progress(scores[-1])
                st.caption(f"Best: {max(scores)}% | Attempts: {len(scores)}")
            else:
                st.caption("No scores yet.")