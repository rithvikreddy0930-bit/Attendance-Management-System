import sqlite3

conn = sqlite3.connect("database/attendance.db")
cursor = conn.cursor()

admins = [
    ("President", "president@cie.com", "admin123"),
    ("Vice President", "vp@cie.com", "admin123"),
    ("Secretary", "secretary@cie.com", "admin123")
]

cursor.executemany(
    "INSERT OR IGNORE INTO admins (name, email, password) VALUES (?, ?, ?)",
    admins
)

conn.commit()
conn.close()

print("Admins added successfully")
