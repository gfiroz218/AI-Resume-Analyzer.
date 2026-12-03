import io
import streamlit as st
import pandas as pd
from database import list_jobs, get_matches
from utils import load_css

st.set_page_config(page_title="Reports", page_icon="📊", layout="wide")
load_css()
if not st.session_state.get("user"):
    st.warning("Please log in from the main page.")
    st.stop()

st.title("📊 Reports & Exports")
jobs = list_jobs()
options = {"All jobs": None}
options.update({f"{j['title']} (ID: {j['id']})": j["id"] for j in jobs})
selection = st.selectbox("Select report scope", list(options.keys()))
rows = get_matches(options[selection])
if not rows:
    st.info("No matching results are available to report.")
    st.stop()

df = pd.DataFrame([{
    "Candidate": r["candidate_name"], "Resume File": r["filename"], "Job": r["job_title"],
    "Overall Match (%)": r["overall_score"], "TF-IDF (%)": r["tfidf_score"],
    "Semantic Match (%)": r["semantic_score"], "Skill Coverage (%)": r["skill_score"],
    "Matched Skills": r["matched_skills"], "Skills to Review": r["missing_skills"],
    "Analyzed At": r["analyzed_at"]
} for r in rows])
st.dataframe(df, use_container_width=True, hide_index=True)

st.download_button("⬇️ Download Excel report",
    data=(lambda: (lambda b: (df.to_excel(b, index=False), b.getvalue())[1])(io.BytesIO()))(),
    file_name="resume_matching_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True)

st.download_button("⬇️ Download CSV report", data=df.to_csv(index=False).encode("utf-8"),
    file_name="resume_matching_report.csv", mime="text/csv", use_container_width=True)

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=12*mm, leftMargin=12*mm)
    styles = getSampleStyleSheet()
    story = [Paragraph("AI Resume Matcher - Candidate Report", styles["Title"]), Spacer(1, 8)]
    data = [["Rank", "Candidate", "Job", "Overall", "TF-IDF", "Skills"]]
    for i, r in enumerate(rows, 1):
        data.append([str(i), r["candidate_name"], r["job_title"], f'{r["overall_score"]:.1f}%',
                     f'{r["tfidf_score"]:.1f}%', f'{r["skill_score"]:.1f}%'])
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#EFF4FA")]),
        ("PADDING", (0,0), (-1,-1), 7)
    ]))
    story.append(table)
    story.append(Spacer(1, 10))
    story.append(Paragraph("Scores are decision-support indicators, not automated hiring decisions. Review original resumes and verify candidate information.", styles["BodyText"]))
    doc.build(story)
    st.download_button("⬇️ Download PDF report", data=buffer.getvalue(),
        file_name="resume_matching_report.pdf", mime="application/pdf", use_container_width=True)
except ImportError:
    st.warning("Install reportlab to enable PDF export.")

