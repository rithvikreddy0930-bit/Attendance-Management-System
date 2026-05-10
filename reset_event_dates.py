import sqlite3

DB_PATH = "database/attendance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("⚠️ Resetting event_dates table...")

# Delete all event-date mappings
cursor.execute("DELETE FROM event_dates")

# Reset auto-increment counter
cursor.execute("DELETE FROM sqlite_sequence WHERE name='event_dates'")

conn.commit()
conn.close()

print("✅ event_dates table cleared successfully.")
