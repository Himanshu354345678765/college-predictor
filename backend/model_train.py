
"""
model_train.py

Predict college admission probabilities by querying the local SQLite database.
Honors optional filters for category, state, and branch, and uses the latest
available year in the cutoffs table. The SQLite database path can be supplied
via the DB_PATH environment variable. If not set, it defaults to the local
../db/college_predictor.db path when running the backend locally.
"""

import os
import sqlite3
from typing import List, Dict, Any


def _resolve_db_path() -> str:
    # Preferred: explicit env var
    env_path = os.environ.get("DB_PATH")
    if env_path and os.path.exists(env_path):
        return env_path

    # Local default when running without Docker
    local_default = os.path.join(os.path.dirname(__file__), "..", "db", "college_predictor.db")
    local_default = os.path.abspath(local_default)
    if os.path.exists(local_default):
        return local_default

    # Fallback: if docker-compose used a different name previously
    alt_local = os.path.join(os.path.dirname(__file__), "..", "db", "college_cutoffs.db")
    alt_local = os.path.abspath(alt_local)
    return alt_local


def _compute_probability(rank: int, cutoff: int) -> float:
    try:
        # Heuristic probability based on distance from cutoff
        prob = 100 - (rank - cutoff) / (cutoff + 1) * 100
    except Exception:
        prob = 0
    # Clamp to [0, 100] and round
    prob = max(0, min(100, prob))
    return round(prob, 2)


def predict(rank: int, category: str, state: str, branch: str) -> List[Dict[str, Any]]:
    db_path = _resolve_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Use latest year available in the dataset
    cur.execute("SELECT MAX(year) as latest_year FROM cutoffs")
    row = cur.fetchone()
    latest_year = row["latest_year"] if row and row["latest_year"] is not None else None

    where_clauses = []  # filters on colleges table
    join_clauses = ["c.college_id = co.college_id"]  # filters on cutoffs table
    join_params: list[Any] = []
    where_params: list[Any] = []

    if latest_year is not None:
        join_clauses.append("co.year = ?")
        join_params.append(latest_year)

    # Normalize category (allow common aliases, e.g., GEN->OC)
    CATEGORY_ALIASES = {
        "GEN": "OC",
        "GENERAL": "OC",
        "UR": "OC",
        "OPEN": "OC",
    }
    norm_category = (category or "").strip().upper()
    norm_category = CATEGORY_ALIASES.get(norm_category, norm_category)
    if norm_category:
        join_clauses.append("co.category = ?")
        join_params.append(norm_category)

    # Normalize state and only filter if it exists in DB to avoid empty screens
    norm_state = (state or "").strip().upper()
    # Map some common full names to postal abbreviations used in many datasets
    STATE_ALIASES = {
        "ANDHRA PRADESH": "AP",
        "TELANGANA": "TS",
        "BIHAR": "BR",
        "DELHI": "DL",
        "MAHARASHTRA": "MH",
        "TAMIL NADU": "TN",
        "UTTAR PRADESH": "UP",
        "MADHYA PRADESH": "MP",
        "KARNATAKA": "KA",
        "GUJARAT": "GJ",
        "WEST BENGAL": "WB",
        "ODISHA": "OR",
        "ODISHA (ORISSA)": "OR",
        "PUNJAB": "PB",
        "HARYANA": "HR",
        "RAJASTHAN": "RJ",
        "KERALA": "KL",
        "JHARKHAND": "JH",
        "ASSAM": "AS",
        "CHHATTISGARH": "CG",
        "UTTARAKHAND": "UK",
        "HIMACHAL PRADESH": "HP",
        "JAMMU AND KASHMIR": "JK",
        "GOA": "GA",
        "TRIPURA": "TR",
        "MANIPUR": "MN",
        "MEGHALAYA": "ML",
        "MIZORAM": "MZ",
        "NAGALAND": "NL",
        "SIKKIM": "SK",
        "ARUNACHAL PRADESH": "AR",
        "ANDAMAN AND NICOBAR ISLANDS": "AN",
        "CHANDIGARH": "CH",
        "DADRA AND NAGAR HAVELI AND DAMAN AND DIU": "DN",
        "LADAKH": "LA",
        "LAKSHADWEEP": "LD",
        "PUDUCHERRY": "PY",
    }
    if norm_state in STATE_ALIASES:
        norm_state = STATE_ALIASES[norm_state]
    # If the user provides a 2-3 letter code, keep as-is

    # Check available states in DB and only filter if present
    cur.execute("SELECT DISTINCT state FROM colleges")
    available_states = {r[0].upper() for r in cur.fetchall() if r[0]}
    if norm_state and norm_state in available_states:
        where_clauses.append("c.state = ?")
        where_params.append(norm_state)

    if branch:
        join_clauses.append("co.branch = ?")
        join_params.append(branch.upper())

    where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    join_sql = " AND ".join(join_clauses)

    # LEFT JOIN to include colleges even if no cutoff row matches filters
    sql = f"""
        SELECT
            c.name AS college,
            c.state AS state,
            co.branch AS branch,
            co.avg_cutoff AS cutoff
        FROM colleges c
        LEFT JOIN cutoffs co ON {join_sql}
        {where_sql}
        ORDER BY (co.avg_cutoff IS NULL) ASC, co.avg_cutoff ASC
    """

    params: list[Any] = [*join_params, *where_params]
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()

    results: List[Dict[str, Any]] = []
    for r in rows:
        cutoff = int(r["cutoff"]) if r["cutoff"] is not None else 0
        probability = _compute_probability(rank, cutoff)
        results.append(
            {
                "college": r["college"],
                "state": r["state"],
                "branch": r["branch"],
                "cutoff": cutoff,
                "probability": probability,
            }
        )

    return results
