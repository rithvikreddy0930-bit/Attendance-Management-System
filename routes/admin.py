import re
from datetime import date, datetime

from flask import jsonify
from models.attendance_model import get_attendance_for_member

from flask import render_template, redirect, url_for
from utils.semester_helper import set_active_semester


from flask import (
    Blueprint,
    session,
    redirect,
    render_template,
    request,
    jsonify,
    flash
)

from models.db import get_db

from models.member_model import (
    add_member,
    delete_member,
    get_members_with_serial,
    get_all_members,
    update_member
)

from models.attendance_model import (
    mark_attendance,
    attendance_exists_for_date,

    # Percentage
    get_attendance_percentage,

    # Attendance records
    get_attendance_for_date,
    get_latest_attendance_date,
    get_all_attendance_dates
)

from models.event_model import (
    get_all_events,
    create_event
)


from openpyxl import Workbook
from flask import send_file
from io import BytesIO


from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors




admin_bp = Blueprint("admin", __name__)


# --------------------------------------------------
# Auth Guard
# --------------------------------------------------
def admin_required():
    return session.get("admin_logged_in")


# --------------------------------------------------
# Dashboard
# --------------------------------------------------
@admin_bp.route("/admin")
def admin_dashboard():
    if not admin_required():
        return redirect("/login")

    return render_template("admin/dashboard.html")


# --------------------------------------------------
# Members Management
# --------------------------------------------------
# --------------------------------------------------
# Members Management
# --------------------------------------------------
# ======================= ADDED IMPORTS =======================
from flask import session
import sqlite3
# ============================================================


# --------------------------------------------------
# Members Management
# --------------------------------------------------
# --------------------------------------------------
# Members Management
# --------------------------------------------------
@admin_bp.route("/admin/members")
def view_members():
    if not admin_required():
        return redirect("/login")

    # ======================= ADDED CODE =======================
    active_semester_id = session.get("active_semester_id")
    if active_semester_id:
        conn = sqlite3.connect("database/attendance.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, roll_no, name, role, phone, email, year, branch, section
            FROM members
            WHERE semester_id = ?
            ORDER BY id ASC
        """, (active_semester_id,))
        members = cursor.fetchall()
        conn.close()
    # =========================================================

    members = get_members_with_serial()
    return render_template("admin/members.html", members=members)


@admin_bp.route("/admin/members/add", methods=["GET", "POST"])
def add_member_route():
    if not admin_required():
        return redirect("/login")

    if request.method == "POST":
        roll_no = request.form["roll_no"].strip()
        name = request.form["name"].strip()
        role = request.form["role"].strip()

        # Normalize optional fields
        phone = (request.form.get("phone") or "").strip()
        email = (request.form.get("email") or "").strip()

        # ✅ NEW — academic fields (REQUIRED FIX)
        year = request.form.get("year")
        branch = request.form.get("branch")
        section = request.form.get("section")

        success, error = add_member(
            roll_no,
            name,
            role,
            phone,
            email,
            year,
            branch,
            section
        )

        # ======================= ADDED CODE =======================
        if success:
            active_semester_id = session.get("active_semester_id")
            if active_semester_id:
                conn = sqlite3.connect("database/attendance.db")
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE members
                    SET semester_id = ?
                    WHERE id = (SELECT MAX(id) FROM members)
                """, (active_semester_id,))
                conn.commit()
                conn.close()
        # =========================================================

        if not success:
            return render_template(
                "admin/add_member.html",
                error=error,
                form=request.form
            )

        return redirect("/admin/members")

    return render_template("admin/add_member.html")




