
import React from "react";

export default function ResultList({ results, cutoffOnly = false }) {
  if (!results || results.length === 0) {
    return <div className="empty">No results yet. Fill the form and click Predict.</div>;
  }
  return (
    <div className="results">
      <table className="table">
        <thead>
          <tr>
            <th className="left">College</th>
            <th>Branch</th>
            <th>State</th>
            <th>Cutoff</th>
            {!cutoffOnly && <th>Chance</th>}
          </tr>
        </thead>
        <tbody>
          {results.map((r, i) => (
            <tr key={i}>
              <td className="left">
                <div className="college-name">{r.college}</div>
              </td>
              <td><span className="badge">{r.branch}</span></td>
              <td>{r.state}</td>
              <td>{r.cutoff}</td>
              {!cutoffOnly && (
                <td>
                  <div className="meter">
                    <div className="fill" style={{ width: `${Math.min(100, Math.max(0, r.probability || 0))}%` }} />
                  </div>
                  <div className="pct">{r.probability}%</div>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
