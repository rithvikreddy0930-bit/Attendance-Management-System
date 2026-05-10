import sqlite3

DB_PATH = "database/attendance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("⚠️ Resetting database...")

# Clear tables
cursor.execute("DELETE FROM attendance")
cursor.execute("DELETE FROM members")

# Reset auto-increment counters
cursor.execute("DELETE FROM sqlite_sequence WHERE name='attendance'")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='members'")

conn.commit()
conn.close()

print("✅ Database cleared successfully.")
