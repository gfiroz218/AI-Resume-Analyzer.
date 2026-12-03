# AI Resume Analyzer & Job Matching System

A Streamlit + SQLite recruitment application with recruiter login, job management, resume upload, NLP matching, ranking and downloadable reports.

## 1. Requirements
- Windows 10/11, macOS or Linux
- Python 3.10–3.12 recommended
- Internet connection for installing packages
- Optional Sentence-BERT model download on first use

## 2. Install and run (Windows)
1. Extract `AI_Resume_Matcher_Complete.zip`.
2. Open the extracted `AI_Resume_Matcher_Complete` folder.
3. Open PowerShell in that folder.
4. Create a virtual environment:

```powershell
py -m venv venv
```

5. Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
venv\Scripts\activate
```

6. Install the core dependencies:

```powershell
pip install -r requirements-basic.txt
```

7. Start the application:

```powershell
streamlit run app.py
```

8. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## 3. Demo login
- Username: `admin`
- Password: `admin123`

Change the default password from **Account Settings** immediately after first login. The SQLite database is created automatically at `data/resume_matcher.db`.

## 4. Optional Sentence-BERT
The application works without Sentence-BERT using TF-IDF and skill coverage. To enable semantic similarity:
1. Install the optional packages:

```powershell
pip install sentence-transformers
```

2. In Resume Analysis, enable **Sentence-BERT semantic similarity**.
3. The first use downloads the `all-MiniLM-L6-v2` model. Later runs use the local model cache.

Sentence-BERT can require several hundred MB of downloads and may run slowly on CPU.

## 5. Application modules
- Dashboard: jobs, resumes, analysis count and recent matches.
- Job Management: create job descriptions and activate/close jobs.
- Resume Analysis: upload multiple resumes and analyze them against a selected job.
- Candidate Ranking: ranked list, chart, skill matches and missing skills.
- Reports: Excel, CSV and PDF exports.
- Account Settings: password changes and admin-created recruiter accounts.

## 6. NLP methodology and score
Default score when Sentence-BERT is disabled:

`Overall = 65% × TF-IDF cosine similarity + 35% × required skill coverage`

When Sentence-BERT is enabled, text similarity is:

`Text similarity = 40% × TF-IDF + 60% × Sentence-BERT cosine similarity`

Then:

`Overall = 65% × text similarity + 35% × skill coverage`

The skill coverage score is the percentage of detected job-description skills also detected in the resume. The weights can be adjusted on the Resume Analysis page.

## 7. Supported resume formats
- PDF (text-based PDFs)
- DOCX
- TXT

Scanned/image-only PDFs are not OCR processed in this version. They need an OCR extension before analysis.

## 8. Important limitations and responsible use
- The skill dictionary in `nlp_engine.py` is a starter list. Customize it for the job domain and add synonyms.
- TF-IDF measures word/phrase overlap; Sentence-BERT improves semantic matching but does not validate a person's actual competence.
- Experience duration, education, certifications, and projects are not yet independently verified or fully structured into fields.
- Do not use age, gender, caste, religion, disability, photograph, address or other protected/sensitive traits in candidate ranking.
- Do not automatically reject or hire candidates based on a score. Recruiters must review the original resume, verify claims and apply consistent job-related criteria.
- This starter project is intended for local demonstration. Before public/production deployment, add HTTPS, secure secret management, CSRF/session hardening, access controls, audit logs, file-size limits, malware scanning, backups, retention/deletion controls and privacy/legal review.
- Passwords are stored using PBKDF2-HMAC-SHA256 with a random salt. This is a starter authentication implementation, not a substitute for a security review.

## 9. Project structure

```text
AI_Resume_Matcher_Complete/
│
├── app.py
├── database.py
├── nlp_engine.py
├── utils.py
├── requirements.txt
├── requirements-basic.txt
├── README.md
├── data/
│   └── (SQLite database created automatically)
└── pages/
    ├── 1_Job_Management.py
    ├── 2_Resume_Analysis.py
    ├── 3_Candidate_Ranking.py
    ├── 4_Reports.py
    └── 5_Account_Settings.py
```

