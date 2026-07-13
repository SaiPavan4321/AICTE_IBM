/**
 * BlueprintAI – Shared JavaScript Utilities
 * Handles: Theme toggle, navbar scroll, toast notifications, animations
 */

// ── THEME MANAGEMENT ───────────────────────────────────────────────
const THEME_KEY = "blueprintai_theme";

function getTheme() {
  return localStorage.getItem(THEME_KEY) || "dark";
}

function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem(THEME_KEY, theme);
  updateThemeIcons(theme);
}

function updateThemeIcons(theme) {
  const isDark = theme === "dark";
  document.querySelectorAll("[id^='themeIcon'], #themeIconSidebar").forEach((el) => {
    el.className = isDark ? "bi bi-moon-stars-fill" : "bi bi-sun-fill";
  });
}

function toggleTheme() {
  const current = getTheme();
  setTheme(current === "dark" ? "light" : "dark");
}

// ── TOAST NOTIFICATIONS ─────────────────────────────────────────────
function showToast(message, variant = "info") {
  const toastEl = document.getElementById("appToast");
  const toastMsg = document.getElementById("toastMsg");
  if (!toastEl || !toastMsg) return;

  toastMsg.textContent = message;
  toastEl.className = "toast align-items-center text-white border-0";

  const bg = {
    success: "bg-success",
    error: "bg-danger",
    warning: "bg-warning",
    info: "bg-primary",
  }[variant] || "bg-primary";

  toastEl.classList.add(bg);

  const toast = bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 3000 });
  toast.show();
}

// ── COPY TO CLIPBOARD ───────────────────────────────────────────────
async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(text);
    showToast("Copied to clipboard!", "success");
  } catch {
    // Fallback for older browsers
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
    showToast("Copied to clipboard!", "success");
  }
}

// ── NAVBAR SCROLL EFFECT ─────────────────────────────────────────────
function initNavbarScroll() {
  const nav = document.getElementById("mainNav");
  if (!nav) return;
  const onScroll = () => {
    nav.classList.toggle("scrolled", window.scrollY > 20);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
}

// ── SMOOTH SCROLL FOR ANCHOR LINKS ───────────────────────────────────
function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach((a) => {
    a.addEventListener("click", (e) => {
      const target = document.querySelector(a.getAttribute("href"));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });
}

// ── EXAMPLE PROMPT CLICK (landing page) ─────────────────────────────
function setExamplePrompt(el) {
  const text = el.textContent.replace(/^[💡🏥📚]\s*/, "").replace(/^[""]|[""]$/g, "");
  window.location.href = `/chat?idea=${encodeURIComponent(text)}`;
}

// ── INIT ─────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  // Apply saved theme
  setTheme(getTheme());

  // Theme toggle buttons
  document.querySelectorAll(
    "#themeToggle, #themeToggleSidebar, #themeToggleBtn"
  ).forEach((btn) => {
    btn && btn.addEventListener("click", toggleTheme);
  });

  initNavbarScroll();
  initSmoothScroll();
});
