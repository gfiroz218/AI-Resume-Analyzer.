import streamlit as st
from database import init_db, verify_user, create_default_admin
from utils import load_css

st.set_page_config(page_title="AI Resume Matcher", page_icon="🧠", layout="wide")
init_db()
create_default_admin()
load_css()

if "user" not in st.session_state:
    st.session_state.user = None

def login():
    st.markdown("<div class='login-wrap'>", unsafe_allow_html=True)
    st.title("🧠 AI Resume Matcher")
    st.caption("Recruitment intelligence powered by Natural Language Processing")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True)
    if submitted:
        user = verify_user(username.strip(), password)
        if user:
            st.session_state.user = user
            st.rerun()
        st.error("Invalid username or password.")
    st.info("First-time demo login: **admin** / **admin123**. Change the password after logging in.")
    st.markdown("</div>", unsafe_allow_html=True)

if not st.session_state.user:
    login()
else:
    user = st.session_state.user
    with st.sidebar:
        st.title("🧠 Resume Matcher")
        st.write(f"Signed in as **{user['username']}**")
        st.caption(user["role"].title())
        st.divider()
        st.page_link("app.py", label="Dashboard", icon="🏠")
        st.page_link("pages/1_Job_Management.py", label="Job Management", icon="💼")
        st.page_link("pages/2_Resume_Analysis.py", label="Resume Analysis", icon="📄")
        st.page_link("pages/3_Candidate_Ranking.py", label="Candidate Ranking", icon="🏆")
        st.page_link("pages/4_Reports.py", label="Reports", icon="📊")
        st.page_link("pages/5_Account_Settings.py", label="Account Settings", icon="⚙️")
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.rerun()

    st.title("Recruiter Dashboard")
    st.write("Overview of jobs, uploaded resumes and candidate matching activity.")
    from database import dashboard_stats, list_jobs, recent_matches
    stats = dashboard_stats()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Jobs", stats["jobs"])
    c2.metric("Resumes Uploaded", stats["resumes"])
    c3.metric("Analyses Completed", stats["analyses"])
    c4.metric("Candidates Matched", stats["matches"])

    left, right = st.columns([1.1, 1])
    with left:
        st.subheader("Recent candidate matches")
        rows = recent_matches(8)
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)
        else:
            st.info("No candidate analysis yet. Create a job and upload resumes to begin.")
    with right:
        st.subheader("Active job descriptions")
        jobs = list_jobs(active_only=True)
        if jobs:
            for job in jobs[:8]:
                st.markdown(f"**{job['title']}**")
                st.caption(f"{job['department'] or 'General'} · {job['location'] or 'Location not specified'}")
                st.divider()
        else:
            st.info("No active jobs. Add a job description from Job Management.")

