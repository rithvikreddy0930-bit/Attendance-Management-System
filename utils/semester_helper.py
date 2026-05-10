import sqlite3
from flask import session

DB_PATH = "database/attendance.db"


def get_db():
    return sqlite3.connect(DB_PATH)


def get_active_semester():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, academic_year, semester_number
        FROM semesters
        WHERE is_active = 1
        LIMIT 1
    """)

    semester = cursor.fetchone()
    conn.close()
    return semester


def ensure_session_semester():
    if "active_semester_id" not in session:
        semester = get_active_semester()
        if semester:
            session["active_semester_id"] = semester[0]


def set_active_semester(semester_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("UPDATE semesters SET is_active = 0")
    cursor.execute(
        "UPDATE semesters SET is_active = 1 WHERE id = ?",
        (semester_id,)
    )

    conn.commit()
    conn.close()

    session["active_semester_id"] = semester_id
