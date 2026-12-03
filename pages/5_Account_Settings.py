import streamlit as st
from database import change_password, add_user
from utils import load_css

st.set_page_config(page_title="Account Settings", page_icon="⚙️", layout="wide")
load_css()
user = st.session_state.get("user")
if not user:
    st.warning("Please log in from the main page.")
    st.stop()

st.title("⚙️ Account Settings")
st.subheader("Change password")
with st.form("change_password"):
    p1 = st.text_input("New password", type="password")
    p2 = st.text_input("Confirm new password", type="password")
    submit = st.form_submit_button("Update password")
if submit:
    if len(p1) < 8:
        st.error("Use at least 8 characters.")
    elif p1 != p2:
        st.error("Passwords do not match.")
    else:
        change_password(user["id"], p1)
        st.success("Password updated.")

if user["role"] == "admin":
    st.divider()
    st.subheader("Create recruiter account")
    with st.form("create_user"):
        username = st.text_input("New username")
        password = st.text_input("Temporary password", type="password")
        create = st.form_submit_button("Create account")
    if create:
        try:
            if not username.strip() or len(password) < 8:
                st.error("Enter a username and a password of at least 8 characters.")
            else:
                add_user(username.strip(), password)
                st.success("Recruiter account created.")
        except Exception:
            st.error("That username already exists.")

