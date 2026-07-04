// ---------- Uhr ----------
function tickClock() {
  const el = document.getElementById("clock");
  el.textContent = new Date().toLocaleTimeString("de-DE");
}
setInterval(tickClock, 1000);
tickClock();

// ---------- Scroll Reveal ----------
const revealEls = document.querySelectorAll(".reveal");
const io = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (e.isIntersecting) {
      e.target.classList.add("in");
      io.unobserve(e.target);
    }
  });
}, { threshold: 0.1 });
// ---------- Quicklaunch: kein toter Klick bei offline Diensten ----------
let toastTimer = null;
function showToast(msg) {
  let toast = document.getElementById("toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "toast";
    toast.style.cssText = "position:fixed;bottom:24px;left:50%;transform:translateX(-50%);" +
      "background:#17171a;border:1px solid rgba(255,255,255,0.16);color:#f0ede7;" +
      "padding:10px 18px;border-radius:8px;font-size:13px;z-index:99;opacity:0;transition:opacity .2s ease;" +
      "font-family:ui-monospace,monospace;";
    document.body.appendChild(toast);
  }
  toast.textContent = msg;
  toast.style.opacity = "1";
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.style.opacity = "0"; }, 2500);
}

document.getElementById("quicklaunch").addEventListener("click", (e) => {
  const btn = e.target.closest(".qbtn");
  if (!btn) return;
  if (btn.classList.contains("disabled")) {
    e.preventDefault();
    showToast(`${btn.querySelector(".qname")?.textContent || "Dienst"} ist gerade offline`);
  }
});

revealEls.forEach((el, i) => {
  el.style.transitionDelay = `${i * 90}ms`;
  io.observe(el);
});

// ---------- Canvas Partikel-Hintergrund ----------
const canvas = document.getElementById("bg-canvas");
const ctx = canvas.getContext("2d");
let W, H, particles;

function resize() {
  W = canvas.width = window.innerWidth;
  H = canvas.height = window.innerHeight;
}
window.addEventListener("resize", resize);
resize();

function initParticles() {
  particles = Array.from({ length: 70 }, () => ({
    x: Math.random() * W,
    y: Math.random() * H,
    vx: (Math.random() - 0.5) * 0.25,
    vy: (Math.random() - 0.5) * 0.25,
    r: Math.random() * 1.6 + 0.4,
  }));
}
initParticles();

let scrollFactor = 0;
window.addEventListener("scroll", () => {
  scrollFactor = Math.min(window.scrollY / 800, 1);
});

function drawParticles() {
  ctx.clearRect(0, 0, W, H);
  const dim = 1 - scrollFactor * 0.5;

  for (const p of particles) {
    p.x += p.vx; p.y += p.vy;
    if (p.x < 0 || p.x > W) p.vx *= -1;
    if (p.y < 0 || p.y > H) p.vy *= -1;
  }

  ctx.strokeStyle = `rgba(124,92,255,${0.12 * dim})`;
  ctx.lineWidth = 1;
  for (let i = 0; i < particles.length; i++) {
    for (let j = i + 1; j < particles.length; j++) {
      const a = particles[i], b = particles[j];
      const dx = a.x - b.x, dy = a.y - b.y;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < 140) {
        ctx.globalAlpha = (1 - dist / 140) * dim;
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.stroke();
      }
    }
  }
  ctx.globalAlpha = 1;

  for (const p of particles) {
    ctx.beginPath();
    ctx.fillStyle = `rgba(34,211,238,${0.7 * dim})`;
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    ctx.fill();
  }

  requestAnimationFrame(drawParticles);
}
drawParticles();

// ---------- Charts ----------
Chart.defaults.color = "#8891a7";
Chart.defaults.font.family = "Inter, sans-serif";
Chart.defaults.font.size = 10;

