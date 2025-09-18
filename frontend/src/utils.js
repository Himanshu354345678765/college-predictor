// utils.js
export function exportToCSV(rows, filename = "predictions.csv") {
  if (!rows || rows.length === 0) return;
  const headers = ["College", "State", "Branch", "Cutoff", "Probability(%)"];
  const csvRows = [headers.join(",")];
  rows.forEach(r => {
    const row = [r.college, r.state, r.branch, r.cutoff, r.probability]
      .map(x => typeof x === "string" ? '"' + x.replaceAll('"', '""') + '"' : x)
      .join(",");
    csvRows.push(row);
  });
  const blob = new Blob([csvRows.join("\n")], { type: "text/csv;charset=utf-8;" });
  const link = document.createElement("a");
  const url = URL.createObjectURL(blob);
  link.setAttribute("href", url);
  link.setAttribute("download", filename);
  link.style.visibility = "hidden";
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}
