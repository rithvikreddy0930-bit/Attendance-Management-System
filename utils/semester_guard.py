import sqlite3
from flask import session, abort

DB_PATH = "database/attendance.db"


def get_db():
    return sqlite3.connect(DB_PATH)


def is_active_semester():
    """
    Returns True if the selected semester is the current active semester.
    """
    active_semester_id = session.get("active_semester_id")

    if not active_semester_id:
        return False

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT is_active
        FROM semesters
        WHERE id = ?
        LIMIT 1
    """, (active_semester_id,))

    row = cursor.fetchone()
    conn.close()

    return bool(row and row[0] == 1)


def block_if_read_only():
    """
    Abort request if semester is not active.
    """
    if not is_active_semester():
        abort(403)
