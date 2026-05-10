import sqlite3

conn = sqlite3.connect("database/attendance.db")
cursor = conn.cursor()

cursor.execute("SELECT id, name, email, role, roll_no FROM members")
rows = cursor.fetchall()

print("Members:")
for r in rows:
    print(r)

conn.close()