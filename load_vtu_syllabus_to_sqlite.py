import os
import sys
import sqlite3
import pandas as pd

# Lightweight SQLite loader for the cleaned CSV
CSV_PATH = "vtu_all_branches_syllabus_cleaned.csv"
DB_PATH = "vtu_syllabus.db"

if not os.path.exists(CSV_PATH):
    print(f"Error: cleaned CSV not found at {CSV_PATH}. Run the cleaner first.")
    sys.exit(1)

df = pd.read_csv(CSV_PATH)

def create_tables(cur):
    cur.execute("""
    CREATE TABLE IF NOT EXISTS branches (
        branch_id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch_name TEXT UNIQUE
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        course_id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch_id INTEGER,
        course_code TEXT,
        course_name TEXT,
        UNIQUE(branch_id, course_code)
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS units (
        unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        unit_number TEXT,
        unit_title TEXT,
        unit_content TEXT,
        unit_hours TEXT,
        unit_chunk INTEGER
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS outcomes (
        outcome_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        outcome_number TEXT,
        outcome_description TEXT
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS course_references (
        reference_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        reference_title TEXT,
        reference_author TEXT
    );
    """)

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    create_tables(cur)
    conn.commit()

    # Insert branches
    branch_ids = {}
    for branch in df['branch'].dropna().unique():
        cur.execute("INSERT OR IGNORE INTO branches (branch_name) VALUES (?)", (branch,))
        conn.commit()
        cur.execute("SELECT branch_id FROM branches WHERE branch_name = ?", (branch,))
        r = cur.fetchone()
        if r is None:
            print(f"Failed to obtain branch_id for {branch}")
            conn.close()
            sys.exit(1)
        branch_ids[branch] = r[0]

    # Insert rows
    for idx, row in df.iterrows():
        branch_name = row.get('branch')
        if pd.isna(branch_name):
            continue
        branch_id = branch_ids.get(branch_name)
        if branch_id is None:
            print(f"Warning: branch id not found for '{branch_name}', skipping row {idx}")
            continue

        try:
            course_code = row.get('course_code')
            course_name = row.get('course_name')
            # Insert course (ignore if exists)
            cur.execute(
                "INSERT OR IGNORE INTO courses (branch_id, course_code, course_name) VALUES (?, ?, ?)",
                (branch_id, course_code, course_name)
            )
            conn.commit()

            cur.execute("SELECT course_id FROM courses WHERE branch_id = ? AND course_code = ?", (branch_id, course_code))
            r = cur.fetchone()
            if r is None:
                print(f"Failed to obtain course_id for {course_code} (row {idx})")
                conn.rollback()
                continue
            course_id = r[0]

            cur.execute(
                "INSERT INTO units (course_id, unit_number, unit_title, unit_content, unit_hours, unit_chunk) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    course_id,
                    row.get('unit_number'),
                    row.get('unit_title'),
                    row.get('unit_content'),
                    row.get('unit_hours'),
                    int(row.get('unit_chunk') or 1)
                )
            )
            conn.commit()

            if pd.notnull(row.get('outcome_number')) or pd.notnull(row.get('outcome_description')):
                cur.execute(
                    "INSERT INTO outcomes (course_id, outcome_number, outcome_description) VALUES (?, ?, ?)",
                    (course_id, row.get('outcome_number'), row.get('outcome_description'))
                )
                conn.commit()

            if pd.notnull(row.get('reference_title')) or pd.notnull(row.get('reference_author')):
                cur.execute(
                    "INSERT INTO course_references (course_id, reference_title, reference_author) VALUES (?, ?, ?)",
                    (course_id, row.get('reference_title'), row.get('reference_author'))
                )
                conn.commit()

        except Exception as e:
            print(f"Error processing row {idx}:", e)
            conn.rollback()
            continue

    cur.close()
    conn.close()
    print(f"Data loaded into SQLite DB '{DB_PATH}'")


if __name__ == '__main__':
    main()
