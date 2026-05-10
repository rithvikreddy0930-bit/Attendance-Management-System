# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# print("🔧 Creating unique index on members.roll_no...")

# cursor.execute("""
# CREATE UNIQUE INDEX IF NOT EXISTS idx_members_rollno
# ON members (roll_no);
# """)

# conn.commit()
# conn.close()

# print("✅ Unique index created successfully.")



# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# print("🔍 Checking for duplicate roll numbers...\n")

# cursor.execute("""
# SELECT roll_no, COUNT(*) as count
# FROM members
# GROUP BY roll_no
# HAVING count > 1;
# """)

# rows = cursor.fetchall()

# if not rows:
#     print("✅ No duplicate roll numbers found.")
# else:
#     print("❌ Duplicate roll numbers detected:\n")
#     for roll_no, count in rows:
#         print(f"Roll No: {roll_no} → {count} entries")

# conn.close()



# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# duplicate_rolls = [
#     "22ve1a0535",
#     "24ve1a0504"
# ]

# print("🔍 Showing duplicate member rows:\n")

# for roll in duplicate_rolls:
#     print(f"--- Roll No: {roll} ---")
#     cursor.execute("""
#         SELECT id, roll_no, name, role
#         FROM members
#         WHERE roll_no = ?
#     """, (roll,))
    
#     rows = cursor.fetchall()
#     for row in rows:
#         print(row)
#     print()

# conn.close()


# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# print("✏️ Fixing incorrect roll numbers...")

# # 🔁 CHANGE THESE TO REAL VALUES BEFORE RUNNING
# cursor.execute("""
# UPDATE members
# SET roll_no = '22ve1a0999'
# WHERE id = 30;
# """)

# cursor.execute("""
# UPDATE members
# SET roll_no = '24ve1a0998'
# WHERE id = 29;
# """)

# conn.commit()
# conn.close()

# print("✅ Roll numbers updated successfully.")



# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# print("🔍 Checking for duplicate roll numbers...\n")

# cursor.execute("""
# SELECT roll_no, COUNT(*) as count
# FROM members
# GROUP BY roll_no
# HAVING count > 1;
# """)

# rows = cursor.fetchall()

# if not rows:
#     print("✅ No duplicate roll numbers found.")
# else:
#     print("❌ Duplicate roll numbers detected:\n")
#     for roll_no, count in rows:
#         print(f"Roll No: {roll_no} → {count} entries")

# conn.close()



# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# print("🔒 Creating unique index on members.roll_no...")

# cursor.execute("""
# CREATE UNIQUE INDEX IF NOT EXISTS idx_members_rollno
# ON members (roll_no);
# """)

# conn.commit()
# conn.close()

# print("✅ Unique index created successfully.")


# import sqlite3

# DB_PATH = "database/attendance.db"

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# print("🔧 Fixing members table schema...")

# columns = [
#     ("phone", "TEXT"),
#     ("email", "TEXT"),
#     ("year", "TEXT"),
#     ("branch", "TEXT"),
#     ("section", "TEXT")
# ]

# for column_name, column_type in columns:
#     try:
#         cursor.execute(
#             f"ALTER TABLE members ADD COLUMN {column_name} {column_type}"
#         )
#         print(f"✅ Added '{column_name}' column")
#     except sqlite3.OperationalError:
#         print(f"ℹ️ '{column_name}' column already exists")

# conn.commit()
# conn.close()

# print("🎉 Members table schema fixed successfully.")



import sqlite3

DB_PATH = "database/attendance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("⚠️ Adding semester_id columns...")

# members
try:
    cursor.execute("ALTER TABLE members ADD COLUMN semester_id INTEGER")
    print("✅ semester_id added to members")
except sqlite3.OperationalError:
    print("ℹ️ semester_id already exists in members")

# attendance
try:
    cursor.execute("ALTER TABLE attendance ADD COLUMN semester_id INTEGER")
    print("✅ semester_id added to attendance")
except sqlite3.OperationalError:
    print("ℹ️ semester_id already exists in attendance")

# events
try:
    cursor.execute("ALTER TABLE events ADD COLUMN semester_id INTEGER")
    print("✅ semester_id added to events")
except sqlite3.OperationalError:
    print("ℹ️ semester_id already exists in events")

conn.commit()
conn.close()

print("✅ Semester column migration completed.")
