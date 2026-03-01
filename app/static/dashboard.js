// Chart.js default theme
Chart.defaults.color = "#8892a4";
Chart.defaults.borderColor = "rgba(255,255,255,0.06)";
Chart.defaults.font.family = "Inter";

const PURPLE = "#7c5cfc";
const CYAN = "#00d4ff";
const ORANGE = "#ff9f43";
const GREEN = "#00c896";
const PINK = "#ff6b6b";

let revenueChart, mealChart, ordersChart, itemsChart, customersChart;

async function loadDashboard() {
  try {
    const res = await fetch(`/api/dashboard/${datasetId}`);
    const data = await res.json();

    if (!Array.isArray(data) || data.length === 0) {
      showNoData();
      return;
    }

    // Update sidebar last updated
    const latest = data[data.length - 1];
    document.getElementById("last-updated").textContent =
      "📅 Latest: " + (latest.date || "—");

    updateKPIs(data);

    const labels = data.map(d => d.date ? d.date.slice(5) : "");
    buildRevenueChart(labels, data);
    buildMealChart(data);
    buildOrdersChart(labels, data);
    buildItemsChart(data);
    buildCustomersChart(labels, data);
  } catch (err) {
    console.error("Dashboard load error:", err);
  }
}

function updateKPIs(data) {
  const totalRevenue = data.reduce((s, d) => s + (d.total_revenue || 0), 0);
  const totalOrders = data.reduce((s, d) => s + (d.total_orders || 0), 0);
  const avgAOV = data.reduce((s, d) => s + (d.avg_order_value || 0), 0) / data.length;
  const totalNew = data.reduce((s, d) => s + (d.new_customers || 0), 0);
  const totalReturning = data.reduce((s, d) => s + (d.returning_customers || 0), 0);

  animateCount("v-revenue", totalRevenue, true);
  document.getElementById("s-revenue").textContent =
    `Avg/day: ₹${(totalRevenue / data.length).toFixed(2)}`;

  animateCount("v-orders", totalOrders, false);
  document.getElementById("s-orders").textContent =
    `Avg/day: ${(totalOrders / data.length).toFixed(1)}`;

  animateCount("v-aov", avgAOV, true);
  document.getElementById("s-aov").textContent = `Per transaction`;

  document.getElementById("v-customers").textContent = (totalNew + totalReturning).toLocaleString();
  document.getElementById("s-customers").textContent =
    `${totalNew} new · ${totalReturning} returning`;
}

function animateCount(id, target, isCurrency) {
  const el = document.getElementById(id);
  let start = 0;
  const duration = 1200;
  const step = (timestamp) => {
    if (!start) start = timestamp;
    const progress = Math.min((timestamp - start) / duration, 1);
    const current = progress * target;
    el.textContent = isCurrency ? `₹${current.toFixed(2)}` : Math.round(current).toLocaleString();
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function makeGradient(ctx, color1, color2) {
  const gradient = ctx.createLinearGradient(0, 0, 0, 220);
  gradient.addColorStop(0, color1);
  gradient.addColorStop(1, color2);
  return gradient;
}

function buildRevenueChart(labels, data) {
  const ctx = document.getElementById("chart-revenue").getContext("2d");
  const gradient = makeGradient(ctx, "rgba(124,92,252,0.4)", "rgba(124,92,252,0)");
  if (revenueChart) revenueChart.destroy();
  revenueChart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label: "Revenue (₹)",
        data: data.map(d => d.total_revenue),
        borderColor: PURPLE,
        backgroundColor: gradient,
        borderWidth: 2.5,
        fill: true,
        tension: 0.4,
        pointBackgroundColor: PURPLE,
        pointRadius: 4,
        pointHoverRadius: 7,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: "rgba(255,255,255,0.04)" }, ticks: { maxRotation: 45 } },
        y: { grid: { color: "rgba(255,255,255,0.04)" }, ticks: { callback: v => `₹${v}` } }
      }
    }
  });
}

