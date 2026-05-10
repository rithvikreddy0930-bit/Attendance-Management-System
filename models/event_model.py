import sqlite3
from datetime import datetime, timedelta, date

# ======================= ADDED IMPORT =======================
from flask import session
# ===========================================================

DB_PATH = "database/attendance.db"


def get_db():
    return sqlite3.connect(DB_PATH)


def compute_status(start_date, end_date):
    today = date.today()
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()

    if today < start:
        return "Upcoming"
    elif start <= today <= end:
        return "Ongoing"
    else:
        return "Completed"


def get_all_events(status_filter=None):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    if semester_id:
        cursor.execute("""
            SELECT id, name, start_date, end_date
            FROM events
            WHERE semester_id = ?
            ORDER BY start_date DESC
        """, (semester_id,))
    else:
        cursor.execute("""
            SELECT id, name, start_date, end_date
            FROM events
            ORDER BY start_date DESC
        """)

    rows = cursor.fetchall()
    conn.close()

    events = []
    today = date.today().isoformat()

    for r in rows:
        status = (
            "Upcoming" if r[2] > today else
            "Completed" if r[3] < today else
            "Ongoing"
        )

        if status_filter and status != status_filter:
            continue

        events.append({
            "id": r[0],
            "name": r[1],
            "start_date": r[2],
            "end_date": r[3],
            "status": status
        })

    return events


def create_event(name, start_date, end_date, description):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    cursor.execute("""
        INSERT INTO events (name, start_date, end_date, description, semester_id)
        VALUES (?, ?, ?, ?, ?)
    """, (name, start_date, end_date, description, semester_id))

    event_id = cursor.lastrowid

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    current = start
    while current <= end:
        cursor.execute("""
            INSERT OR IGNORE INTO event_dates (event_id, event_date)
            VALUES (?, ?)
        """, (event_id, current.strftime("%Y-%m-%d")))
        current += timedelta(days=1)

    conn.commit()
    conn.close()


def get_event_for_date(date):
    conn = get_db()
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    if semester_id:
        cursor.execute("""
            SELECT e.name
            FROM event_dates ed
            JOIN events e ON ed.event_id = e.id
            WHERE ed.event_date = ?
              AND e.semester_id = ?
        """, (date, semester_id))
    else:
        cursor.execute("""
            SELECT e.name
            FROM event_dates ed
            JOIN events e ON ed.event_id = e.id
            WHERE ed.event_date = ?
        """, (date,))

    row = cursor.fetchone()
    conn.close()

    return row[0] if row else None
