"""Job application tracker: add, view, update and delete."""
import sqlite3
from contextlib import closing

import streamlit as st

from utils import auth

STATUSES = ["Applied", "Interview", "Selected", "Rejected"]


def _query(sql, args=()):
    with closing(sqlite3.connect(auth.DB)) as con, con:
        con.execute("""CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY, email TEXT, company TEXT, role TEXT,
            applied TEXT, status TEXT)""")
        return con.execute(sql, args).fetchall()


def _update(app_id):
    _query("UPDATE applications SET status=? WHERE id=?",
           (st.session_state[f"status_{app_id}"], app_id))


def _delete(app_id):
    _query("DELETE FROM applications WHERE id=?", (app_id,))


def render():
    if not st.session_state.logged_in:
        st.info("Sign in to use the application tracker.")
        return
    email = st.session_state.profile["email"]

    with st.form("add_application", clear_on_submit=True):
        company = st.text_input("Company Name")
        role = st.text_input("Job Role")
        applied = st.date_input("Date Applied")
        status = st.selectbox("Status", STATUSES)
        if st.form_submit_button("Add Application", type="primary"):
            if company.strip() and role.strip():
                _query("INSERT INTO applications (email,company,role,applied,status) "
                       "VALUES (?,?,?,?,?)",
                       (email, company.strip(), role.strip(), str(applied), status))
                st.success("Application added.")
            else:
                st.warning("Enter the company name and job role.")

    rows = _query("SELECT id,company,role,applied,status FROM applications "
                  "WHERE email=? ORDER BY applied DESC", (email,))

    for col, name in zip(st.columns(4), STATUSES):
        col.metric(name, sum(row[4] == name for row in rows))

    if not rows:
        st.info("No applications yet.")

    for app_id, company, role, applied, status in rows:
        with st.container(border=True):
            info, choose, remove = st.columns([3, 2, 1])
            info.text(f"{company}\n{role} | {applied}")
            choose.selectbox("Status", STATUSES, index=STATUSES.index(status),
                             key=f"status_{app_id}", on_change=_update, args=(app_id,))
            remove.button("Delete", key=f"delete_{app_id}",
                          on_click=_delete, args=(app_id,))