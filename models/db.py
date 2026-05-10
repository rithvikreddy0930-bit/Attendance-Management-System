import sqlite3

DB_PATH = "database/attendance.db"

def get_db():
    return sqlite3.connect(DB_PATH)

def create_tables():
    conn = get_db()
    cursor = conn.cursor()

    # Members table (NO EMAIL)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT,
        name TEXT,
        role TEXT
    )
    """)

    # Attendance table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER,
        date TEXT,
        time TEXT,
        day TEXT,
        status INTEGER,
        FOREIGN KEY (member_id) REFERENCES members(id)
    )
    """)

    # Admins table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)



        # Events table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        description TEXT
    )
    """)

    # Event dates mapping
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS event_dates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id INTEGER NOT NULL,
        event_date TEXT NOT NULL,
        FOREIGN KEY (event_id) REFERENCES events(id),
        UNIQUE(event_date)
    )
    """)

    # ==================================================
    # ============== ADDED CODE ONLY ===================
    # ==================================================

    # Semesters table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS semesters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        academic_year TEXT NOT NULL,
        semester_number INTEGER NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
