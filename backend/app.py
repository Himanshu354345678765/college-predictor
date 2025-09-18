
from flask import Flask, request, jsonify
from flask_cors import CORS
from model_train import predict
import os

app = Flask(__name__)
CORS(app)

def marks_to_rank(marks: float, state: str | None = None) -> int:
    """Map 12th percentage to an estimated entrance rank on a 0..20000 scale.
    Uses a smooth logistic curve and allows small state-level tuning.
    """
    try:
        m = float(marks)
    except Exception:
        return 999999
    m = max(0.0, min(100.0, m))

    # Base logistic curve parameters
    # rank = MAX_RANK / (1 + exp(slope * (marks - inflection)))
    MAX_RANK = 20000.0
    slope = 0.25  # higher -> steeper curve
    inflection = 75.0  # 50% point of the curve at ~marks=75

    # Light state-based tuning (can be refined later per exam/state)
    state = (state or "").upper()
    if state in {"AP", "TS"}:
        inflection = 78.0
    elif state in {"TN", "KA", "MH"}:
        inflection = 76.0

    import math
    rank = MAX_RANK / (1.0 + math.exp(slope * (m - inflection)))
    return int(round(rank))

@app.route("/predict", methods=["POST"])
def predict_colleges():
    data = request.json or {}
    # Accept either 'rank' or 12th 'marks' (percentage 0-100). If marks provided, map to an estimated rank.
    # Uses a smooth logistic curve for better realism.
    if "marks" in data and data.get("marks") is not None:
        try:
            marks = float(data.get("marks"))
        except (TypeError, ValueError):
            marks = None
        if marks is not None:
            rank = marks_to_rank(marks, data.get("state"))
        else:
            rank = int(data.get("rank", 999999))
    else:
        rank = int(data.get("rank", 999999))
    category = data.get("category", "").upper()
    state = data.get("state", "")
    branch = data.get("branch", "")
    results = predict(rank, category, state, branch)
    return jsonify(results)

if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "0") in ("1", "true", "True")
    # If running in Docker, bind to all interfaces. Otherwise bind to localhost.
    docker_flag = os.environ.get("DOCKER") == "1"
    in_docker = docker_flag or os.path.exists("/.dockerenv")
    host = os.environ.get("HOST") or ("0.0.0.0" if in_docker else "127.0.0.1")
    app.run(host=host, port=5000, debug=debug)
