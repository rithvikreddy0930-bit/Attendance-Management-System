import sqlite3

DB_PATH = "database/attendance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("⚠️ Recreating event_dates table...")

# Drop existing table
cursor.execute("DROP TABLE IF EXISTS event_dates")

# Create corrected table
cursor.execute("""
CREATE TABLE event_dates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    event_date TEXT NOT NULL,
    FOREIGN KEY (event_id) REFERENCES events(id),
    UNIQUE(event_id, event_date)
)
""")

conn.commit()
conn.close()

print("✅ event_dates table recreated successfully.")
