document.addEventListener("DOMContentLoaded", () => {
  const source = document.querySelector("#chart-data");
  if (!source || typeof Chart === "undefined") return;
  const data = JSON.parse(source.textContent);
  Chart.defaults.font.family = "Inter, Segoe UI, Arial, sans-serif";
  Chart.defaults.color = "#64748b";
  const barOptions = {
    responsive: true, maintainAspectRatio: false,
    interaction: { intersect: false, mode: "index" },
    plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 9, padding: 18 } } },
    scales: {
      x: { grid: { display: false }, border: { display: false } },
      y: { beginAtZero: true, grid: { color: "#edf1f2" }, border: { display: false } }
    }
  };
  function bars(canvas, labels, income, expense) {
    if (!canvas) return;
    new Chart(canvas, { type: "bar", data: { labels, datasets: [
      { label: "Income", data: income, backgroundColor: "#25866e", borderRadius: 5, maxBarThickness: 22 },
      { label: "Expenses", data: expense, backgroundColor: "#a8c9bd", borderRadius: 5, maxBarThickness: 22 }
    ] }, options: barOptions });
  }
  if (data.series) bars(document.querySelector("#monthly-chart"), data.series.map(r => r[0]), data.series.map(r => r[1]), data.series.map(r => r[2]));
  if (data.groups) {
    const labels = Object.keys(data.groups);
    bars(document.querySelector("#report-chart"), labels, labels.map(k => Number(data.groups[k].income)), labels.map(k => Number(data.groups[k].expense)));
  }
  const donut = document.querySelector("#category-chart");
  if (donut && data.breakdown.amounts.length) new Chart(donut, {
    type: "doughnut", data: { labels: data.breakdown.categories, datasets: [{
      data: data.breakdown.amounts, backgroundColor: data.breakdown.colors, borderWidth: 3, borderColor: "#fff", hoverOffset: 4
    }] }, options: { responsive: true, maintainAspectRatio: false, cutout: "70%", plugins: { legend: { display: false } } }
  });
});
