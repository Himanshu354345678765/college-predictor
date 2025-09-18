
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

INSERT OR REPLACE INTO colleges (college_id, name, state) VALUES ('C001','ABC Engineering College','AP');
INSERT OR REPLACE INTO colleges (college_id, name, state) VALUES ('C002','XYZ Institute of Technology','AP');
INSERT OR REPLACE INTO colleges (college_id, name, state) VALUES ('C003','LMN University','TS');

INSERT INTO cutoffs (college_id, year, branch, category, avg_cutoff) VALUES ('C001',2024,'CSE','OC',4500);
INSERT INTO cutoffs (college_id, year, branch, category, avg_cutoff) VALUES ('C002',2024,'CSE','OC',12000);
INSERT INTO cutoffs (college_id, year, branch, category, avg_cutoff) VALUES ('C003',2024,'ECE','OC',8000);
