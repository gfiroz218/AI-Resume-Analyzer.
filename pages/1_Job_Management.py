
import streamlit as st
from database import add_job, list_jobs, update_job_status
from utils import load_css

st.set_page_config(page_title="Job Management", page_icon="💼", layout="wide")
load_css()

if not st.session_state.get("user"):
    st.warning("Please log in from the main page.")
    st.stop()

st.title("💼 Job Management")
st.write("Create job vacancies and maintain their descriptions.")

# Dropdown options
job_titles = [
    "Python Developer",
    "Java Developer",
    "Web Developer",
    "Data Analyst",
    "Data Scientist",
    "Machine Learning Engineer",
    "Software Engineer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "AI Engineer",
    "Database Administrator"
]

departments = [
    "IT",
    "Software Development",
    "Data Science",
    "Artificial Intelligence",
    "Human Resources",
    "Finance",
    "Marketing"
]

locations = [
    "Bengaluru",
    "Chennai",
    "Hyderabad",
    "Mumbai",
    "Delhi",
    "Pune",
    "Remote"
]

# Sample job descriptions
job_descriptions = {
    "Python Developer": """We are looking for a Python Developer to develop, maintain and improve software applications.

Required Skills:
Python, Django or Flask, SQL, REST APIs, Git and problem-solving skills.

Responsibilities:
Develop applications, write clean code, debug software and collaborate with the development team.""",

    "Java Developer": """We are looking for a Java Developer to build and maintain reliable software applications.

Required Skills:
Java, Spring Boot, SQL, REST APIs, OOP and Git.

Responsibilities:
Develop Java applications, troubleshoot issues, write efficient code and collaborate with team members.""",

    "Web Developer": """We are looking for a Web Developer to create and maintain websites and web applications.

Required Skills:
HTML, CSS, JavaScript, responsive design, databases and Git.

Responsibilities:
Develop web pages, maintain website functionality and improve user experience.""",

    "Data Analyst": """We are looking for a Data Analyst to analyze data and generate meaningful insights.

Required Skills:
Python, SQL, Excel, data visualization, statistics and Power BI.

Responsibilities:
Analyze datasets, create reports, visualize trends and support data-driven decisions.""",

    "Data Scientist": """We are looking for a Data Scientist to analyze data and develop predictive models.

Required Skills:
Python, Pandas, NumPy, SQL, Machine Learning and statistics.

Responsibilities:
Analyze data, build models, evaluate results and communicate findings.""",

    "Machine Learning Engineer": """We are looking for a Machine Learning Engineer to develop and deploy machine learning solutions.

Required Skills:
Python, Scikit-learn, TensorFlow or PyTorch, SQL and Machine Learning.

Responsibilities:
Develop models, prepare data, evaluate performance and deploy ML applications.""",

    "Software Engineer": """We are looking for a Software Engineer to design, develop and maintain software systems.

Required Skills:
Programming, data structures, algorithms, SQL, Git and software development.

Responsibilities:
Build software, test applications, fix bugs and work with development teams.""",

    "Frontend Developer": """We are looking for a Frontend Developer to build responsive and interactive user interfaces.

Required Skills:
HTML, CSS, JavaScript, React, responsive design and Git.

Responsibilities:
Develop UI components, improve usability and integrate APIs.""",

    "Backend Developer": """We are looking for a Backend Developer to develop server-side applications and APIs.

Required Skills:
Python or Java, SQL, REST APIs, databases and backend frameworks.

Responsibilities:
Build APIs, manage databases, maintain server logic and improve performance.""",

    "Full Stack Developer": """We are looking for a Full Stack Developer to develop frontend and backend applications.

Required Skills:
HTML, CSS, JavaScript, Python or Java, SQL, REST APIs and Git.

Responsibilities:
Develop full-stack applications, integrate APIs and maintain web systems.""",

    "AI Engineer": """We are looking for an AI Engineer to develop and integrate artificial intelligence applications.

Required Skills:
Python, Machine Learning, NLP, APIs and AI frameworks.

Responsibilities:
Develop AI solutions, integrate models and test AI-powered applications.""",

    "Database Administrator": """We are looking for a Database Administrator to manage and maintain databases.

Required Skills:
SQL, database management, backups, security and performance optimization.

Responsibilities:
Maintain databases, monitor performance, manage backups and ensure data reliability."""
}

with st.expander("➕ Add a new job", expanded=True):

    with st.form("add_job"):

        title = st.selectbox("Job Title", job_titles)

        department = st.selectbox("Department", departments)

        location = st.selectbox("Location", locations)

        # Two options for Job Description
        description_type = st.selectbox(
            "Job Description",
            ["Auto Generate", "Manual Entry"]
        )

        if description_type == "Auto Generate":

            description = st.text_area(
                "Generated Job Description",
                value=job_descriptions[title],
                height=250
            )

        else:

            description = st.text_area(
                "Enter Job Description",
                height=250,
                placeholder="Enter responsibilities, required skills, qualifications and experience..."
            )

        submit = st.form_submit_button("Save Job", type="primary")

    if submit:

        if description.strip():

            add_job(
                title,
                department,
                location,
                description.strip()
            )

            st.success("Job saved successfully!")
            st.rerun()

        else:
            st.error("Please enter the job description.")

st.divider()

st.subheader("Existing Jobs")

jobs = list_jobs()

if jobs:

    for job in jobs:

        with st.container(border=True):

            a, b = st.columns([4, 1])

            a.markdown(f"### {job['title']}")

            a.caption(
                f"{job['department'] or 'General'} | "
                f"{job['location'] or 'Location not specified'} | "
                f"Created: {job['created_at']}"
            )

            a.write(
                job["description"][:450] +
                ("..." if len(job["description"]) > 450 else "")
            )

            new_status = b.selectbox(
                "Status",
                ["Active", "Closed"],
                index=0 if job["status"] == "Active" else 1,
                key=f"status_{job['id']}"
            )

            if new_status != job["status"]:

                if b.button("Update", key=f"update_{job['id']}"):

                    update_job_status(
                        job["id"],
                        new_status
                    )

                    st.rerun()

else:

    st.info("No jobs created yet.")