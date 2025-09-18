#!/usr/bin/env python3
"""
Read existing OC cutoffs from the SQLite DB and generate additional cutoffs
for categories EWS/OBC/SC/ST and extra branches IT/AIML based on CSE/ECE.

Heuristics (adjust as needed):
- Category multipliers (higher = more lenient, hence larger rank value)
  OC: 1.00 (baseline)
  EWS: 1.10
  OBC: 1.30
  SC:  1.60
  ST:  1.75
- Branch multipliers relative to mapped base branch:
  IT  ~= CSE * 1.05
  AIML~= CSE * 1.15

Usage:
  python generate_categories.py --db college_predictor.db --year 2024
"""
import argparse
import sqlite3

CAT_MULT = {
    "OC": 1.00,
    "EWS": 1.10,
    "OBC": 1.30,
    "SC": 1.60,
    "ST": 1.75,
}

NEW_BRANCHES = {
    # new_branch: (base_branch, branch_multiplier)
    "IT": ("CSE", 1.05),
    "AIML": ("CSE", 1.15),
}


def ensure_indexes(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("CREATE INDEX IF NOT EXISTS idx_cutoffs_college ON cutoffs(college_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_cutoffs_branch ON cutoffs(branch)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_cutoffs_category ON cutoffs(category)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_cutoffs_year ON cutoffs(year)")
    conn.commit()


def generate_categories(conn: sqlite3.Connection, year: int) -> int:
    cur = conn.cursor()
    # get baseline OC cutoffs
    cur.execute(
        "SELECT college_id, branch, avg_cutoff FROM cutoffs WHERE year=? AND category='OC'",
        (year,),
    )
    rows = cur.fetchall()
    inserted = 0

    for college_id, branch, oc_cutoff in rows:
        for cat, mult in CAT_MULT.items():
            if cat == "OC":
                continue  # already present
            cutoff = int(round(oc_cutoff * mult))
            cur.execute(
                "SELECT 1 FROM cutoffs WHERE college_id=? AND year=? AND branch=? AND category=?",
                (college_id, year, branch, cat),
            )
            if cur.fetchone() is None:
                cur.execute(
                    "INSERT INTO cutoffs (college_id, year, branch, category, avg_cutoff) VALUES (?, ?, ?, ?, ?)",
                    (college_id, year, branch, cat, cutoff),
                )
                inserted += 1
    conn.commit()
    return inserted


def generate_branches(conn: sqlite3.Connection, year: int) -> int:
    cur = conn.cursor()
    inserted = 0
    # Use CSE as base for IT/AIML
    cur.execute(
        "SELECT college_id, avg_cutoff FROM cutoffs WHERE year=? AND category='OC' AND branch='CSE'",
        (year,),
    )
    base_rows = cur.fetchall()

    for college_id, base_cutoff in base_rows:
        for new_branch, (base_branch, mult) in NEW_BRANCHES.items():
            cutoff = int(round(base_cutoff * mult))
            # Insert for all categories based on CAT_MULT
            for cat, cat_mult in CAT_MULT.items():
                final_cutoff = int(round(cutoff * cat_mult))
                cur.execute(
                    "SELECT 1 FROM cutoffs WHERE college_id=? AND year=? AND branch=? AND category=?",
                    (college_id, year, new_branch, cat),
                )
                if cur.fetchone() is None:
                    cur.execute(
                        "INSERT INTO cutoffs (college_id, year, branch, category, avg_cutoff) VALUES (?, ?, ?, ?, ?)",
                        (college_id, year, new_branch, cat, final_cutoff),
                    )
                    inserted += 1
    conn.commit()
    return inserted


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="college_predictor.db")
    ap.add_argument("--year", type=int, default=2024)
    args = ap.parse_args()

    conn = sqlite3.connect(args.db)
    ensure_indexes(conn)
    n_cat = generate_categories(conn, args.year)
    n_br = generate_branches(conn, args.year)
    print(f"Generated: categories={n_cat}, branches={n_br}")

if __name__ == "__main__":
    main()
