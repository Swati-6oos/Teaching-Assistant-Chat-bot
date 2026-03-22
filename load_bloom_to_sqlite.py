"""
Load Enhanced Syllabus with Bloom's Taxonomy to SQLite Database
"""

import os
import sys
import sqlite3
import pandas as pd
from bloom_taxonomy import generate_bloom_syllabus_enhancement

CSV_PATH = "vtu_all_branches_syllabus_cleaned.csv"
DB_PATH = "vtu_syllabus_bloom.db"

if not os.path.exists(CSV_PATH):
    print(f"Error: {CSV_PATH} not found. Run clean_vtu_syllabus.py first.")
    sys.exit(1)

df = pd.read_csv(CSV_PATH)
df = df.fillna('').copy()

# Enhance with Bloom's Taxonomy
print("Enhancing syllabus with Bloom's Taxonomy...")
df = generate_bloom_syllabus_enhancement(df)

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
        unit_chunk INTEGER,
        bloom_level INTEGER,
        bloom_name TEXT,
        bloom_confidence REAL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS outcomes (
        outcome_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        outcome_number TEXT,
        outcome_description TEXT,
        bloom_level INTEGER,
        bloom_name TEXT,
        bloom_confidence REAL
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
        if r:
            branch_ids[branch] = r[0]

    # Insert rows with Bloom's data
    for idx, row in df.iterrows():
        branch_name = row.get('branch')
        if pd.isna(branch_name) or branch_name == '':
            continue
        branch_id = branch_ids.get(branch_name)
        if not branch_id:
            continue

        try:
            course_code = row.get('course_code')
            course_name = row.get('course_name')
            cur.execute(
                "INSERT OR IGNORE INTO courses (branch_id, course_code, course_name) VALUES (?, ?, ?)",
                (branch_id, course_code, course_name)
            )
            conn.commit()

            cur.execute("SELECT course_id FROM courses WHERE branch_id = ? AND course_code = ?", 
                       (branch_id, course_code))
            r = cur.fetchone()
            if not r:
                continue
            course_id = r[0]

            cur.execute(
                """INSERT INTO units 
                (course_id, unit_number, unit_title, unit_content, unit_hours, unit_chunk, bloom_level, bloom_name, bloom_confidence) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    course_id,
                    row.get('unit_number'),
                    row.get('unit_title'),
                    row.get('unit_content'),
                    row.get('unit_hours'),
                    int(row.get('unit_chunk') or 1),
                    int(row.get('bloom_level', 1)),
                    row.get('bloom_name', 'Remember'),
                    float(row.get('bloom_confidence', 0.0))
                )
            )
            conn.commit()

            if pd.notnull(row.get('outcome_number')) or pd.notnull(row.get('outcome_description')):
                cur.execute(
                    """INSERT INTO outcomes 
                    (course_id, outcome_number, outcome_description, bloom_level, bloom_name, bloom_confidence) 
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        course_id,
                        row.get('outcome_number'),
                        row.get('outcome_description'),
                        int(row.get('bloom_level', 1)),
                        row.get('bloom_name', 'Remember'),
                        float(row.get('bloom_confidence', 0.0))
                    )
                )
                conn.commit()

            if pd.notnull(row.get('reference_title')) or pd.notnull(row.get('reference_author')):
                cur.execute(
                    "INSERT INTO course_references (course_id, reference_title, reference_author) VALUES (?, ?, ?)",
                    (course_id, row.get('reference_title'), row.get('reference_author'))
                )
                conn.commit()

        except Exception as e:
            print(f"Error processing row {idx}: {e}")
            conn.rollback()
            continue

    cur.close()
    conn.close()
    print(f"Data with Bloom's Taxonomy loaded into SQLite DB '{DB_PATH}'")
    
    # Print statistics
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM branches")
    print(f"  Branches: {cur.fetchone()[0]}")
    cur.execute("SELECT COUNT(*) FROM courses")
    print(f"  Courses: {cur.fetchone()[0]}")
    cur.execute("SELECT COUNT(*) FROM units")
    print(f"  Units: {cur.fetchone()[0]}")
    cur.execute("SELECT COUNT(*) FROM outcomes")
    print(f"  Outcomes: {cur.fetchone()[0]}")
    conn.close()

if __name__ == '__main__':
    main()
