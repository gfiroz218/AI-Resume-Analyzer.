import io
import re
import streamlit as st
import fitz
from docx import Document

def load_css():
    st.markdown("""
    <style>
    .block-container {padding-top: 1.8rem; max-width: 1450px;}
    [data-testid="stMetric"] {background: var(--secondary-background-color); padding: 15px; border-radius: 12px;}
    .stButton>button {border-radius: 9px;}
    </style>
    """, unsafe_allow_html=True)

def extract_resume_text(uploaded):
    name = uploaded.name.lower()
    data = uploaded.getvalue()
    if name.endswith(".pdf"):
        doc = fitz.open(stream=data, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    raise ValueError("Unsupported file format.")

def candidate_name_from_file(filename):
    name = filename.rsplit(".", 1)[0]
    name = re.sub(r"[_\-]+", " ", name)
    return name.strip() or "Candidate"

