#!/usr/bin/env python3
"""
import_csv.py

Load colleges and cutoffs from CSV files into the SQLite database.
Expected files in the same folder:
- colleges.csv: college_id,name,state
- cutoffs.csv: college_id,year,branch,category,avg_cutoff

Usage:
  python import_csv.py --db college_predictor.db --colleges colleges.csv --cutoffs cutoffs.csv

Notes:
- The script will create the DB and tables if they do not exist.
- Existing data for matching primary keys will be replaced.
"""
import argparse
import csv
import os
import sqlite3
from typing import Iterable

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS colleges (
  college_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  state TEXT
);
CREATE TABLE IF NOT EXISTS cutoffs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  college_id TEXT NOT NULL,
  year INTEGER,
  branch TEXT,
  category TEXT,
  avg_cutoff INTEGER,
  FOREIGN KEY (college_id) REFERENCES colleges(college_id)
);
"""

def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    conn.commit()


def load_csv_rows(path: str) -> Iterable[list[str]]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader)
        header = [h.strip() for h in header]
        yield header
        for row in reader:
            # Skip empty lines
            if not row or not any((cell or "").strip() for cell in row):
                continue
            # Skip comment lines
            first = (row[0] or "").strip()
            if first.startswith("#"):
                continue
            # Normalize cell whitespace
            row = [ (c or "").strip() for c in row ]
            # Skip rows with wrong column count
            if len(row) != len(header):
                continue
            yield row


def import_colleges(conn: sqlite3.Connection, colleges_csv: str) -> int:
    rows = list(load_csv_rows(colleges_csv))
    header = [h.strip().lower() for h in rows[0]]
    try:
        id_idx = header.index("college_id")
        name_idx = header.index("name")
        state_idx = header.index("state")
    except ValueError as e:
        raise SystemExit(f"colleges.csv missing required columns: college_id,name,state -> {e}")

    cur = conn.cursor()
    count = 0
    for r in rows[1:]:
        college_id = r[id_idx].strip()
        name = r[name_idx].strip()
        state = r[state_idx].strip().upper() if r[state_idx] else None
        if not college_id or not name:
            continue
        cur.execute(
            "INSERT OR REPLACE INTO colleges (college_id, name, state) VALUES (?, ?, ?)",
            (college_id, name, state),
        )
        count += 1
    conn.commit()
    return count


def import_cutoffs(conn: sqlite3.Connection, cutoffs_csv: str) -> int:
    rows = list(load_csv_rows(cutoffs_csv))
    header = [h.strip().lower() for h in rows[0]]
    try:
        id_idx = header.index("college_id")
        year_idx = header.index("year")
        branch_idx = header.index("branch")
        cat_idx = header.index("category")
        cutoff_idx = header.index("avg_cutoff")
    except ValueError as e:
        raise SystemExit(
            "cutoffs.csv missing required columns: college_id,year,branch,category,avg_cutoff -> " + str(e)
        )

    cur = conn.cursor()
    # Simple strategy: delete existing cutoffs for the colleges present in the CSV to avoid duplicates
    college_ids = {r[id_idx].strip() for r in rows[1:] if r[id_idx].strip()}
    if college_ids:
        qmarks = ",".join(["?"] * len(college_ids))
        cur.execute(f"DELETE FROM cutoffs WHERE college_id IN ({qmarks})", tuple(college_ids))

    count = 0
    for r in rows[1:]:
        college_id = r[id_idx].strip()
        if not college_id:
            continue
        try:
            year = int(r[year_idx]) if r[year_idx] else None
        except ValueError:
            year = None
        branch = (r[branch_idx] or "").strip().upper()
        category = (r[cat_idx] or "").strip().upper()
        try:
            avg_cutoff = int(r[cutoff_idx]) if r[cutoff_idx] else None
        except ValueError:
            avg_cutoff = None
        cur.execute(
            "INSERT INTO cutoffs (college_id, year, branch, category, avg_cutoff) VALUES (?, ?, ?, ?, ?)",
            (college_id, year, branch, category, avg_cutoff),
        )
        count += 1
    conn.commit()
    return count


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="college_predictor.db", help="SQLite DB file path")
    parser.add_argument("--colleges", default="colleges.csv", help="Path to colleges CSV")
    parser.add_argument("--cutoffs", default="cutoffs.csv", help="Path to cutoffs CSV")
    args = parser.parse_args()

    if not os.path.exists(args.colleges):
        raise SystemExit(f"Missing {args.colleges}. Please place it in the db/ folder.")
    if not os.path.exists(args.cutoffs):
        raise SystemExit(f"Missing {args.cutoffs}. Please place it in the db/ folder.")

    conn = sqlite3.connect(args.db)
    ensure_schema(conn)
    n_colleges = import_colleges(conn, args.colleges)
    n_cutoffs = import_cutoffs(conn, args.cutoffs)
    print(f"Imported {n_colleges} colleges and {n_cutoffs} cutoff rows into {args.db}")

if __name__ == "__main__":
    main()
