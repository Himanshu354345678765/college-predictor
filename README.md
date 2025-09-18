
# College Predictor - Demo

## Structure
college-predictor/
├─ backend/ (Flask API)
├─ frontend/ (React app)
├─ db/ (schema and sample data)
├─ docker-compose.yml
└─ README.md

## Quick start (local)
1. Initialize the SQLite database (one-time):
   ```bash
   cd db
   python run_schema.py
   ```

2. Backend:
   ```bash
   cd backend
   pip install -r requirements.txt
   # Optional: set a custom path to the DB file. By default it uses ../db/college_predictor.db
   # On Linux/macOS: export DB_PATH=../db/college_predictor.db
   # On PowerShell:  $Env:DB_PATH = "../db/college_predictor.db"
   python app.py
   ```

3. Frontend:
   ```bash
   cd frontend
   npm install
   npm start
   ```

4. Or using docker-compose (DB is mounted from ./db and passed via DB_PATH):
   ```bash
   docker-compose up --build
   ```

## API quick test

With the backend running locally on port 5000, you can test the API:

PowerShell:
```powershell
Invoke-RestMethod -Uri "http://localhost:5000/predict" -Method Post -ContentType "application/json" -Body '{
  "rank": 7000,
  "category": "OC",
  "state": "AP",
  "branch": "CSE"
}' | ConvertTo-Json -Depth 5
```

curl:
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"rank":7000, "category":"OC", "state":"AP", "branch":"CSE"}'
```

## Notes

- The backend reads the SQLite DB path from the `DB_PATH` environment variable. If not provided, it defaults to `../db/college_predictor.db`.
- Schema and sample data live in `db/schema.sql`. You can rerun `db/run_schema.py` to reset/reseed locally.