# --------------------------------------------------
# Edit Member (PAGE BASED)
# --------------------------------------------------
@admin_bp.route("/admin/members/edit/<int:member_id>", methods=["GET", "POST"])
def edit_member_page(member_id):
    if not admin_required():
        return redirect("/login")

    conn = get_db()
    cursor = conn.cursor()

    # Fetch member
    cursor.execute("""
        SELECT id, roll_no, name, role, phone, email, year, branch, section
        FROM members
        WHERE id = ?
    """, (member_id,))
    member = cursor.fetchone()

    if not member:
        conn.close()
        flash("Member not found", "error")
        return redirect("/admin/members")

    if request.method == "POST":
        name = request.form["name"].strip()
        role = request.form["role"].strip()
        year = request.form.get("year")
        branch = request.form.get("branch")
        section = request.form.get("section", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        # ---- PHONE VALIDATION ----
        if phone:
            phone = re.sub(r"\D", "", phone)
            if len(phone) != 10:
                flash("Phone number must be 10 digits", "error")
                conn.close()
                return render_template("admin/edit_member.html", member=member)

        # ---- EMAIL VALIDATION ----
        if email and not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Invalid email address", "error")
            conn.close()
            return render_template("admin/edit_member.html", member=member)

        success, error = update_member(
            member_id,
            member[1],   # roll_no (READ-ONLY)
            name,
            role,
            phone,
            email,
            year,
            branch,
            section
        )

        conn.close()

        if not success:
            flash(error, "error")
            return render_template("admin/edit_member.html", member=member)

        flash("Member updated successfully", "success")
        return redirect("/admin/members")

    conn.close()
    return render_template("admin/edit_member.html", member=member)



# --------------------------------------------------
# INLINE EDIT (AJAX UPDATE)
# --------------------------------------------------
@admin_bp.route("/admin/members/update/<int:member_id>", methods=["POST"])
def update_member_ajax(member_id):
    if not admin_required():
        return jsonify({"success": False}), 401

    data = request.get_json() or {}

    # ---- PHONE SANITIZATION ----
    raw_phone = (data.get("phone") or "").strip()

    if raw_phone in ("", "-", "None"):
        phone = None
    else:
        phone = re.sub(r"\D", "", raw_phone)
        if len(phone) != 10:
            return jsonify({
                "success": False,
                "error": "Phone number must contain exactly 10 digits"
            }), 400

    email = (data.get("email") or "").strip() or None

    # 🔧 FIX 4 — UPDATED FUNCTION CALL (NO LOGIC CHANGE)
    success, error = update_member(
        member_id,
        data.get("roll_no"),
        data.get("name"),
        data.get("role"),
        phone,
        email,
        None,   # year
        None,   # branch
        None    # section
    )

    if not success:
        return jsonify({
            "success": False,
            "error": error
        }), 400

    return jsonify({"success": True})


    # ---- EMAIL VALIDATION ----
    email = (data.get("email") or "").strip()
    if email in ("", "-", "None"):
        email = None
    elif not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({
            "success": False,
            "error": "Invalid email address"
        }), 400

    # ---- UPDATE DB (WITH DUPLICATE ROLL NO HANDLING) ----
    success, error = update_member(
        member_id,
        data.get("roll_no"),
        data.get("name"),
        data.get("role"),
        phone,
        email
    )

    if not success:
        return jsonify({
            "success": False,
            "error": error
        }), 400

    return jsonify({"success": True})




# --------------------------------------------------
# DELETE MEMBER
# --------------------------------------------------
@admin_bp.route("/admin/members/delete/<int:member_id>")
def delete_member_route(member_id):
    if not admin_required():
        return redirect("/login")

    delete_member(member_id)
    return redirect("/admin/members")


# --------------------------------------------------
# Attendance Marking
# --------------------------------------------------
@admin_bp.route("/admin/attendance", methods=["GET", "POST"])
def open_attendance():
    if not admin_required():
        return redirect("/login")

    members = get_all_members()

    if request.method == "POST":
        today = date.today().isoformat()

        if attendance_exists_for_date(today):
            flash(f"Attendance already marked for {today}", "attendance_error")
            return redirect("/admin")

        present_ids = request.form.getlist("present_ids")
        current_time = datetime.now().strftime("%H:%M:%S")
        day_name = date.today().strftime("%A")

        for member in members:
            member_id = member[0]
            status = 1 if str(member_id) in present_ids else 0
            mark_attendance(member_id, today, current_time, day_name, status)

        flash("Attendance marked successfully", "attendance_success")
        return redirect("/admin")

    return render_template("admin/open_attendance.html", members=members)


# --------------------------------------------------
# Attendance Records
# --------------------------------------------------
@admin_bp.route("/admin/attendance/records")
def attendance_records():
    if not admin_required():
        return redirect("/login")

    selected_date = request.args.get("date")
    if not selected_date:
        selected_date = get_latest_attendance_date()

    attendance_data, event_name = (
        get_attendance_for_date(selected_date)
        if selected_date else (None, None)
    )

    return render_template(
        "admin/attendance_records.html",
        attendance_data=attendance_data,
        selected_date=selected_date,
        event_name=event_name
    )


# --------------------------------------------------
# Attendance Dates API
# --------------------------------------------------
@admin_bp.route("/admin/api/attendance/dates")
def attendance_dates_api():
    if not admin_required():
        return redirect("/login")

    dates = get_all_attendance_dates()
    return jsonify({"dates": dates})


# --------------------------------------------------
# Attendance Percentage
# --------------------------------------------------
@admin_bp.route("/admin/attendance/percentage")
def attendance_percentage():
    if not admin_required():
        return redirect("/login")

    data = get_attendance_percentage()
    return render_template("admin/attendance_percentage.html", data=data)


# --------------------------------------------------
# Event Management
# --------------------------------------------------
@admin_bp.route("/admin/events")
def manage_events():
    if not admin_required():
        return redirect("/login")

    status = request.args.get("status")
    query = request.args.get("q", "").strip()

    events = get_all_events(status_filter=status)

    # 🔍 Search by event name (DICT FIX)
    if query:
        events = [
            e for e in events
            if query.lower() in e["name"].lower()
        ]

    return render_template(
        "admin/events.html",
        events=events,
        selected_status=status
    )




@admin_bp.route("/admin/events/update", methods=["POST"])
def update_event():
    if not admin_required():
        return redirect("/login")

    # ✅ FORCE correct type
    event_id = int(request.form["event_id"])
    name = request.form["name"]
    start_date = request.form["start_date"]
    end_date = request.form["end_date"]
    description = request.form.get("description", "")

    conn = get_db()
    cursor = conn.cursor()

    try:
        # ===============================
        # 1️⃣ Update main event record
        # ===============================
        cursor.execute("""
            UPDATE events
            SET name = ?, start_date = ?, end_date = ?, description = ?
            WHERE id = ?
        """, (name, start_date, end_date, description, event_id))

        # ===============================
        # 2️⃣ Remove ALL old date mappings
        # ===============================
        cursor.execute(
            "DELETE FROM event_dates WHERE event_id = ?",
            (event_id,)
        )

        # ===============================
        # 3️⃣ Rebuild date range correctly
        # ===============================
        from datetime import datetime, timedelta

        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        current = start
        while current <= end:
            cursor.execute("""
                INSERT INTO event_dates (event_id, event_date)
                VALUES (?, ?)
            """, (event_id, current.strftime("%Y-%m-%d")))

            current += timedelta(days=1)

        conn.commit()

    except Exception as e:
        conn.rollback()
        raise e

    finally:
        conn.close()

    return redirect("/admin/events")



@admin_bp.route("/admin/events/create", methods=["GET", "POST"])
def create_event_route():
    if not admin_required():
        return redirect("/login")

    if request.method == "POST":
        name = request.form["name"]
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]
        description = request.form.get("description", "")

        create_event(name, start_date, end_date, description)
        return redirect("/admin/events")

    return render_template("admin/create_event.html")


