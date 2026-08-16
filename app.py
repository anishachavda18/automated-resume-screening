from flask import Flask, render_template, request, session
import os

from resume_processor import extract_text_from_pdf, extract_skills
from matcher import calculate_match
from database import get_connection


app = Flask(__name__)

app.secret_key = "resume_screening_secret_key"

UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =========================
# HOME / JOB REQUIREMENTS
# =========================

@app.route("/")
def home():
    return render_template("job.html")


# =========================
# JOB REQUIREMENTS
# =========================

@app.route("/job", methods=["GET", "POST"])
def job():

    if request.method == "POST":

        job_title = request.form["job_title"]

        required_skills = request.form["required_skills"]

        required_skills = [
            skill.strip().lower()
            for skill in required_skills.split(",")
            if skill.strip()
        ]

        # Convert skills to text
        skills_text = ", ".join(required_skills)

        # =========================
        # SAVE JOB IN DATABASE
        # =========================

        connection = get_connection()

        try:

            with connection.cursor() as cursor:

                sql = """
                INSERT INTO jobs
                (job_title, required_skills)
                VALUES (%s, %s)
                """

                cursor.execute(
                    sql,
                    (job_title, skills_text)
                )

                job_id = cursor.lastrowid

            connection.commit()

        finally:
            connection.close()

        print("Job saved in database. ID:", job_id)

        # Save job information in session
        session["job_id"] = job_id
        session["job_title"] = job_title
        session["required_skills"] = required_skills

        return render_template(
            "upload_resume.html",
            job_title=job_title,
            required_skills=required_skills
        )

    return render_template("job.html")


# =========================
# RESUME UPLOAD
# =========================

@app.route("/upload", methods=["POST"])
def upload_resume():

    if "resume" not in request.files:
        return "No resume selected"

    resume = request.files["resume"]

    if resume.filename == "":
        return "No file selected"

    # Check PDF
    if not resume.filename.lower().endswith(".pdf"):
        return "Please upload a PDF resume"

    # =========================
    # SAVE PDF FILE
    # =========================

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        resume.filename
    )

    resume.save(file_path)

    print("Resume uploaded:", resume.filename)

    # =========================
    # EXTRACT RESUME TEXT
    # =========================

    text = extract_text_from_pdf(file_path)

    # =========================
    # EXTRACT RESUME SKILLS
    # =========================

    skills = extract_skills(text)

    print("\n========== EXTRACTED SKILLS ==========")

    for skill in skills:
        print(skill)

    print("======================================\n")


    # =========================
    # SAVE RESUME IN DATABASE
    # =========================

    skills_text = ", ".join(skills)

    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            sql = """
            INSERT INTO resumes
            (file_name, extracted_text, extracted_skills)
            VALUES (%s, %s, %s)
            """

            cursor.execute(
                sql,
                (
                    resume.filename,
                    text,
                    skills_text
                )
            )

            resume_id = cursor.lastrowid

        connection.commit()

    finally:
        connection.close()

    print("Resume saved in database. ID:", resume_id)


    # =========================
    # GET JOB REQUIREMENTS
    # =========================

    job_id = session.get(
        "job_id",
        None
    )

    job_title = session.get(
        "job_title",
        "Not Available"
    )

    required_skills = session.get(
        "required_skills",
        []
    )


    # =========================
    # CALCULATE MATCH
    # =========================

    match_percentage, matched_skills, missing_skills = calculate_match(
        skills,
        required_skills
    )


    # =========================
    # SAVE SCREENING RESULT
    # =========================

    matched_text = ", ".join(matched_skills)

    missing_text = ", ".join(missing_skills)

    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            sql = """
            INSERT INTO screening_results
            (
                resume_id,
                job_id,
                matched_skills,
                missing_skills,
                match_percentage
            )
            VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(
                sql,
                (
                    resume_id,
                    job_id,
                    matched_text,
                    missing_text,
                    match_percentage
                )
            )

            result_id = cursor.lastrowid

        connection.commit()

    finally:
        connection.close()

    print("Screening result saved in database. ID:", result_id)


    # =========================
    # SCREENING RESULT
    # =========================

    print("\n========== SCREENING RESULT ==========")

    print("Job ID:", job_id)

    print("Job Title:", job_title)

    print("Resume ID:", resume_id)

    print("Resume Skills:", skills)

    print("Required Skills:", required_skills)

    print("Matched Skills:", matched_skills)

    print("Missing Skills:", missing_skills)

    print("Match Percentage:", match_percentage, "%")

    print("======================================\n")


    # =========================
    # RESULT PAGE
    # =========================

    return render_template(
        "result.html",
        job_title=job_title,
        resume_filename=resume.filename,
        skills=skills,
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        match_percentage=match_percentage
    )

# =========================
# ADMIN DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT COUNT(*) AS total FROM resumes"
            )
            total_resumes = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS total FROM jobs"
            )
            total_jobs = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS total FROM screening_results"
            )
            total_screenings = cursor.fetchone()["total"]

            cursor.execute(
                """
                SELECT AVG(match_percentage) AS average
                FROM screening_results
                """
            )

            average_match = cursor.fetchone()["average"] or 0

            cursor.execute(
                """
                SELECT
                    resumes.file_name,
                    jobs.job_title,
                    screening_results.matched_skills,
                    screening_results.missing_skills,
                    screening_results.match_percentage,
                    screening_results.screened_at
                FROM screening_results
                INNER JOIN resumes
                    ON screening_results.resume_id = resumes.id
                INNER JOIN jobs
                    ON screening_results.job_id = jobs.id
                ORDER BY screening_results.id DESC
                LIMIT 10
                """
            )

            results = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "dashboard.html",
        total_resumes=total_resumes,
        total_jobs=total_jobs,
        total_screenings=total_screenings,
        average_match=round(average_match, 2),
        results=results
    )

# =========================
# SCREENING HISTORY
# =========================

@app.route("/history")
def history():

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    screening_results.id,
                    resumes.file_name,
                    jobs.job_title,
                    screening_results.matched_skills,
                    screening_results.missing_skills,
                    screening_results.match_percentage,
                    screening_results.screened_at
                FROM screening_results

                INNER JOIN resumes
                    ON screening_results.resume_id = resumes.id

                INNER JOIN jobs
                    ON screening_results.job_id = jobs.id

                ORDER BY screening_results.id DESC
                """
            )

            results = cursor.fetchall()

    finally:
        connection.close()

    return render_template(
        "history.html",
        results=results
    )
# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":
    app.run(debug=True)