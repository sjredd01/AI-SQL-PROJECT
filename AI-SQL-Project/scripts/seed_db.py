"""Seed script: creates `pythonsqlite.db` from schema and inserts sample rows.

Run from project root (with venv activated):

    python scripts/seed_db.py

"""
import sqlite3
import os
import sys
import re
import argparse
import random
from datetime import datetime, timedelta

# Ensure project root is importable when running this script from scripts/
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from schema import SCHEMA_SQL

# Place the DB in the project root
DB_PATH = os.path.join(PROJECT_ROOT, "pythonsqlite.db")


def apply_schema(conn: sqlite3.Connection, schema_sql: str) -> None:
    cur = conn.cursor()
    # Convert common MySQL-specific tokens to SQLite-compatible equivalents
    sqlite_sql = convert_schema_to_sqlite(schema_sql)
    cur.executescript(sqlite_sql)
    conn.commit()


def convert_schema_to_sqlite(schema_sql: str) -> str:
    s = schema_sql
    # Remove MySQL-style backticks -> use double quotes (optional)
    s = s.replace('`', '"')
    # Replace BIGINT UNSIGNED AUTO_INCREMENT primary keys with INTEGER PRIMARY KEY AUTOINCREMENT
    s = s.replace('BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
    s = s.replace('BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,', 'INTEGER PRIMARY KEY AUTOINCREMENT,')
    # Generic replacements
    s = s.replace('AUTO_INCREMENT', 'AUTOINCREMENT')
    s = s.replace('BIGINT UNSIGNED', 'INTEGER')
    s = s.replace('BIGINT', 'INTEGER')
    s = s.replace('BOOLEAN', 'INTEGER')
    s = s.replace('DATETIME', 'TEXT')
    s = s.replace('DATE', 'TEXT')
    # ENUMs -> TEXT (simple conversion)
    s = re.sub(r'ENUM\([^\)]*\)', 'TEXT', s)
    # Remove ALTER TABLE ... ADD CONSTRAINT ...; blocks which are MySQL-style
    s = re.sub(r'ALTER TABLE[\s\S]*?;\s*', '', s, flags=re.IGNORECASE)
    # MySQL allows trailing commas before closing paren sometimes; leave as-is
    return s


def seed(conn: sqlite3.Connection, seed_opts: dict) -> None:
    cur = conn.cursor()
    first_names = ["Alice", "Bob", "Charlie", "Dana", "Eve", "Frank", "Grace", "Hank", "Ivy", "Jack"]
    last_names = ["Smith", "Jones", "Taylor", "Brown", "Wilson", "Lee", "Garcia", "Martinez"]
    employee_titles = ["staff", "trainer", "manager", "receptionist", "cleaner"]

    # simple id counters
    emp_id_counter = seed_opts.get('start_employee_id', 1000)

    def random_date(start_year=2018, end_year=2025):
        start = datetime(start_year, 1, 1)
        end = datetime(end_year, 12, 31)
        delta = end - start
        return (start + timedelta(days=random.randint(0, delta.days))).strftime("%Y-%m-%d %H:%M:%S")

    # We'll create a small number of gyms then distribute members/machines/employees across them
    # If the script was called with args we attach values via outer scope; defaults used in main
    for g in range(seed_opts['gyms']):
        addr = f"{100+g} Example St"
        cost = random.choice([30, 40, 50, 60])
        cur.execute("INSERT INTO Gym (address, monthly_cost) VALUES (?, ?)", (addr, cost))
        gym_id = cur.lastrowid
        # members
        for m in range(seed_opts['members_per_gym']):
            fn = random.choice(first_names)
            ln = random.choice(last_names)
            bday = (datetime(random.randint(1960, 2000), random.randint(1, 12), random.randint(1, 28))).strftime("%Y-%m-%d")
            date_joined = random_date(2019, 2025)
            last_visit = random_date(2024, 2025)
            cur.execute(
                "INSERT INTO Members (first_name, last_name, birthday, date_joined, last_visit, gym_location) VALUES (?, ?, ?, ?, ?, ?)",
                (fn, ln, bday, date_joined, last_visit, gym_id),
            )

        # machines
        for mi in range(seed_opts['machines_per_gym']):
            machine_id = f"Machine-{g+1}-{mi+1}"
            cur.execute(
                "INSERT INTO Machines (machine_id, gym_location_id, is_broken, need_replacement, being_used) VALUES (?, ?, ?, ?, ?)",
                (machine_id, gym_id, 0, 0, 0),
            )

        # employees
        for ei in range(seed_opts['employees_per_gym']):
            employee_id = emp_id_counter + g * seed_opts['employees_per_gym'] + ei
            try:
                title = random.choice(employee_titles)
                cur.execute(
                    "INSERT INTO Employees (employee_id, date_hired, pay_rate, title, gym_location) VALUES (?, ?, ?, ?, ?)",
                    (employee_id, random_date(2015, 2025), random.choice([15, 18, 20, 25, 30]), title, gym_id),
                )
            except sqlite3.OperationalError:
                # If Employees table doesn't exist, skip
                pass

    conn.commit()


def print_counts(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    for t in ["Gym", "Members", "Machines", "Employees"]:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {t}")
            c = cur.fetchone()[0]
        except sqlite3.OperationalError:
            c = "(table missing)"
        print(f"{t}: {c}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed pythonsqlite.db with sample data")
    parser.add_argument("--gyms", type=int, default=1)
    parser.add_argument("--members-per-gym", type=int, default=2)
    parser.add_argument("--machines-per-gym", type=int, default=1)
    parser.add_argument("--employees-per-gym", type=int, default=1)
    parser.add_argument("--start-employee-id", type=int, default=1000)
    parser.add_argument("--no-wipe", action="store_true", help="Do not remove existing DB file")
    parser.add_argument("--write-schema-file", action="store_true", help="Write converted SQLite schema to schema.sqlite.sql")
    args = parser.parse_args()

    # Ensure directory exists
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    if os.path.exists(DB_PATH) and not args.no_wipe:
        print("Removing existing DB at", DB_PATH)
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON")

    print("Applying schema...")
    sqlite_schema = convert_schema_to_sqlite(SCHEMA_SQL)
    apply_schema(conn, SCHEMA_SQL)

    if args.write_schema_file:
        out_path = os.path.join(PROJECT_ROOT, "schema.sqlite.sql")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(sqlite_schema)
        print("Wrote converted schema to", out_path)

    print("Seeding data...")
    seed_opts = {
        'gyms': args.gyms,
        'members_per_gym': args.members_per_gym,
        'machines_per_gym': args.machines_per_gym,
        'employees_per_gym': args.employees_per_gym,
        'start_employee_id': args.start_employee_id,
    }
    seed(conn, seed_opts)

    print("Counts:")
    print_counts(conn)

    conn.close()
    print("Done. DB created at", DB_PATH)
