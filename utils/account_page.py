"""Sign in, create account and profile page."""
import streamlit as st

from utils import auth


def render(defaults, page_header, close_account):

    roles = ["Data Analyst", "Python Developer", "AI Engineer",
             "Machine Learning Engineer", "Web Developer", "Other"]

    st.button("Back to workspace", on_click=close_account)

    if not st.session_state.logged_in:

        left, center, right = st.columns([1, 2, 1])

        with center:

            page_header("🔐 Your Career Account",
                        "Sign in to keep your profile and resume skills.")

            sign_in_tab, create_tab = st.tabs(["Sign In", "Create Account"])

            with sign_in_tab, st.form("signin_form"):
                email = st.text_input("Email Address")
                password = st.text_input("Password", type="password")

                if st.form_submit_button("Sign In", type="primary",
                                         use_container_width=True):
                    user = auth.sign_in(email.strip(), password)

                    if user:
                        st.session_state.profile = user["profile"]
                        st.session_state.logged_in = True
                        st.session_state.last_gap = None

                        if user["skills"] or user["resume"]:
                            st.session_state.candidate_skills = user["skills"]
                            st.session_state.resume_text = user["resume"]
                        elif st.session_state.resume_text:
                            auth.save_resume(user["profile"]["email"],
                                             st.session_state.candidate_skills,
                                             st.session_state.resume_text)
                        st.rerun()
                    else:
                        st.error("Email or password is incorrect.")

            with create_tab, st.form("signup_form"):
                name = st.text_input("Full Name")
                new_email = st.text_input("Email Address")
                education = st.text_input("Education",
                                          placeholder="Example: B.Tech AI & DS")
                role = st.selectbox("Career Goal", roles)
                new_password = st.text_input("Password (8+ characters)",
                                             type="password")
                confirm = st.text_input("Confirm Password", type="password")

                if st.form_submit_button("Create Account", type="primary",
                                         use_container_width=True):
                    if not name.strip() or "@" not in new_email or "." not in new_email:
                        st.warning("Enter your name and a valid email.")
                    elif len(new_password) < 8:
                        st.warning("Password needs at least 8 characters.")
                    elif new_password != confirm:
                        st.warning("Passwords do not match.")
                    elif auth.create_user(name.strip(), new_email.strip(),
                                          new_password, education.strip(), role):
                        st.success("Account created. Open the Sign In tab.")
                    else:
                        st.warning("This email already has an account.")

    else:

        profile = st.session_state.profile
        skills = st.session_state.candidate_skills

        page_header("👤 My Career Profile", "Manage your details and progress.")

        done = sum([bool(profile["name"]), bool(profile["education"]),
                    bool(st.session_state.resume_text), bool(skills)])
        st.progress(done * 25, text=f"Profile {done * 25}% complete")

        details, security = st.tabs(["Profile", "Password"])

        with details, st.form("profile_edit_form"):
            st.caption(profile["email"])
            name = st.text_input("Full Name", value=profile["name"])
            education = st.text_input("Education", value=profile["education"])
            role = st.selectbox("Career Goal", roles,
                                index=roles.index(profile["target_role"]))

            if st.form_submit_button("Save Changes", type="primary"):
                if not name.strip():
                    st.warning("Name is required.")
                else:
                    auth.update_profile(profile["email"], name.strip(),
                                        education.strip(), role)
                    profile.update(name=name.strip(),
                                   education=education.strip(),
                                   target_role=role)
                    st.rerun()

        with security, st.form("password_form", clear_on_submit=True):
            old = st.text_input("Current Password", type="password")
            new = st.text_input("New Password (8+ characters)", type="password")

            if st.form_submit_button("Change Password"):
                if len(new) < 8:
                    st.warning("Password needs at least 8 characters.")
                elif auth.change_password(profile["email"], old, new):
                    st.success("Password changed.")
                else:
                    st.error("Current password is incorrect.")

        report = "\n".join([
            "CAREER REPORT", "",
            f"Name: {profile['name']}",
            f"Email: {profile['email']}",
            f"Education: {profile['education']}",
            f"Career goal: {profile['target_role']}",
            f"Skills: {', '.join(skills) or 'Not analyzed yet'}"
        ])

        st.download_button("Download Career Report", report,
                           file_name="career_report.txt")

        if st.button("Sign Out"):
            for key in ["logged_in", "profile", "candidate_skills",
                        "resume_text", "last_gap"]:
                st.session_state[key] = defaults[key]
            st.rerun()