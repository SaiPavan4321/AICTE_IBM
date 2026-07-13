/**
 * BlueprintAI – Dashboard JavaScript
 * Handles: Chart.js visualizations, startup metadata analysis,
 *          KPI animations, dashboard interactions, and export.
 */

"use strict";

// ── CHART.JS THEME ────────────────────────────────────────────────
function getChartColors() {
  const isDark = document.documentElement.getAttribute("data-theme") !== "light";
  return {
    text: isDark ? "#8b949e" : "#475569",
    grid: isDark ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.06)",
    blue: "#3b82f6",
    purple: "#8b5cf6",
    green: "#22c55e",
    orange: "#f97316",
    teal: "#14b8a6",
    cyan: "#06b6d4",
  };
}

Chart.defaults.font.family = "'Inter', sans-serif";

let charts = {};

// ── INIT CHARTS (Default Data) ────────────────────────────────────
function initCharts() {
  const c = getChartColors();

  // Market Chart (Doughnut: TAM/SAM/SOM)
  const marketCtx = document.getElementById("marketChart")?.getContext("2d");
  if (marketCtx && !charts.market) {
    charts.market = new Chart(marketCtx, {
      type: "doughnut",
      data: {
        labels: ["TAM (Total Addressable)", "SAM (Serviceable)", "SOM (Obtainable)"],
        datasets: [{
          data: [2500, 750, 187],
          backgroundColor: [
            "rgba(59, 130, 246, 0.7)",
            "rgba(139, 92, 246, 0.7)",
            "rgba(34, 197, 94, 0.7)",
          ],
          borderColor: [c.blue, c.purple, c.green],
          borderWidth: 2,
          hoverOffset: 8,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
          legend: { position: "bottom", labels: { color: c.text, padding: 16, font: { size: 11 } } },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ₹${ctx.parsed} Crore`,
            },
          },
        },
        cutout: "65%",
      },
    });
  }

  // Score Radar Chart
  const radarCtx = document.getElementById("scoreRadarChart")?.getContext("2d");
  if (radarCtx && !charts.radar) {
    charts.radar = new Chart(radarCtx, {
      type: "radar",
      data: {
        labels: ["Innovation", "Market Potential", "Investment Readiness", "Execution", "Revenue Potential", "Team Strength"],
        datasets: [{
          label: "Your Startup",
          data: [68, 80, 45, 60, 72, 55],
          backgroundColor: "rgba(59, 130, 246, 0.15)",
          borderColor: c.blue,
          pointBackgroundColor: c.blue,
          pointBorderColor: "#fff",
          pointHoverBackgroundColor: "#fff",
          pointHoverBorderColor: c.blue,
          borderWidth: 2,
          pointRadius: 4,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        scales: {
          r: {
            min: 0, max: 100,
            ticks: { stepSize: 20, color: c.text, backdropColor: "transparent", font: { size: 10 } },
            grid: { color: c.grid },
            pointLabels: { color: c.text, font: { size: 11 } },
            angleLines: { color: c.grid },
          },
        },
        plugins: { legend: { display: false } },
      },
    });
  }

  // Revenue Projection (Bar Chart)
  const revCtx = document.getElementById("revenueChart")?.getContext("2d");
  if (revCtx && !charts.revenue) {
    charts.revenue = new Chart(revCtx, {
      type: "bar",
      data: {
        labels: ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12"],
        datasets: [
          {
            label: "Revenue (₹L)",
            data: [0, 2, 5, 10, 18, 28, 40, 55, 72, 90, 115, 145],
            backgroundColor: "rgba(59, 130, 246, 0.7)",
            borderColor: c.blue,
            borderWidth: 1,
            borderRadius: 4,
          },
          {
            label: "Expenses (₹L)",
            data: [15, 18, 20, 22, 25, 27, 30, 32, 35, 38, 40, 42],
            backgroundColor: "rgba(239, 68, 68, 0.4)",
            borderColor: "#ef4444",
            borderWidth: 1,
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: { legend: { labels: { color: c.text, font: { size: 11 } } } },
        scales: {
          x: { ticks: { color: c.text, font: { size: 10 } }, grid: { color: c.grid } },
          y: {
            ticks: { color: c.text, font: { size: 10 }, callback: (v) => `₹${v}L` },
            grid: { color: c.grid },
          },
        },
      },
    });
  }

  // Funding Stage Chart
  const fundCtx = document.getElementById("fundingChart")?.getContext("2d");
  if (fundCtx && !charts.funding) {
    charts.funding = new Chart(fundCtx, {
      type: "bar",
      data: {
        labels: ["Bootstrapped", "Pre-Seed", "Seed", "Series A", "Series B"],
        datasets: [{
          label: "Funding Range (₹ Crore)",
          data: [0.5, 2, 10, 50, 200],
          backgroundColor: [
            "rgba(100, 116, 139, 0.5)",
            "rgba(59, 130, 246, 0.7)",
            "rgba(139, 92, 246, 0.7)",
            "rgba(34, 197, 94, 0.7)",
            "rgba(249, 115, 22, 0.7)",
          ],
          borderColor: [c.text, c.blue, c.purple, c.green, c.orange],
          borderWidth: 1,
          borderRadius: 6,
        }],
      },
      options: {
        responsive: true, maintainAspectRatio: true, indexAxis: "y",
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (ctx) => ` ₹${ctx.parsed.x} Crore` } },
        },
        scales: {
          x: { ticks: { color: c.text, callback: (v) => `₹${v}Cr`, font: { size: 10 } }, grid: { color: c.grid } },
          y: { ticks: { color: c.text, font: { size: 11 } }, grid: { color: "transparent" } },
        },
      },
    });
  }
}

// ── UPDATE CHARTS WITH NEW DATA ───────────────────────────────────
function updateCharts(metadata) {
  // Market Chart
  if (charts.market) {
    const tam = metadata.market_size_crore || 2500;
    charts.market.data.datasets[0].data = [tam, Math.round(tam * 0.3), Math.round(tam * 0.075)];
    charts.market.update("active");
  }

  // Radar Chart
  if (charts.radar) {
    charts.radar.data.datasets[0].data = [
      metadata.innovation_score || 68,
      metadata.market_potential || 80,
      metadata.investment_readiness || 45,
      60, // execution (static for now)
      metadata.startup_score || 72,
      50, // team strength (static)
    ];
    charts.radar.update("active");
  }
}

// ── ANIMATE VALUE ─────────────────────────────────────────────────
function animateValue(elementId, start, end, duration = 1200, suffix = "") {
  const el = document.getElementById(elementId);
  if (!el) return;
  const startTime = performance.now();
  const update = (currentTime) => {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
    const current = Math.round(start + (end - start) * eased);
    el.textContent = current + suffix;
    if (progress < 1) requestAnimationFrame(update);
  };
  requestAnimationFrame(update);
}

function animateScoreRing(score) {
  const circumference = 2 * Math.PI * 50; // r=50
  const filled = (score / 100) * circumference;
  const circle = document.getElementById("scoreCircle");
  if (!circle) return;

  // Add gradient def
  const svg = circle.closest("svg");
  if (svg && !svg.querySelector("defs")) {
    const defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
    defs.innerHTML = `<linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#3b82f6" />
      <stop offset="100%" style="stop-color:#8b5cf6" />
    </linearGradient>`;
    svg.appendChild(defs);
    circle.setAttribute("stroke", "url(#scoreGradient)");
  }

  setTimeout(() => {
    circle.setAttribute("stroke-dasharray", `${filled} ${circumference}`);
  }, 200);
}

// ── UPDATE DASHBOARD ─────────────────────────────────────────────
function updateDashboard(metadata) {
  const m = metadata;

  // Main score
  const score = m.startup_score || 72;
  document.getElementById("mainScore").textContent = "--";
  animateValue("mainScore", 0, score, 1500);
  animateScoreRing(score);

  // KPI Values
  animateValue("kpiInnovationVal", 0, m.innovation_score || 68, 1200, "/100");
  animateValue("kpiMarketVal", 0, m.market_potential || 80, 1300, "/100");
  animateValue("kpiInvestmentVal", 0, m.investment_readiness || 45, 1400, "/100");

  // Risk level
  const riskEl = document.getElementById("kpiRiskVal");
  if (riskEl) {
    const risk = m.risk_level || "Medium";
    riskEl.textContent = risk;
    const riskColor = { Low: "#22c55e", Medium: "#f59e0b", High: "#ef4444" }[risk] || "#f59e0b";
    riskEl.style.color = riskColor;
  }

  // KPI bars (show them)
  document.querySelectorAll(".kpi-progress").forEach((p) => p.style.display = "block");
  setTimeout(() => {
    setBarWidth("kpiInnovationBar", m.innovation_score || 68);
    setBarWidth("kpiMarketBar", m.market_potential || 80);
    setBarWidth("kpiInvestmentBar", m.investment_readiness || 45);
    const riskPct = { Low: 25, Medium: 55, High: 85 }[m.risk_level] || 55;
    setBarWidth("kpiRiskBar", riskPct);
  }, 400);

  // Info cards
  document.getElementById("icBudget").textContent = m.estimated_budget_inr || "50-75 Lakhs";
  document.getElementById("icROI").textContent = `${m.estimated_roi_percent || 180}%`;
  document.getElementById("icTimeline").textContent = `${m.timeline_months || 18} Months`;

  // Profile
  document.getElementById("prName").textContent = m.startup_name || "Your Startup";
  document.getElementById("prIndustry").textContent = m.industry || "Technology";
  document.getElementById("prAudience").textContent = m.target_audience || "B2B & B2C";
  document.getElementById("prRevenue").textContent = m.revenue_model || "SaaS / Subscription";
  document.getElementById("prFunding").textContent = m.funding_stage || "Pre-Seed";
  document.getElementById("prCompetitors").textContent = `${m.competitors_count || 12}+ Players`;
  document.getElementById("marketSizeVal").textContent = `₹${m.market_size_crore || 2500}`;

  // Tags
  const tagsContainer = document.getElementById("tagsContainer");
  if (tagsContainer && m.key_tags) {
    tagsContainer.innerHTML = m.key_tags
      .map((tag) => `<span class="startup-tag">${tag}</span>`)
      .join("");
  }

  // Update charts
  updateCharts(m);
}

function setBarWidth(id, pct) {
  const el = document.getElementById(id);
  if (el) el.style.width = `${Math.min(pct, 100)}%`;
}

// ── ANALYZE STARTUP ───────────────────────────────────────────────
async function analyzeDashboard() {
  const ideaInput = document.getElementById("dashboardIdea");
  const analyzeBtn = document.getElementById("analyzeBtn");
  const idea = ideaInput?.value.trim();

  if (!idea) {
    showToast("Please enter your startup idea first.", "warning");
    ideaInput?.focus();
    return;
  }

  // Loading state
  analyzeBtn.disabled = true;
  analyzeBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analyzing with IBM Granite...';

  try {
    const response = await fetch("/api/dashboard/metadata", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ idea }),
    });

    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const data = await response.json();
    if (data.metadata) {
      updateDashboard(data.metadata);
      showToast("Dashboard updated with AI analysis!", "success");
    }
  } catch (err) {
    showToast(`Analysis error: ${err.message}`, "error");
    // Still show demo data
    updateDashboard({});
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.innerHTML = '<i class="bi bi-cpu me-2"></i>Analyze Startup Idea';
  }
}

// ── EXPORT DASHBOARD ─────────────────────────────────────────────
window.dashboardExport = async function (format) {
  const idea = document.getElementById("dashboardIdea")?.value || "Startup Blueprint";
  const content = `# Startup Dashboard Analysis\n\n**Idea:** ${idea}\n\n## KPI Summary\n\n- Startup Score: ${document.getElementById("mainScore")?.textContent}\n- Innovation Score: ${document.getElementById("kpiInnovationVal")?.textContent}\n- Market Potential: ${document.getElementById("kpiMarketVal")?.textContent}\n- Investment Readiness: ${document.getElementById("kpiInvestmentVal")?.textContent}\n- Risk Level: ${document.getElementById("kpiRiskVal")?.textContent}\n- Estimated Budget: ${document.getElementById("icBudget")?.textContent}\n- Estimated ROI: ${document.getElementById("icROI")?.textContent}\n- Timeline: ${document.getElementById("icTimeline")?.textContent}`;

  try {
    showToast(`Exporting dashboard as ${format.toUpperCase()}...`, "info");
    const response = await fetch(`/api/export/${format}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, title: "Dashboard Analysis" }),
    });

    if (!response.ok) throw new Error(await response.text());

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `dashboard_${Date.now()}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showToast(`Dashboard exported as ${format.toUpperCase()}!`, "success");
  } catch (err) {
    showToast(`Export error: ${err.message}`, "error");
  }
};

// ── SIDEBAR NAV ACTIVE STATE ──────────────────────────────────────
function initSidebarNav() {
  const navItems = document.querySelectorAll(".ds-nav-item");
  const sections = document.querySelectorAll(".dashboard-section");

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const id = entry.target.id;
          navItems.forEach((item) => {
            item.classList.toggle("active", item.getAttribute("href") === `#${id}`);
          });
        }
      });
    },
    { threshold: 0.3 }
  );

  sections.forEach((s) => observer.observe(s));
}

// ── INIT ─────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initCharts();
  initSidebarNav();

  // Show default demo values
  updateDashboard({});

  // Enter key in idea input
  document.getElementById("dashboardIdea")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      analyzeDashboard();
    }
  });
});
