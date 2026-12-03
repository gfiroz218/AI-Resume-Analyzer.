import streamlit as st
from database import list_jobs, save_resume, save_match, get_job
from utils import extract_resume_text, candidate_name_from_file, load_css
from nlp_engine import analyze

st.set_page_config(page_title="Resume Analysis", page_icon="📄", layout="wide")
load_css()
if not st.session_state.get("user"):
    st.warning("Please log in from the main page.")
    st.stop()

st.title("📄 Resume Analysis")
st.write("Upload candidate resumes and compare them with a selected job description.")
jobs = [j for j in list_jobs(active_only=True)]
if not jobs:
    st.warning("Create an active job description before analyzing resumes.")
    st.stop()

job_options = {f"{j['title']} (ID: {j['id']})": j["id"] for j in jobs}
selected = st.selectbox("Select job description", list(job_options.keys()))
job_id = job_options[selected]
job = get_job(job_id)
with st.expander("View selected job description"):
    st.write(job["description"])

uploads = st.file_uploader("Upload resumes (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"], accept_multiple_files=True)
st.caption("Text-based PDFs are supported. Scanned image PDFs need OCR and may not produce readable text.")
with st.expander("Advanced NLP settings"):
    use_bert = st.checkbox("Enable Sentence-BERT semantic similarity (downloads model on first use)", value=False)
    st.caption("BERT adds semantic comparison but requires sentence-transformers and an internet connection for the first model download.")
    skill_weight = st.slider("Skill coverage weight (%)", 0, 100, 35)
    text_weight = 100 - skill_weight
    st.caption(f"Text similarity weight: {text_weight}% · Skill coverage weight: {skill_weight}%")

if st.button("Analyze Uploaded Resumes", type="primary", use_container_width=True):
    if not uploads:
        st.error("Upload at least one resume.")
    else:
        progress = st.progress(0)
        successes, errors = 0, []
        for index, file in enumerate(uploads):
            try:
                text = extract_resume_text(file)
                if len(text.strip()) < 30:
                    raise ValueError("No readable text extracted. This may be a scanned PDF.")
                candidate = candidate_name_from_file(file.name)
                resume_id = save_resume(candidate, file.name, file.type, text)
                result = analyze(job["description"], text, use_bert=use_bert,
                                 weights=(text_weight / 100, skill_weight / 100))
                save_match(job_id, resume_id, result)
                successes += 1
            except Exception as exc:
                errors.append(f"{file.name}: {exc}")
            progress.progress((index + 1) / len(uploads))
        if successes:
            st.success(f"Successfully analyzed {successes} resume(s). Open Candidate Ranking to view results.")
        for err in errors:
            st.warning(err)

