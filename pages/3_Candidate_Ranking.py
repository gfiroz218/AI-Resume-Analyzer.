import streamlit as st
import pandas as pd
import plotly.express as px
from database import list_jobs, get_matches
from utils import load_css

st.set_page_config(page_title="Candidate Ranking", page_icon="🏆", layout="wide")
load_css()
if not st.session_state.get("user"):
    st.warning("Please log in from the main page.")
    st.stop()

st.title("🏆 Candidate Ranking")
jobs = list_jobs()
if not jobs:
    st.info("No jobs available.")
    st.stop()
options = {"All jobs": None}
options.update({f"{j['title']} (ID: {j['id']})": j["id"] for j in jobs})
selection = st.selectbox("Filter by job", list(options.keys()))
rows = get_matches(options[selection])
if not rows:
    st.info("No candidate results. Analyze resumes first.")
    st.stop()

df = pd.DataFrame([{
    "Candidate": r["candidate_name"], "Job": r["job_title"],
    "Overall Match (%)": r["overall_score"], "TF-IDF (%)": r["tfidf_score"],
    "BERT (%)": r["semantic_score"], "Skill Match (%)": r["skill_score"],
    "Matched Skills": r["matched_skills"], "Skills to Review": r["missing_skills"],
    "Analyzed": r["analyzed_at"]
} for r in rows])
df.insert(0, "Rank", range(1, len(df) + 1))
a, b, c = st.columns(3)
a.metric("Candidates", len(df))
b.metric("Highest match", f"{df['Overall Match (%)'].max():.1f}%")
c.metric("Average match", f"{df['Overall Match (%)'].mean():.1f}%")
st.dataframe(df, use_container_width=True, hide_index=True)
fig = px.bar(df, x="Candidate", y="Overall Match (%)", color="Overall Match (%)",
             range_y=[0, 100], title="Candidate Match Comparison", hover_data=["Job", "Matched Skills"])
st.plotly_chart(fig, use_container_width=True)

st.subheader("Detailed candidate review")
for i, r in enumerate(rows):
    with st.expander(f"#{i+1} {r['candidate_name']} — {r['overall_score']:.1f}%"):
        x, y, z = st.columns(3)
        x.metric("Overall", f"{r['overall_score']:.1f}%")
        y.metric("TF-IDF", f"{r['tfidf_score']:.1f}%")
        z.metric("Skill coverage", f"{r['skill_score']:.1f}%")
        st.write("**Matched skills:**", r["matched_skills"] or "None detected")
        st.write("**Skills to review:**", r["missing_skills"] or "None detected")
        st.caption("Absence from this list does not prove a candidate lacks a skill. Review the original resume and verify qualifications.")

