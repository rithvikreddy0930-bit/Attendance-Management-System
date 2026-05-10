from flask import Blueprint, render_template, session, redirect
import sqlite3

DB_PATH = "database/attendance.db"

member_bp = Blueprint("member", __name__)


@member_bp.route("/member/attendance")
def view_attendance():
    if not session.get("member_logged_in"):
        return redirect("/login")

    member_id = session.get("member_id")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT date, day, status
        FROM attendance
        WHERE member_id = ?
        ORDER BY date DESC
    """, (member_id,))

    records = cursor.fetchall()
    conn.close()

    return render_template("member/attendance.html", records=records)
