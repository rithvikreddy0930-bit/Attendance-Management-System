import sqlite3

conn = sqlite3.connect("database/attendance.db")
cursor = conn.cursor()

# Add phone column
try:
    cursor.execute("ALTER TABLE members ADD COLUMN phone TEXT;")
    conn.commit()
    print("✅ phone column added successfully")
except Exception as e:
    print("⚠️ phone column already exists or error:", e)

# Add email column
try:
    cursor.execute("ALTER TABLE members ADD COLUMN email TEXT;")
    conn.commit()
    print("✅ email column added successfully")
except Exception as e:
    print("⚠️ email column already exists or error:", e)

conn.close()
