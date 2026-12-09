// The Dallas Clearance Project - shared page code.
// Every number on the site comes from data/site.json, which src/site_data.py
// writes from our pipeline. This file computes nothing new: it only formats
// and places those numbers. An element like <span data-k="headline.latest_pct"
// data-f="pct1"></span> is filled with that value from the JSON.

const PAGES = [
  ["index.html", "Overview"],
  ["gaps.html", "The Gaps"],
  ["cleaning.html", "How We Cleaned It"],
  ["whatif.html", "What-If"],
  ["track.html", "What to Track"],
  ["use.html", "Use & Research"],
  ["sources.html", "Sources"],
];

const C = {
  ink: "#17171c", muted: "#5f5d58", rule: "#d9d2c3",
  hot: "#c2410c", hotSoft: "#f6d8c8", cool: "#0f6e78", coolSoft: "#cfe6e8",
  gold: "#a16207", gray: "#b8b1a3",
};

function get(obj, path) {
  return path.split(".").reduce((o, k) => (o == null ? o : o[k]), obj);
}

const FMT = {
  int: v => Math.round(v).toLocaleString("en-US"),
  pct: v => (v * 100).toFixed(1) + "%",        // a 0-1 share
  pct0: v => Math.round(v * 100) + "%",
  pct1: v => Number(v).toFixed(1) + "%",        // already a percent
  m: v => (v / 1e6).toFixed(1) + "M",           // millions
  r: v => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(2),
  p: v => (v < 0.001 ? "< 0.001" : v.toFixed(3)),
  dec3: v => Number(v).toFixed(3),
  signed1: v => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(1),
  raw: v => (Array.isArray(v) ? v.join(", ") : String(v)),
};

function fmt(v, f) {
  if (v == null) return "n/a";
  return (FMT[f] || FMT.raw)(v);
}

function bind(d, root = document) {
  root.querySelectorAll("[data-k]").forEach(el => {
    el.textContent = fmt(get(d, el.dataset.k), el.dataset.f);
  });
}

function chrome(d) {
  const here = location.pathname.split("/").pop() || "index.html";
  const bar = document.createElement("header");
  bar.className = "topbar";
  bar.innerHTML = `<div class="in">
      <a class="brand" href="index.html">Dallas <b>Clearance</b> Project</a>
      <nav class="nav">${PAGES.map(([href, label]) =>
        `<a href="${href}" class="${href === here ? "on" : ""}">${label}</a>`).join("")}</nav>
    </div>`;
  document.body.prepend(bar);

  const i = PAGES.findIndex(([href]) => href === here);
  const nextBox = document.querySelector(".next");
  if (nextBox && i >= 0) {
    const prev = PAGES[i - 1], next = PAGES[i + 1];
    nextBox.innerHTML =
      (prev ? `<a class="prev" href="${prev[0]}">← ${prev[1]}</a>` : "<span></span>") +
      (next ? `<a href="${next[0]}">Next: ${next[1]} →</a>` : "");
  }

  const foot = document.createElement("footer");
  foot.innerHTML = `<div class="in">
      <div><b>Forensic Four</b> · Peter, Utsab, David, Noel · ITSS/OPRE 3312</div>
      <div>Aggregate analysis only. No victim names. Associations, not causes.
      Data built ${d ? d.built : ""}.</div></div>`;
  document.body.append(foot);
}

// Chart.js defaults so every chart looks like it belongs to the site
function chartDefaults() {
  if (!window.Chart) return;
  Chart.defaults.font.family = "Inter, system-ui, sans-serif";
  Chart.defaults.font.size = 13;
  Chart.defaults.color = C.muted;
  Chart.defaults.borderColor = C.rule;
  Chart.defaults.plugins.legend.display = false;
  Chart.defaults.plugins.tooltip.backgroundColor = "#121a24";
  Chart.defaults.plugins.tooltip.padding = 10;
  Chart.defaults.plugins.tooltip.titleFont = { family: "JetBrains Mono", weight: "600" };
  Chart.defaults.maintainAspectRatio = false;
}

async function boot() {
  let d = null;
  try {
    d = await fetch("data/site.json", { cache: "no-store" }).then(r => r.json());
  } catch (e) {
    document.querySelector("main").insertAdjacentHTML("afterbegin",
      `<p class="honest"><b>Data not loaded</b>Open this site through a web server
       (python -m http.server -d site), not as a file.</p>`);
  }
  chrome(d);
  if (!d) return;
  window.D = d;
  bind(d);
  chartDefaults();
  if (typeof window.page === "function") window.page(d);
}

document.addEventListener("DOMContentLoaded", boot);
