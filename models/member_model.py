import sqlite3

# ======================= ADDED IMPORT =======================
from flask import session
# ===========================================================

DB_PATH = "database/attendance.db"


# 🔹 1️⃣ For members table (WITH S.No)
def get_members_with_serial():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    if semester_id:
        cursor.execute("""
            SELECT id, roll_no, name, role, phone, email, year, branch, section
            FROM members
            WHERE semester_id = ?
            ORDER BY roll_no
        """, (semester_id,))
    else:
        cursor.execute("""
            SELECT id, roll_no, name, role, phone, email, year, branch, section
            FROM members
            ORDER BY roll_no
        """)

    rows = cursor.fetchall()
    conn.close()

    members = []

    for idx, (member_id, roll_no, name, role, phone, email, year, branch, section) in enumerate(rows, start=1):
        members.append((
            idx,
            member_id,
            roll_no,
            name,
            role,
            phone,
            email,
            year,
            branch,
            section
        ))

    return members


# 🔹 2️⃣ For attendance marking
def get_all_members():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    if semester_id:
        cursor.execute("""
            SELECT id, roll_no, name
            FROM members
            WHERE semester_id = ?
            ORDER BY roll_no
        """, (semester_id,))
    else:
        cursor.execute("""
            SELECT id, roll_no, name
            FROM members
            ORDER BY roll_no
        """)

    members = cursor.fetchall()
    conn.close()
    return members
    # (id, roll_no, name)


def add_member(roll_no, name, role, phone, email, year, branch, section):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ======================= ADDED CODE =======================
    semester_id = session.get("active_semester_id")
    # =========================================================

    try:
        cursor.execute("""
            INSERT INTO members (
                roll_no, name, role, phone, email,
                year, branch, section, semester_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            roll_no,
            name,
            role,
            phone,
            email,
            year,
            branch,
            section,
            semester_id
        ))

        conn.commit()
        return True, None

    except sqlite3.IntegrityError:
        return False, "Roll number already exists"

    finally:
        conn.close()


def delete_member(member_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()


def get_member_by_id(member_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, roll_no, name, role, phone, email, year, branch, section
        FROM members
        WHERE id = ?
    """, (member_id,))

    member = cursor.fetchone()
    conn.close()
    return member


def update_member(member_id, roll_no, name, role, phone, email, year, branch, section):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE members
            SET
                roll_no = ?,
                name = ?,
                role = ?,
                phone = ?,
                email = ?,
                year = ?,
                branch = ?,
                section = ?
            WHERE id = ?
        """, (
            roll_no,
            name,
            role,
            phone,
            email,
            year,
            branch,
            section,
            member_id
        ))

        conn.commit()
        return True, None

    except sqlite3.IntegrityError:
        return False, "Roll number already exists"

    finally:
        conn.close()
