// The Dallas Clearance Project - shared page code.
// Every number on the site comes from data/site.json, which src/site_data.py
// writes from our pipeline. This file computes nothing new: it only formats
// and places those numbers. An element like <span data-k="headline.latest_pct"
// data-f="pct1"></span> is filled with that value from the JSON.

const PAGES = [
  ["index.html", "The Story"],
  ["gaps.html", "The Gaps"],
  ["cleaning.html", "How We Cleaned It"],
  ["whatif.html", "What-If"],
  ["track.html", "What Dallas Should Track"],
  ["use.html", "Using This"],
  ["sources.html", "Sources"],
];

const C = {
  ink: "#111111", body: "#262626", muted: "#6b6b6b", rule: "#e2e2e2",
  red: "#b3261e", redWash: "#f7e3e1", gray: "#c9c9c9", mid: "#8a8a8a",
};

function get(obj, path) {
  return path.split(".").reduce((o, k) => (o == null ? o : o[k]), obj);
}

const FMT = {
  int: v => Math.round(v).toLocaleString("en-US"),
  pct: v => (v * 100).toFixed(1) + "%",        // a 0-1 share
  pct0: v => Math.round(v * 100) + "%",
  pct1: v => Number(v).toFixed(1) + "%",        // already a percent
  pctr: v => Math.round(v) + "%",               // already a percent, rounded
  m: v => (v / 1e6).toFixed(1) + " million",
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
  const head = document.createElement("header");
  head.className = "masthead";
  head.innerHTML = `<div class="top">
      <a class="brand" href="index.html">The Dallas Clearance Project</a>
      <div class="dateline">Forensic Four · ITSS/OPRE 3312 · December 2026</div>
    </div>
    <nav class="nav">${PAGES.map(([href, label]) =>
      `<a href="${href}" class="${href === here ? "on" : ""}">${label}</a>`).join("")}</nav>`;
  document.body.prepend(head);

  const i = PAGES.findIndex(([href]) => href === here);
  const pager = document.querySelector(".pager");
  if (pager && i >= 0) {
    const prev = PAGES[i - 1], next = PAGES[i + 1];
    pager.innerHTML =
      (prev ? `<a href="${prev[0]}"><span>Previous</span>${prev[1]}</a>` : "") +
      (next ? `<a class="n" href="${next[0]}"><span>Next</span>${next[1]}</a>` : "");
  }

  const foot = document.createElement("footer");
  foot.innerHTML = `<div class="in">
      <div><b>Forensic Four</b>: Peter, Utsab, David and Noel</div>
      <div>Aggregate data only. No victim names. Every finding is an association, not a cause.
      Numbers built ${d ? d.built : ""} by <code>src/site_data.py</code>.</div></div>`;
  document.body.append(foot);
}

// Draws short notes straight onto a chart, newspaper style.
// options.plugins.notes = { items: [{ ds, i, text, dx, dy, align }] }
const notesPlugin = {
  id: "notes",
  afterDatasetsDraw(chart, _args, opts) {
    const notes = opts && opts.items;
    if (!Array.isArray(notes) || chart.width < 520) return;   // too cramped on phones
    const { ctx } = chart;
    ctx.save();
    for (const n of notes) {
      const pt = chart.getDatasetMeta(n.ds ?? 0).data[n.i];
      if (!pt) continue;
      const x = pt.x, y = pt.y, tx = x + (n.dx ?? 0), ty = y + (n.dy ?? -30);
      ctx.strokeStyle = C.ink; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x, y + Math.sign(ty - y) * 4); ctx.lineTo(tx, ty); ctx.stroke();
      ctx.fillStyle = C.ink; ctx.textAlign = n.align ?? "center";
      ctx.textBaseline = ty < y ? "bottom" : "top";
      const lines = String(n.text).split("\n");
      lines.forEach((line, k) => {
        ctx.font = (k === 0 ? "700 " : "400 ") + "13px 'Libre Franklin', Arial, sans-serif";
        const off = ty < y ? -(lines.length - 1 - k) * 16 - 3 : k * 16 + 3;
        // a white plate behind the words so the line never runs through them
        const w = ctx.measureText(line).width;
        const left = ctx.textAlign === "left" ? tx : ctx.textAlign === "right" ? tx - w : tx - w / 2;
        const top = ctx.textBaseline === "bottom" ? ty + off - 15 : ty + off - 1;
        ctx.fillStyle = "rgba(255,255,255,.9)";
        ctx.fillRect(left - 3, top, w + 6, 17);
        ctx.fillStyle = C.ink;
        ctx.fillText(line, tx, ty + off);
      });
    }
    ctx.restore();
  },
};

function chartDefaults() {
  if (!window.Chart) return;
  Chart.register(notesPlugin);
  Chart.defaults.font.family = "'Libre Franklin', Arial, sans-serif";
  Chart.defaults.font.size = 13;
  Chart.defaults.color = C.muted;
  Chart.defaults.borderColor = C.rule;
  Chart.defaults.plugins.legend.display = false;
  Chart.defaults.plugins.tooltip.backgroundColor = "#111";
  Chart.defaults.plugins.tooltip.padding = 10;
  Chart.defaults.plugins.tooltip.cornerRadius = 2;
  Chart.defaults.plugins.tooltip.titleFont = { weight: "700" };
  Chart.defaults.maintainAspectRatio = false;
  Chart.defaults.layout = { padding: { top: 8 } };
  Chart.defaults.scale.grid.drawTicks = false;
  Chart.defaults.scale.border = { display: false };
}

async function boot() {
  let d = null;
  try {
    d = await fetch("data/site.json", { cache: "no-store" }).then(r => r.json());
  } catch (e) {
    document.querySelector("article").insertAdjacentHTML("afterbegin",
      `<p class="note"><b>Data not loaded</b>Open this site through a web server
       (python -m http.server -d site), not as a file.</p>`);
  }
  chrome(d);
  if (!d) return;
  window.D = d;
  bind(d);
  chartDefaults();
  if (document.fonts) await document.fonts.ready;   // so chart notes use the right font
  if (typeof window.page === "function") window.page(d);
}

document.addEventListener("DOMContentLoaded", boot);