@admin_bp.route("/admin/api/events/calendar")
def calendar_events_api():
    if not admin_required():
        return redirect("/login")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT event_dates.event_date, events.name
        FROM event_dates
        JOIN events ON event_dates.event_id = events.id
    """)

    data = cursor.fetchall()
    conn.close()

    events = {}
    for date, name in data:
        events.setdefault(date, []).append(name)

    return jsonify(events)



@admin_bp.route("/admin/attendance/download/excel")
def download_attendance_excel():
    if not admin_required():
        return redirect("/login")

    attendance_date = request.args.get("date")
    if not attendance_date:
        return redirect("/admin/attendance/records")

    from models.attendance_model import get_attendance_report_data
    data = get_attendance_report_data(attendance_date)

    wb = Workbook()
    ws = wb.active
    ws.title = attendance_date

    # Header row
    headers = ["S.No", "Roll No", "Name", "Year", "Branch", "Section", "Status"]
    ws.append(headers)

    for idx, row in enumerate(data, start=1):
        ws.append([
            idx,
            row[0],  # roll no
            row[1],  # name
            row[2],  # year
            row[3],  # branch
            row[4],  # section
            "Present" if row[5] == 1 else "Absent"
        ])

    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    filename = f"CI_Attendance_{attendance_date}.xlsx"
    return send_file(
        file_stream,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )




@admin_bp.route("/admin/attendance/download/pdf")
def download_attendance_pdf():
    if not admin_required():
        return redirect("/login")

    attendance_date = request.args.get("date")
    if not attendance_date:
        return redirect("/admin/attendance/records")

    from models.attendance_model import get_attendance_report_data
    data = get_attendance_report_data(attendance_date)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        f"<b>CI Attendance Record</b><br/>Date: {attendance_date}",
        styles["Title"]
    ))

    table_data = [
        ["S.No", "Roll No", "Name", "Year", "Branch", "Section", "Status"]
    ]

    for idx, row in enumerate(data, start=1):
        table_data.append([
            idx,
            row[0],
            row[1],
            row[2],
            row[3],
            row[4],
            "Present" if row[5] == 1 else "Absent"
        ])

    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    filename = f"CI_Attendance_{attendance_date}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename)



@admin_bp.route("/admin/members/<int:member_id>/attendance")
def member_attendance_api(member_id):
    if not admin_required():
        return jsonify({"error": "Unauthorized"}), 401

    data = get_attendance_for_member(member_id)
    return jsonify(data)



@admin_bp.route("/academic-control")
def academic_control():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, academic_year, semester_number, is_active
        FROM semesters
        ORDER BY created_at DESC
    """)
    semesters = cursor.fetchall()

    conn.close()

    return render_template(
        "admin/academic_control.html",
        semesters=semesters
    )

@admin_bp.route("/switch-semester/<semester_id>")
def switch_semester(semester_id):
    if semester_id == "current":
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM semesters WHERE is_active = 1 LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        if row:
            set_active_semester(row[0])
    else:
        set_active_semester(int(semester_id))

    return redirect(url_for("admin.admin_dashboard"))

@admin_bp.route("/start-new-semester")
def start_new_semester():
    conn = get_db()
    cursor = conn.cursor()

    # Get current semester
    cursor.execute("""
        SELECT academic_year, semester_number
        FROM semesters
        WHERE is_active = 1
        LIMIT 1
    """)
    current = cursor.fetchone()

    if current:
        academic_year, sem_no = current

        if sem_no == 1:
            new_year = academic_year
            new_sem = 2
        else:
            start_year = int(academic_year.split("–")[0]) + 1
            end_year = start_year + 1
            new_year = f"{start_year}–{end_year}"
            new_sem = 1

        cursor.execute("UPDATE semesters SET is_active = 0")

        cursor.execute("""
            INSERT INTO semesters (academic_year, semester_number, is_active)
            VALUES (?, ?, 1)
        """, (new_year, new_sem))

    conn.commit()
    conn.close()

    return redirect(url_for("admin.academic_control"))