function makeLineChart(ctx2d, label, color) {
  return new Chart(ctx2d, {
    type: "line",
    data: {
      labels: [],
      datasets: [{
        label,
        data: [],
        borderColor: color,
        backgroundColor: color.replace(")", ",0.15)").replace("rgb", "rgba"),
        fill: true,
        tension: 0.35,
        pointRadius: 0,
        borderWidth: 2,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 400 },
      scales: {
        x: { display: false },
        y: { grid: { color: "rgba(255,255,255,0.05)" }, ticks: { maxTicksLimit: 4 } },
      },
      plugins: { legend: { display: false } },
    },
  });
}

const vramChart = makeLineChart(document.getElementById("chart-vram"), "VRAM MB", "rgb(124,92,255)");
const ramChart = makeLineChart(document.getElementById("chart-ram"), "RAM GB", "rgb(34,211,238)");
const gpuChart = makeLineChart(document.getElementById("chart-gpu"), "GPU %", "rgb(52,211,153)");

// ---------- Agent Office Definitionen ----------
function buildAgentCards(data) {
  const { ollama, docker, sd_api, vault } = data.latest;
  const dockerMap = {};
  (docker || []).forEach((c) => (dockerMap[c.name] = c));

  const cards = [
    {
      icon: "/static/agents/ollama-core.png",
      name: "Ollama Core",
      role: "Lokale Inferenz-Engine",
      online: ollama.online,
      metric: ollama.loaded.length ? ollama.loaded.join(", ") : "kein Modell geladen",
      sub: `${ollama.installed.length} Modelle installiert`,
    },
    {
      icon: "/static/agents/open-webui.png",
      name: "Open WebUI",
      role: "Chat-Gateway",
      online: !!dockerMap["open-webui"]?.healthy,
      metric: dockerMap["open-webui"]?.status || "offline",
      sub: "localhost:3000",
    },
    {
      icon: "/static/agents/n8n.png",
      name: "n8n Automation",
      role: "Workflow-Engine",
      online: !!dockerMap["n8n"],
      metric: dockerMap["n8n"]?.status || "offline",
      sub: "localhost:5678",
    },
    {
      icon: "/static/agents/image-studio.png",
      name: "Image Studio",
      role: "SD-Turbo Bildgenerierung",
      online: sd_api.status === "ok",
      metric: sd_api.status === "ok" ? `Modell auf ${sd_api.device}` : "startet / offline",
      sub: "localhost:7860",
    },
    {
      icon: "/static/agents/second-brain.png",
      name: "Second Brain",
      role: "Obsidian Vault",
      online: true,
      metric: `${vault.total_notes} Notizen`,
      sub: `zuletzt: ${vault.last_export || "–"}`,
    },
    {
      svg: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/></svg>`,
      name: "Claude Code",
      role: "Cloud-Reasoning",
      online: true,
      metric: `${vault.claude_code_notes} Sessions geloggt`,
      sub: `zuletzt: ${vault.claude_code_last || "–"}`,
    },
  ];

  const grid = document.getElementById("office-grid");
  grid.innerHTML = cards.map((c) => `
    <div class="agent-card">
      <div class="desk">${c.icon ? `<img src="${c.icon}" alt="${c.name}" />` : c.svg}<span class="status-ring ${c.online ? "on" : "off"}"></span></div>
      <h3>${c.name}</h3>
      <div class="role">${c.role}</div>
      <div class="metric">${c.metric}</div>
      <div class="metric-sub">${c.sub}</div>
    </div>
  `).join("");

  // Quicklaunch-Buttons: Status/Disabled anhand echter Erreichbarkeit
  const serviceOnline = {
    "open-webui": !!dockerMap["open-webui"]?.healthy,
    "n8n": !!dockerMap["n8n"],
    "sd-api": sd_api.status === "ok",
    "obsidian": !!data.latest.obsidian_open,
  };
  document.querySelectorAll(".qbtn[data-service]").forEach((btn) => {
    const online = serviceOnline[btn.dataset.service];
    btn.classList.toggle("disabled", !online);
    const statusEl = btn.querySelector(".qstatus");
    if (statusEl) statusEl.textContent = online ? "online" : "offline";
  });
}

function buildBrainStats(vault) {
  const box = document.getElementById("brain-stats");
  const items = [
    { num: vault.total_notes, lbl: "Notizen gesamt" },
    { num: vault.claude_ai_notes, lbl: "Claude.ai Verlauf" },
    { num: vault.claude_code_notes, lbl: "Claude Code Sessions" },
    { num: vault.last_export || "–", lbl: "letzter Import" },
  ];
  box.innerHTML = items.map((i) => `
    <div class="brain-box">
      <div class="num">${i.num}</div>
      <div class="lbl">${i.lbl}</div>
    </div>
  `).join("");
}

// ---------- Poll Backend ----------
async function poll() {
  try {
    const res = await fetch("/api/stats");
    const data = await res.json();
    const { history, latest } = data;

    document.getElementById("updated-at").textContent = latest.updated_at || "–";

    const globalOk = latest.ollama?.online;
    document.getElementById("global-status").style.background = globalOk ? "#34d399" : "#f87171";

    if (latest.gpu) {
      document.getElementById("vram-label").textContent =
        `${Math.round(latest.gpu.vram_used_mb)} / ${Math.round(latest.gpu.vram_total_mb)} MB`;
      document.getElementById("gpu-label").textContent = `${latest.gpu.util_pct}%`;
    }
    if (latest.ram) {
      document.getElementById("ram-label").textContent =
        `${latest.ram.used_gb} / ${latest.ram.total_gb} GB`;
    }

    vramChart.data.labels = history.t;
    vramChart.data.datasets[0].data = history.vram_used;
    vramChart.update();

    ramChart.data.labels = history.t;
    ramChart.data.datasets[0].data = history.ram_used;
    ramChart.update();

    gpuChart.data.labels = history.t;
    gpuChart.data.datasets[0].data = history.gpu_util;
    gpuChart.update();

    buildAgentCards(data);
    buildBrainStats(latest.vault);
  } catch (e) {
    console.error("Poll fehlgeschlagen", e);
  }
}
poll();
setInterval(poll, 4000);
