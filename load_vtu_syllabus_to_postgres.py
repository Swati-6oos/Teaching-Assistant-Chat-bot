import os
import sys
import pandas as pd
import psycopg2
from psycopg2 import sql

# Path to cleaned CSV
CSV_PATH = "vtu_all_branches_syllabus_cleaned.csv"

if not os.path.exists(CSV_PATH):
    print(f"Error: cleaned CSV not found at {CSV_PATH}. Run the cleaner first.")
    sys.exit(1)

# Load cleaned CSV
df = pd.read_csv(CSV_PATH)

# --- Configure these connection values before running ---
# Prefer environment variables; fall back to inline values.
DB_CONFIG = dict(
    host=os.getenv('PGHOST', 'localhost'),
    port=int(os.getenv('PGPORT', 5432)),
    user=os.getenv('PGUSER', 'your_pg_username'),  # CHANGE THIS or set PGUSER
    password=os.getenv('PGPASSWORD', 'your_pg_password'),  # CHANGE THIS or set PGPASSWORD
    dbname=os.getenv('PGDATABASE', 'vtu_syllabus')  # Ensure this DB exists or set PGDATABASE
)


def check_db_config(cfg, prompt_on_placeholder=True):
    """Validate DB_CONFIG. If placeholders remain and prompting is allowed,
    ask the user for credentials interactively and update cfg in-place.
    """
    import getpass
    placeholders = ['your_pg_username', 'your_pg_password']
    user_is_placeholder = cfg.get('user') in placeholders
    pwd_is_placeholder = cfg.get('password') in placeholders

    if user_is_placeholder or pwd_is_placeholder:
        if not prompt_on_placeholder:
            print("Error: DB credentials are still placeholders. Set PGUSER/PGPASSWORD or edit DB_CONFIG.")
            print("Current DB_CONFIG:", {k: (v if k != 'password' else '***') for k, v in cfg.items()})
            sys.exit(1)

        # Interactive prompt: ask user to enter credentials
        print("DB credentials appear to be placeholders. Please enter DB connection details.")
        try:
            u = input(f"Postgres user [{cfg.get('user')}]: ") or cfg.get('user')
            p = getpass.getpass("Postgres password: ")
        except Exception:
            print("Interactive input not available. Set PGUSER/PGPASSWORD environment variables or edit DB_CONFIG in the script.")
            sys.exit(1)

        if u in placeholders or p == '':
            print("Invalid credentials provided.")
            sys.exit(1)

        cfg['user'] = u
        cfg['password'] = p

def create_tables(cur):
    # branches with unique constraint on branch_name
    cur.execute("""
    CREATE TABLE IF NOT EXISTS branches (
        branch_id SERIAL PRIMARY KEY,
        branch_name VARCHAR(255) UNIQUE
    );
    """)

    # courses: unique per (branch_id, course_code)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        course_id SERIAL PRIMARY KEY,
        branch_id INTEGER REFERENCES branches(branch_id),
        course_code VARCHAR(50),
        course_name VARCHAR(255),
        UNIQUE(branch_id, course_code)
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS units (
        unit_id SERIAL PRIMARY KEY,
        course_id INTEGER REFERENCES courses(course_id),
        unit_number VARCHAR(20),
        unit_title VARCHAR(255),
        unit_content TEXT,
        unit_hours VARCHAR(20),
        unit_chunk INTEGER
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS outcomes (
        outcome_id SERIAL PRIMARY KEY,
        course_id INTEGER REFERENCES courses(course_id),
        outcome_number VARCHAR(20),
        outcome_description TEXT
    );
    """)

    # Avoid using reserved word `references` as table name
    cur.execute("""
    CREATE TABLE IF NOT EXISTS course_references (
        reference_id SERIAL PRIMARY KEY,
        course_id INTEGER REFERENCES courses(course_id),
        reference_title VARCHAR(255),
        reference_author VARCHAR(255)
    );
    """)


def main():
    try:
        check_db_config(DB_CONFIG)
        conn = psycopg2.connect(**DB_CONFIG)
    except Exception as e:
        print("Could not connect to PostgreSQL. Check DB settings in the script.")
        print(e)
        sys.exit(1)

    cur = conn.cursor()
    create_tables(cur)
    conn.commit()

    # Insert branches (build a map of branch_name -> id)
    branch_ids = {}
    for branch in df['branch'].dropna().unique():
        cur.execute(
            "INSERT INTO branches (branch_name) VALUES (%s) ON CONFLICT (branch_name) DO NOTHING",
            (branch,)
        )
        conn.commit()
        cur.execute("SELECT branch_id FROM branches WHERE branch_name=%s", (branch,))
        res = cur.fetchone()
        if res is None:
            print(f"Failed to obtain branch_id for branch={branch}")
            conn.close()
            sys.exit(1)
        branch_ids[branch] = res[0]

    # Insert courses, units, outcomes, references
    for idx, row in df.iterrows():
        branch_name = row.get('branch')
        if pd.isna(branch_name):
            continue
        branch_id = branch_ids.get(branch_name)
        if branch_id is None:
            print(f"Warning: branch id not found for '{branch_name}', skipping row")
            continue
        try:
            # Upsert course using unique constraint (branch_id, course_code)
            cur.execute(
                """
                INSERT INTO courses (branch_id, course_code, course_name)
                VALUES (%s, %s, %s)
                ON CONFLICT (branch_id, course_code) DO UPDATE SET course_name = EXCLUDED.course_name
                """,
                (branch_id, row.get('course_code'), row.get('course_name'))
            )
            conn.commit()

            cur.execute(
                "SELECT course_id FROM courses WHERE branch_id=%s AND course_code=%s",
                (branch_id, row.get('course_code'))
            )
            res = cur.fetchone()
            if res is None:
                print(f"Failed to obtain course_id for {row.get('course_code')} in branch {branch_name} (row {idx})")
                conn.rollback()
                continue
            course_id = res[0]

            cur.execute(
                """
                INSERT INTO units (course_id, unit_number, unit_title, unit_content, unit_hours, unit_chunk)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    course_id,
                    row.get('unit_number'),
                    row.get('unit_title'),
                    row.get('unit_content'),
                    row.get('unit_hours'),
                    row.get('unit_chunk', 1)
                )
            )
            conn.commit()

            if pd.notnull(row.get('outcome_number')) or pd.notnull(row.get('outcome_description')):
                cur.execute(
                    """
                    INSERT INTO outcomes (course_id, outcome_number, outcome_description)
                    VALUES (%s, %s, %s)
                    """,
                    (course_id, row.get('outcome_number'), row.get('outcome_description'))
                )
                conn.commit()

            if pd.notnull(row.get('reference_title')) or pd.notnull(row.get('reference_author')):
                cur.execute(
                    """
                    INSERT INTO course_references (course_id, reference_title, reference_author)
                    VALUES (%s, %s, %s)
                    """,
                    (course_id, row.get('reference_title'), row.get('reference_author'))
                )
                conn.commit()

        except Exception as e:
            print(f"Error processing row {idx} (course_code={row.get('course_code')}, branch={branch_name}):")
            print(e)
            conn.rollback()
            # continue with next row
            continue

    cur.close()
    conn.close()
    print("Data loaded into PostgreSQL tables.")


if __name__ == '__main__':
    main()
