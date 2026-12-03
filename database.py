import sqlite3
import hashlib
import os
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "data" / "resume_matcher.db"
DB_PATH.parent.mkdir(exist_ok=True)

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 180000).hex()
    return salt, digest

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'recruiter',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS jobs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            department TEXT,
            location TEXT,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Active',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS resumes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT NOT NULL,
            filename TEXT NOT NULL,
            file_type TEXT,
            resume_text TEXT NOT NULL,
            uploaded_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS matches(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
            resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
            overall_score REAL,
            tfidf_score REAL,
            semantic_score REAL,
            skill_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            analyzed_at TEXT NOT NULL,
            UNIQUE(job_id, resume_id)
        );
        """)

def create_default_admin():
    with connect() as c:
        if not c.execute("SELECT id FROM users WHERE username='admin'").fetchone():
            salt, digest = hash_password("admin123")
            c.execute("INSERT INTO users(username,salt,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                      ("admin", salt, digest, "admin", datetime.now().isoformat(timespec="seconds")))

def verify_user(username, password):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if not row:
        return None
    _, digest = hash_password(password, row["salt"])
    if digest == row["password_hash"]:
        return {"id": row["id"], "username": row["username"], "role": row["role"]}
    return None

def change_password(user_id, new_password):
    salt, digest = hash_password(new_password)
    with connect() as c:
        c.execute("UPDATE users SET salt=?, password_hash=? WHERE id=?", (salt, digest, user_id))

def add_user(username, password, role="recruiter"):
    salt, digest = hash_password(password)
    with connect() as c:
        c.execute("INSERT INTO users(username,salt,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                  (username, salt, digest, role, datetime.now().isoformat(timespec="seconds")))

def add_job(title, department, location, description):
    with connect() as c:
        c.execute("INSERT INTO jobs(title,department,location,description,created_at) VALUES(?,?,?,?,?)",
                  (title, department, location, description, datetime.now().isoformat(timespec="seconds")))

def list_jobs(active_only=False):
    with connect() as c:
        q = "SELECT * FROM jobs"
        if active_only:
            q += " WHERE status='Active'"
        q += " ORDER BY id DESC"
        return [dict(r) for r in c.execute(q).fetchall()]

def get_job(job_id):
    with connect() as c:
        r = c.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(r) if r else None

def update_job_status(job_id, status):
    with connect() as c:
        c.execute("UPDATE jobs SET status=? WHERE id=?", (status, job_id))

def save_resume(name, filename, file_type, text):
    with connect() as c:
        old = c.execute("SELECT id FROM resumes WHERE filename=?", (filename,)).fetchone()
        if old:
            c.execute("UPDATE resumes SET candidate_name=?,file_type=?,resume_text=?,uploaded_at=? WHERE id=?",
                      (name, file_type, text, datetime.now().isoformat(timespec="seconds"), old["id"]))
            return old["id"]
        cur = c.execute("INSERT INTO resumes(candidate_name,filename,file_type,resume_text,uploaded_at) VALUES(?,?,?,?,?)",
                        (name, filename, file_type, text, datetime.now().isoformat(timespec="seconds")))
        return cur.lastrowid

def list_resumes():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id,candidate_name,filename,file_type,uploaded_at FROM resumes ORDER BY id DESC").fetchall()]

def get_resume(resume_id):
    with connect() as c:
        r = c.execute("SELECT * FROM resumes WHERE id=?", (resume_id,)).fetchone()
        return dict(r) if r else None

def save_match(job_id, resume_id, result):
    with connect() as c:
        c.execute("""INSERT INTO matches(job_id,resume_id,overall_score,tfidf_score,semantic_score,skill_score,
                    matched_skills,missing_skills,analyzed_at) VALUES(?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(job_id,resume_id) DO UPDATE SET overall_score=excluded.overall_score,
                    tfidf_score=excluded.tfidf_score,semantic_score=excluded.semantic_score,
                    skill_score=excluded.skill_score,matched_skills=excluded.matched_skills,
                    missing_skills=excluded.missing_skills,analyzed_at=excluded.analyzed_at""",
                  (job_id, resume_id, result["overall"], result["tfidf"], result["semantic"],
                   result["skill"], ", ".join(result["matched"]), ", ".join(result["missing"]),
                   datetime.now().isoformat(timespec="seconds")))

def get_matches(job_id=None):
    sql = """SELECT m.*, j.title AS job_title, r.candidate_name, r.filename
             FROM matches m JOIN jobs j ON j.id=m.job_id JOIN resumes r ON r.id=m.resume_id"""
    params = ()
    if job_id:
        sql += " WHERE m.job_id=?"
        params = (job_id,)
    sql += " ORDER BY m.overall_score DESC"
    with connect() as c:
        return [dict(r) for r in c.execute(sql, params).fetchall()]

def dashboard_stats():
    with connect() as c:
        return {
            "jobs": c.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
            "resumes": c.execute("SELECT COUNT(*) FROM resumes").fetchone()[0],
            "analyses": c.execute("SELECT COUNT(*) FROM matches").fetchone()[0],
            "matches": c.execute("SELECT COUNT(*) FROM matches WHERE overall_score >= 50").fetchone()[0]
        }

def recent_matches(limit=8):
    with connect() as c:
        rows = c.execute("""SELECT r.candidate_name AS Candidate,j.title AS Job,
            ROUND(m.overall_score,1) AS Match,m.analyzed_at AS Analyzed
            FROM matches m JOIN jobs j ON j.id=m.job_id JOIN resumes r ON r.id=m.resume_id
            ORDER BY m.analyzed_at DESC LIMIT ?""", (limit,)).fetchall()
        return [dict(r) for r in rows]

