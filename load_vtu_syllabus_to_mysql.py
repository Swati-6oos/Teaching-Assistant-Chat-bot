import pandas as pd
import mysql.connector
import re

# Load cleaned CSV
df = pd.read_csv("vtu_all_branches_syllabus_cleaned.csv")

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="your_username",  # CHANGE THIS
    password="your_password",  # CHANGE THIS
    database="vtu_syllabus"  # Ensure this DB exists
)
cursor = conn.cursor()

# Create tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS branches (
    branch_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_name VARCHAR(255) UNIQUE
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_id INT,
    course_code VARCHAR(50),
    course_name VARCHAR(255),
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS units (
    unit_id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT,
    unit_number VARCHAR(20),
    unit_title VARCHAR(255),
    unit_content TEXT,
    unit_hours VARCHAR(20),
    unit_chunk INT,
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS outcomes (
    outcome_id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT,
    outcome_number VARCHAR(20),
    outcome_description TEXT,
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS references (
    reference_id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT,
    reference_title VARCHAR(255),
    reference_author VARCHAR(255),
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
)
""")

# Insert branches
branch_ids = {}
for branch in df['branch'].dropna().unique():
    cursor.execute("INSERT IGNORE INTO branches (branch_name) VALUES (%s)", (branch,))
    conn.commit()
    cursor.execute("SELECT branch_id FROM branches WHERE branch_name=%s", (branch,))
    branch_ids[branch] = cursor.fetchone()[0]

# Insert courses, units, outcomes, references
for _, row in df.iterrows():
    branch_id = branch_ids.get(row['branch'])
    cursor.execute("""
        INSERT INTO courses (branch_id, course_code, course_name)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE course_id=course_id
    """, (branch_id, row['course_code'], row['course_name']))
    conn.commit()
    cursor.execute("""
        SELECT course_id FROM courses WHERE branch_id=%s AND course_code=%s AND course_name=%s
    """, (branch_id, row['course_code'], row['course_name']))
    course_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO units (course_id, unit_number, unit_title, unit_content, unit_hours, unit_chunk)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (course_id, row['unit_number'], row['unit_title'], row['unit_content'], row['unit_hours'], row.get('unit_chunk', 1)))
    conn.commit()

    if pd.notnull(row.get('outcome_number')) or pd.notnull(row.get('outcome_description')):
        cursor.execute("""
            INSERT INTO outcomes (course_id, outcome_number, outcome_description)
            VALUES (%s, %s, %s)
        """, (course_id, row['outcome_number'], row['outcome_description']))
        conn.commit()

    if pd.notnull(row.get('reference_title')) or pd.notnull(row.get('reference_author')):
        cursor.execute("""
            INSERT INTO references (course_id, reference_title, reference_author)
            VALUES (%s, %s, %s)
        """, (course_id, row['reference_title'], row['reference_author']))
        conn.commit()

cursor.close()
conn.close()
print("Data loaded into MySQL tables.")