function buildMealChart(data) {
  const b = data.reduce((s, d) => s + (d.breakfast_revenue || 0), 0);
  const l = data.reduce((s, d) => s + (d.lunch_revenue || 0), 0);
  const di = data.reduce((s, d) => s + (d.dinner_revenue || 0), 0);
  const ctx = document.getElementById("chart-meal").getContext("2d");
  if (mealChart) mealChart.destroy();
  mealChart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: ["Breakfast", "Lunch", "Dinner"],
      datasets: [{
        data: [b, l, di],
        backgroundColor: [ORANGE, CYAN, PURPLE],
        borderColor: "rgba(0,0,0,0.3)",
        borderWidth: 2,
        hoverOffset: 10,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: "bottom", labels: { padding: 16, font: { size: 12 } } } },
      cutout: "65%",
    }
  });
}

function buildOrdersChart(labels, data) {
  const ctx = document.getElementById("chart-orders").getContext("2d");
  const gradient = makeGradient(ctx, "rgba(0,212,255,0.7)", "rgba(0,212,255,0.1)");
  if (ordersChart) ordersChart.destroy();
  ordersChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Orders",
        data: data.map(d => d.total_orders),
        backgroundColor: gradient,
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false } },
        y: { grid: { color: "rgba(255,255,255,0.04)" } }
      }
    }
  });
}

function buildItemsChart(data) {
  // Count item appearances
  const counts = {};
  for (const d of data) {
    for (const key of ["top_item_1", "top_item_2", "top_item_3"]) {
      const item = d[key];
      if (item) counts[item] = (counts[item] || 0) + 1;
    }
  }
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 6);
  const ctx = document.getElementById("chart-items").getContext("2d");
  if (itemsChart) itemsChart.destroy();
  itemsChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: sorted.map(s => s[0]),
      datasets: [{
        label: "Days as top item",
        data: sorted.map(s => s[1]),
        backgroundColor: [PURPLE, CYAN, ORANGE, GREEN, PINK, "#a29bfe"],
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      indexAxis: "y",
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: "rgba(255,255,255,0.04)" } },
        y: { grid: { display: false } }
      }
    }
  });
}

function buildCustomersChart(labels, data) {
  const ctx = document.getElementById("chart-customers").getContext("2d");
  if (customersChart) customersChart.destroy();
  customersChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "New Customers",
          data: data.map(d => d.new_customers || 0),
          backgroundColor: "rgba(0,200,150,0.75)",
          borderRadius: 4,
          borderSkipped: false,
        },
        {
          label: "Returning Customers",
          data: data.map(d => d.returning_customers || 0),
          backgroundColor: "rgba(124,92,252,0.65)",
          borderRadius: 4,
          borderSkipped: false,
        }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: "bottom", labels: { font: { size: 11 } } } },
      scales: {
        x: { stacked: true, grid: { display: false } },
        y: { stacked: true, grid: { color: "rgba(255,255,255,0.04)" } }
      }
    }
  });
}

async function loadSummary() {
  const el = document.getElementById("ai-summary-text");
  el.innerHTML = `
    <div class="ai-loading">
      <div class="shimmer-line"></div>
      <div class="shimmer-line short"></div>
      <div class="shimmer-line"></div>
      <div class="shimmer-line short"></div>
    </div>`;
  try {
    const res = await fetch(`/api/summary/${datasetId}`);
    const data = await res.json();
    if (data.summary) {
      const paragraphs = data.summary.split("\n").filter(p => p.trim()).map(p => `<p>${p}</p>`).join("");
      el.innerHTML = paragraphs;
    } else {
      el.innerHTML = `<p style="color:var(--error)">Could not generate summary. Check your API key.</p>`;
    }
  } catch (err) {
    el.innerHTML = `<p style="color:var(--error)">Error loading summary.</p>`;
  }
}

function showNoData() {
  document.getElementById("kpi-grid").innerHTML = `
    <div style="grid-column:1/-1;text-align:center;padding:60px;color:var(--text-muted);">
      <div style="font-size:3rem;margin-bottom:16px;">📭</div>
      <h3 style="font-size:1.2rem;margin-bottom:8px;color:var(--text);">No data found</h3>
      <p>Please <a href="/" style="color:var(--accent2)">upload a CSV file</a> first to see your dashboard.</p>
    </div>`;
}

// Initialize on page load
window.addEventListener("DOMContentLoaded", () => {
  loadDashboard();
  loadSummary();
});
