import sqlite3
from models.event_model import get_event_for_date

# ======================= ADDED IMPORT =======================
from flask import session
# ===========================================================

DB_PATH = "database/attendance.db"


def get_db():
    return sqlite3.connect(DB_PATH)


# --------------------------------------------------
# Attendance Existence & Marking
# --------------------------------------------------

def attendance_exists_for_date(attendance_date):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    if semester_id:
        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ? AND semester_id = ?",
            (attendance_date, semester_id)
        )
    else:
        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ?",
            (attendance_date,)
        )
    # =========================================================

    exists = cursor.fetchone()[0] > 0
    conn.close()
    return exists


def mark_attendance(member_id, attendance_date, time, day, status):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    cursor.execute("""
        INSERT INTO attendance (member_id, date, time, day, status, semester_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (member_id, attendance_date, time, day, status, semester_id))

    conn.commit()
    conn.close()


# --------------------------------------------------
# Attendance Records
# --------------------------------------------------

def get_attendance_for_date(attendance_date):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    cursor.execute("""
        SELECT
            m.roll_no,
            m.name,
            COALESCE(CAST(a.status AS INTEGER), 0) AS status
        FROM members m
        LEFT JOIN attendance a
            ON a.member_id = m.id
            AND a.date = ?
            AND a.semester_id = ?
        WHERE m.semester_id = ?
        ORDER BY m.roll_no
    """, (attendance_date, semester_id, semester_id))

    rows = cursor.fetchall()
    conn.close()

    event_name = get_event_for_date(attendance_date)
    return rows, event_name


def get_latest_attendance_date():
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    if semester_id:
        cursor.execute(
            "SELECT MAX(date) FROM attendance WHERE semester_id = ?",
            (semester_id,)
        )
    else:
        cursor.execute("SELECT MAX(date) FROM attendance")
    # =========================================================

    latest_date = cursor.fetchone()[0]

    conn.close()
    return latest_date


def get_all_attendance_dates():
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    if semester_id:
        cursor.execute("""
            SELECT DISTINCT date
            FROM attendance
            WHERE semester_id = ?
            ORDER BY date
        """, (semester_id,))
    else:
        cursor.execute("""
            SELECT DISTINCT date
            FROM attendance
            ORDER BY date
        """)
    # =========================================================

    dates = [row[0] for row in cursor.fetchall()]
    conn.close()
    return dates


# --------------------------------------------------
# Attendance Percentage
# --------------------------------------------------

def get_attendance_percentage():
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    cursor.execute("""
        SELECT 
            m.roll_no,
            m.name,
            COUNT(a.id) AS total_days,
            COALESCE(SUM(a.status), 0) AS present_days
        FROM members m
        LEFT JOIN attendance a
            ON m.id = a.member_id
            AND a.semester_id = ?
        WHERE m.semester_id = ?
        GROUP BY m.id
        ORDER BY m.roll_no
    """, (semester_id, semester_id))

    rows = cursor.fetchall()
    conn.close()

    result = []
    for idx, (roll_no, name, total, present) in enumerate(rows, start=1):
        percentage = round((present / total) * 100, 2) if total > 0 else 0
        result.append((idx, roll_no, name, total, present, percentage))

    return result


def get_attendance_report_data(attendance_date):
    """
    Returns attendance data for a given date
    Ensures ALL members are included
    """
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    cursor.execute("""
        SELECT
            m.roll_no,
            m.name,
            m.year,
            m.branch,
            m.section,
            COALESCE(CAST(a.status AS INTEGER), 0) AS status
        FROM members m
        LEFT JOIN attendance a
            ON m.id = a.member_id
            AND a.date = ?
            AND a.semester_id = ?
        WHERE m.semester_id = ?
        ORDER BY m.roll_no
    """, (attendance_date, semester_id, semester_id))

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_attendance_for_member(member_id):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    cursor.execute("""
        SELECT date, CAST(status AS INTEGER)
        FROM attendance
        WHERE member_id = ?
          AND semester_id = ?
        ORDER BY date
    """, (member_id, semester_id))

    rows = cursor.fetchall()
    conn.close()

    return [
        {"date": row[0], "status": row[1]}
        for row in rows
    ]
