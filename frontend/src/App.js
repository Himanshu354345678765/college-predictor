
import React, { useMemo, useState } from "react";
import { predict } from "./api";
import ResultList from "./components/ResultList";
import { STATES, CATEGORIES, BRANCHES } from "./constants";
import "./App.css";
import { exportToCSV } from "./utils";

export default function App() {
  const [form, setForm] = useState({ rank: "", category: "OC", state: "", branch: "" });
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [topN, setTopN] = useState(0);
  const [minProb, setMinProb] = useState(0);
  const [inputMode, setInputMode] = useState("marks"); // 'marks' | 'rank'
  const [marks, setMarks] = useState("");
  const [cutoffOnly, setCutoffOnly] = useState(false);
  // Admin upload removed for simplicity

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });
  const onReset = () => {
    setForm({ rank: "", category: "OC", state: "", branch: "" });
    setResults([]);
    setMarks("");
    setInputMode("marks");
    setCutoffOnly(true);
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    if (inputMode === "marks") {
      if (marks === "") { alert("Please enter your 12th marks (percentage)"); return; }
    } else {
      if (!form.rank) { alert("Please enter your rank"); return; }
    }
    setLoading(true);
    try {
      const payload = inputMode === "marks"
        ? {
            marks: parseFloat(marks),
            category: form.category,
            state: form.state,
            branch: form.branch,
          }
        : {
            rank: parseInt(form.rank, 10),
            category: form.category,
            state: form.state,
            branch: form.branch,
          };
      const data = await predict(payload);
      setResults(Array.isArray(data) ? data : data?.value || []);
    } catch (err) {
      alert("Error: " + (err.message || err));
    } finally {
      setLoading(false);
    }
  };

  const sortedResults = useMemo(() => {
    return [...(results || [])].sort((a, b) => (b.probability || 0) - (a.probability || 0));
  }, [results]);

  const filtered = useMemo(() => {
    const min = Number(minProb) || 0;
    const top = Number(topN) || 0;
    let out = sortedResults.filter(r => (r.probability || 0) >= min);
    if (top > 0) out = out.slice(0, top);
    return out;
  }, [sortedResults, topN, minProb]);

  const estimatedRank = useMemo(() => {
    if (inputMode !== "marks") return null;
    const m = parseFloat(marks);
    if (isNaN(m)) return null;
    const clamped = Math.max(0, Math.min(100, m));
    return Math.round((100 - clamped) * 200); // 0..20000 scale
  }, [inputMode, marks]);

  // Admin upload removed for simplicity

  return (
    <div className="container">
      <header className="header">
        <h1>College Admission Predictor</h1>
        <p className="subtitle">Enter your rank and preferences to see colleges with your chances</p>
      </header>

      <form onSubmit={onSubmit} className="form">
        <div className="form-row">
          <div className="form-field">
            <label>Input Mode</label>
            <select value={inputMode} onChange={e => { const v = e.target.value; setInputMode(v); if (v === "marks") setCutoffOnly(true); }}>
              <option value="marks">12th Marks (Percentage)</option>
              <option value="rank">Entrance Rank</option>
            </select>
          </div>
          <div className="form-field">
            {inputMode === "marks" ? (
              <>
                <label>12th Marks %<span className="req">*</span></label>
                <input type="number" min="0" max="100" step="0.1" value={marks} onChange={e => setMarks(e.target.value)} placeholder="e.g., 92.5" required />
              </>
            ) : (
              <>
                <label>Rank<span className="req">*</span></label>
                <input type="number" min="1" name="rank" value={form.rank} onChange={onChange} placeholder="e.g., 7500" required />
              </>
            )}
          </div>
          <div className="form-field">
            <label>Category</label>
            <select name="category" value={form.category} onChange={onChange}>
              {CATEGORIES.map(c => (
                <option key={c.code} value={c.code}>{c.label}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-row">
          <div className="form-field">
            <label>State</label>
            <select name="state" value={form.state} onChange={onChange}>
              <option value="">All States</option>
              {STATES.map(s => (
                <option key={s.code} value={s.code}>{s.name}</option>
              ))}
            </select>
            <small className="hint">Optional. Filters results to the selected state.</small>
          </div>
          <div className="form-field">
            <label>Branch</label>
            <select name="branch" value={form.branch} onChange={onChange}>
              <option value="">Any Branch</option>
              {BRANCHES.map(b => (
                <option key={b} value={b}>{b}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="actions">
          <button type="submit" className="btn primary" disabled={loading}>{loading ? "Predicting..." : "Predict"}</button>
          <button type="button" className="btn" onClick={onReset} disabled={loading}>Reset</button>
        </div>
      </form>

      <div className="toolbar">
        <div className="filters">
          <div className="form-field">
            <label>Top N</label>
            <select value={topN} onChange={e => setTopN(e.target.value)}>
              {[10, 20, 50, 100, 0].map(n => (
                <option key={n} value={n}>{n === 0 ? "All" : n}</option>
              ))}
            </select>
          </div>
          {inputMode !== "marks" && !cutoffOnly && (
            <div className="form-field">
              <label>Min Probability (%)</label>
              <input type="number" min="0" max="100" value={minProb} onChange={e => setMinProb(e.target.value)} placeholder="e.g., 50" />
            </div>
          )}
        </div>
        <div className="actions">
          <label style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <input type="checkbox" checked={cutoffOnly} onChange={e => setCutoffOnly(e.target.checked)} />
            Cutoff only (hide chances)
          </label>
          <button type="button" className="btn" onClick={() => exportToCSV(filtered)}>Export CSV</button>
        </div>
      </div>

      {inputMode === "marks" && estimatedRank !== null && (
        <div className="hint" style={{ marginTop: 10 }}>
          Using 12th Marks = <b>{marks}%</b> → Estimated Entrance Rank ≈ <b>{estimatedRank}</b>
        </div>
      )}

      {cutoffOnly && (
        <div className="hint" style={{ marginTop: 6 }}>
          Cutoff-only view based on your 12th marks. Chances are hidden.
        </div>
      )}
      <div className="counts">Total: {results?.length || 0} • Showing: {filtered.length}</div>

      <ResultList results={filtered} cutoffOnly={cutoffOnly} />
    </div>
  );
}
