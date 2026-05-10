import sqlite3

DB_PATH = "database/attendance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("🔧 Fixing members table schema...")

# Add phone column if not exists
try:
    cursor.execute("ALTER TABLE members ADD COLUMN phone TEXT")
    print("✅ Added 'phone' column")
except sqlite3.OperationalError as e:
    print("ℹ️ 'phone' column already exists")

# Add email column if not exists
try:
    cursor.execute("ALTER TABLE members ADD COLUMN email TEXT")
    print("✅ Added 'email' column")
except sqlite3.OperationalError as e:
    print("ℹ️ 'email' column already exists")

conn.commit()
conn.close()

print("🎉 Members table schema fixed successfully.")
