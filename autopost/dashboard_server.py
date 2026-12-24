"""Luxury Local Server for the YouTube 3-Channel Daily Command Center.

Serves an obsidian-and-gold executive dashboard on http://127.0.0.1:8744 with:
  - GET  /                  Luxury glassmorphic Command Center UI
  - GET  /api/data          Latest merged live + private YouTube Analytics JSON
  - POST /api/refresh       Pulls fresh live YouTube Data + Analytics across all 3 channels
  - GET  /api/brief         Plain-text daily brief for Antigravity
  - POST /api/checklist     Persists daily pre-production checklist state
  - POST /api/policy-check  Runs strict YouTube 2026-2027 compliance check on autopost/queue.json

Usage:
    python autopost/dashboard_server.py            # start server on http://127.0.0.1:8744
    python autopost/dashboard_server.py --open     # start server and open in default browser
    python autopost/dashboard_server.py --port 8744
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
AUTOPOST_DIR = Path(__file__).resolve().parent
if str(AUTOPOST_DIR) not in sys.path:
    sys.path.insert(0, str(AUTOPOST_DIR))

import analytics_sync  # noqa: E402
import dashboard as dash  # noqa: E402
import policy  # noqa: E402
import post  # noqa: E402

TZ = ZoneInfo("Europe/Tirane")
REPORTS_DIR = ROOT / "reports"
ANALYTICS_JSON = REPORTS_DIR / "youtube_analytics_report.json"
CHECKLIST_JSON = REPORTS_DIR / "checklist_state.json"

_LOCK = threading.Lock()
_CACHE: dict[str, Any] = {"data": None, "brief": ""}


def _find_seed_json() -> Path | None:
    if ANALYTICS_JSON.exists():
        return ANALYTICS_JSON
    brain_glob = list(Path.home().glob(".gemini/antigravity/brain/*/scratch/analytics/youtube_analytics_report.json"))
    if brain_glob:
        brain_glob.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return brain_glob[0]
    return None


def _load_or_refresh(*, force_refresh: bool = False, login_path: str | None = None) -> tuple[dict[str, Any], str]:
    with _LOCK:
        if not force_refresh and _CACHE["data"] is not None:
            return _CACHE["data"], _CACHE["brief"]
        if force_refresh:
            analytics = analytics_sync.sync_all(login_path=login_path, out_dir=REPORTS_DIR)
        else:
            seed = _find_seed_json()
            if seed is not None:
                analytics = json.loads(seed.read_text(encoding="utf-8"))
            else:
                analytics = analytics_sync.sync_all(login_path=login_path, out_dir=REPORTS_DIR)
        data = dash.build_dashboard_data(analytics)
        brief = dash.render_daily_brief_text(data)
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        (REPORTS_DIR / "daily_brief.txt").write_text(brief, encoding="utf-8")
        _CACHE["data"] = data
        _CACHE["brief"] = brief
        return data, brief


def _load_checklist() -> dict[str, bool]:
    today = dt.datetime.now(TZ).strftime("%Y-%m-%d")
    if CHECKLIST_JSON.exists():
        try:
            raw = json.loads(CHECKLIST_JSON.read_text(encoding="utf-8"))
            if raw.get("date") == today:
                return raw.get("checks", {})
        except Exception:
            pass
    return {}


def _save_checklist(checks: dict[str, bool]) -> None:
    today = dt.datetime.now(TZ).strftime("%Y-%m-%d")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    CHECKLIST_JSON.write_text(json.dumps({"date": today, "checks": checks}, indent=2), encoding="utf-8")


LUXURY_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AUTOPOST · Executive 3-Channel Command Suite</title>
<style>
  :root {
    --bg: #06080f;
    --bg-grad-1: rgba(212, 175, 55, 0.11);
    --bg-grad-2: rgba(56, 189, 248, 0.08);
    --bg-grad-3: rgba(16, 185, 129, 0.07);
    --glass: rgba(14, 19, 32, 0.78);
    --glass-2: rgba(21, 28, 46, 0.72);
    --glass-hover: rgba(26, 35, 58, 0.88);
    --border: rgba(212, 175, 55, 0.18);
    --border-soft: rgba(148, 163, 184, 0.14);
    --fg: #f5f2ea;
    --muted: #98a2b3;
    --gold: #e5c158;
    --gold-deep: #b88a28;
    --gold-glow: rgba(229, 193, 88, 0.25);
    --sapphire: #56ccf2;
    --emerald: #34d399;
    --amber: #f5b942;
    --crimson: #fb7185;
    --shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
  }
  body.ivory {
    --bg: #f6f3ec;
    --bg-grad-1: rgba(184, 138, 40, 0.10);
    --bg-grad-2: rgba(2, 132, 199, 0.06);
    --bg-grad-3: rgba(5, 150, 105, 0.06);
    --glass: rgba(255, 253, 248, 0.88);
    --glass-2: rgba(247, 242, 232, 0.9);
    --glass-hover: rgba(255, 255, 255, 0.98);
    --border: rgba(168, 130, 48, 0.26);
    --border-soft: rgba(15, 23, 42, 0.10);
    --fg: #14171f;
    --muted: #5a6375;
    --gold: #a7781c;
    --gold-deep: #855c0f;
    --gold-glow: rgba(167, 120, 28, 0.18);
    --sapphire: #0284c7;
    --emerald: #059669;
    --amber: #c27803;
    --crimson: #e11d48;
    --shadow: 0 18px 42px rgba(20, 23, 31, 0.08);
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; min-height: 100%; }
  body {
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background:
      radial-gradient(900px 500px at 12% -5%, var(--bg-grad-1), transparent 60%),
      radial-gradient(800px 500px at 90% 0%, var(--bg-grad-2), transparent 55%),
      radial-gradient(700px 500px at 50% 105%, var(--bg-grad-3), transparent 60%),
      var(--bg);
    color: var(--fg);
    font-size: 14px;
    line-height: 1.5;
    letter-spacing: -0.005em;
  }
  .serif { font-family: Georgia, "Times New Roman", "Playfair Display", serif; }
  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
  .shell { max-width: 1380px; margin: 0 auto; padding: 26px 24px 64px; }

  /* Executive Header */
  .hero {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 18px;
    padding: 22px 26px; border-radius: 20px;
    background: var(--glass); backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
    border: 1px solid var(--border); box-shadow: var(--shadow);
    margin-bottom: 20px; position: relative; overflow: hidden;
  }
  .hero::before {
    content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
    background: linear-gradient(90deg, transparent, var(--gold), transparent);
    opacity: 0.85;
  }
  .eyebrow {
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 11px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase;
    color: var(--gold); margin-bottom: 6px;
  }
  .dot-live {
    width: 8px; height: 8px; border-radius: 50%; background: var(--emerald);
    box-shadow: 0 0 12px var(--emerald); animation: pulse 2s infinite;
  }
  @keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .45; transform: scale(.82); } }
  .hero h1 { margin: 0; font-size: 28px; font-weight: 700; letter-spacing: -0.02em; }
  .hero-sub { color: var(--muted); font-size: 12.5px; margin-top: 4px; }

  .actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  .btn {
    display: inline-flex; align-items: center; gap: 7px;
    padding: 10px 16px; border-radius: 12px; font-size: 12.5px; font-weight: 600;
    border: 1px solid var(--border-soft); background: var(--glass-2); color: var(--fg);
    cursor: pointer; transition: all .18s ease;
  }
  .btn:hover { border-color: var(--gold); transform: translateY(-1px); background: var(--glass-hover); }
  .btn:disabled { opacity: 0.55; cursor: wait; transform: none; }
  .btn.gold {
    background: linear-gradient(135deg, #f3d57a 0%, #c8982e 100%);
    color: #141006; border-color: rgba(255,235,160,0.65);
    box-shadow: 0 8px 24px var(--gold-glow);
  }
  .btn.gold:hover { filter: brightness(1.06); }

  /* Alerts */
  .alerts { display: grid; gap: 10px; margin-bottom: 18px; }
  .alert-box {
    display: flex; align-items: flex-start; gap: 12px; padding: 13px 16px; border-radius: 14px;
    background: rgba(251, 113, 133, 0.09); border: 1px solid rgba(251, 113, 133, 0.34);
    backdrop-filter: blur(12px); font-size: 13px;
  }
  .alert-box.warn { background: rgba(245, 185, 66, 0.09); border-color: rgba(245, 185, 66, 0.34); }
  .alert-tag {
    font-size: 10px; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase;
    padding: 3px 8px; border-radius: 999px; background: rgba(251, 113, 133, 0.22); color: var(--crimson);
    flex-shrink: 0; margin-top: 2px;
  }
  .alert-box.warn .alert-tag { background: rgba(245, 185, 66, 0.22); color: var(--amber); }

  /* Tabs */
  .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }
  .tab {
    padding: 9px 18px; border-radius: 999px; font-size: 13px; font-weight: 600;
    border: 1px solid var(--border-soft); background: var(--glass); color: var(--muted);
    cursor: pointer; transition: all .18s ease;
  }
  .tab:hover { border-color: var(--gold); color: var(--fg); }
  .tab.active {
    background: linear-gradient(135deg, rgba(229,193,88,0.22), rgba(229,193,88,0.08));
    color: var(--gold); border-color: var(--gold);
    box-shadow: 0 0 22px var(--gold-glow);
  }

  /* Grid & Cards */
  .grid { display: grid; gap: 16px; }
  .g4 { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
  .g3 { grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); }
  .g2 { grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); }
  .card {
    background: var(--glass); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-soft); border-radius: 18px; padding: 20px;
    box-shadow: var(--shadow); transition: border-color .2s ease, transform .2s ease;
  }
  .card.gold-rim { border-color: var(--border); }
  .card.clickable { cursor: pointer; }
  .card.clickable:hover { border-color: var(--gold); transform: translateY(-2px); }
  .card-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 14px; }
  .card-title { font-size: 15px; font-weight: 700; margin: 0; letter-spacing: -0.01em; }
  .kpi-lbl { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); }
  .kpi-val { font-size: 32px; font-weight: 800; font-variant-numeric: tabular-nums; margin-top: 6px; letter-spacing: -0.03em; }
  .kpi-sub { font-size: 12px; color: var(--muted); margin-top: 4px; }

  .pill {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; letter-spacing: 0.03em;
  }
  .pill.green { background: rgba(52, 211, 153, 0.16); color: var(--emerald); border: 1px solid rgba(52, 211, 153, 0.3); }
  .pill.amber { background: rgba(245, 185, 66, 0.16); color: var(--amber); border: 1px solid rgba(245, 185, 66, 0.32); }
  .pill.red { background: rgba(251, 113, 133, 0.16); color: var(--crimson); border: 1px solid rgba(251, 113, 133, 0.32); }
  .pill.blue { background: rgba(86, 204, 242, 0.14); color: var(--sapphire); border: 1px solid rgba(86, 204, 242, 0.28); }
  .pill.gold { background: rgba(229, 193, 88, 0.16); color: var(--gold); border: 1px solid rgba(229, 193, 88, 0.35); }

  .progress-wrap { margin-top: 12px; }
  .progress-row { display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); margin-bottom: 5px; }
  .bar-bg { height: 7px; border-radius: 999px; background: rgba(148, 163, 184, 0.15); overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 999px; transition: width .5s ease; }

  .rule {
    padding: 10px 13px; border-radius: 12px; background: var(--glass-2);
    border: 1px solid var(--border-soft); font-size: 12.5px; margin-bottom: 8px;
  }
  .rule:last-child { margin-bottom: 0; }

  .check-item {
    display: flex; align-items: flex-start; gap: 11px; padding: 10px 0;
    border-bottom: 1px solid var(--border-soft); cursor: pointer; font-size: 13px;
  }
  .check-item:last-child { border-bottom: 0; }
  .check-item input { margin-top: 3px; accent-color: var(--gold); width: 15px; height: 15px; cursor: pointer; }
  .check-item.done span { text-decoration: line-through; opacity: 0.55; }

  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th {
    text-align: left; font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.09em;
    color: var(--muted); padding: 10px 8px; border-bottom: 1px solid var(--border);
  }
  td { padding: 11px 8px; border-bottom: 1px solid var(--border-soft); vertical-align: middle; }
  tr:last-child td { border-bottom: 0; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  a { color: var(--fg); text-decoration: none; border-bottom: 1px dotted var(--border); }
  a:hover { color: var(--gold); border-bottom-color: var(--gold); }

  svg { width: 100%; height: auto; display: block; }
  .toast {
    position: fixed; bottom: 24px; right: 24px; z-index: 99;
    padding: 12px 18px; border-radius: 12px; font-size: 13px; font-weight: 700;
    background: linear-gradient(135deg, #f3d57a, #c8982e); color: #141006;
    box-shadow: 0 14px 36px rgba(0,0,0,0.45); display: none;
  }
  .sched-list { list-style: none; padding: 0; margin: 0; display: grid; gap: 9px; }
  .sched-item {
    display: flex; align-items: flex-start; gap: 10px; padding: 10px 12px;
    border-radius: 12px; background: var(--glass-2); border: 1px solid var(--border-soft); font-size: 12.5px;
  }
  .sched-item.flagged { border-color: rgba(251,113,133,0.48); background: rgba(251,113,133,0.08); }
  .ring-grid { display: flex; gap: 14px; align-items: center; margin-top: 10px; }
</style>
</head>
<body>
<div class="shell">
  <header class="hero">
    <div>
      <div class="eyebrow"><span class="dot-live"></span> LIVE LOCAL SERVER · PORT 8744</div>
      <h1 class="serif">YouTube 3-Channel Executive Command Suite</h1>
      <div class="hero-sub" id="meta-line">Connecting to live YouTube Analytics...</div>
    </div>
    <div class="actions">
      <button class="btn gold" id="btn-refresh" onclick="refreshLive()">↻ Refresh Live YouTube Data</button>
      <button class="btn" id="btn-policy" onclick="runPolicy()">✓ Policy Gate Check</button>
      <button class="btn" onclick="copyBrief()">⧉ Copy Daily Brief</button>
      <button class="btn" onclick="toggleTheme()">◐ Obsidian / Ivory</button>
    </div>
  </header>

  <div class="alerts" id="global-alerts"></div>
  <nav class="tabs" id="tabs"></nav>
  <main id="view"></main>
</div>
<div class="toast" id="toast"></div>

<script>
let DATA = null;
let BRIEF = "";
let CHECKS = {};
let activeTab = "overview";

const CH_COLORS = {
  "what-if-lab": "#56ccf2",
  "how-they-profit": "#34d399",
  "forgotten-lab": "#e5c158"
};

const CHECKLIST_ITEMS = [
  "Review Red Alerts above (0-View Shelf Freeze on Business + Dec 25 Studio knife title on THE Archive).",
  "Confirm GitHub PR fix/monetization-and-growth-v2 is merged so Dec 26–27 staggered queue + Sunday long-form run.",
  "Select ONLY winning formats today (22–32s full-screen or Option 1 Pixar 3D keyframes — zero static card boxes).",
  "Pass the 0–2s Hook Test: instant visual contrast or paradox with zero intro filler.",
  "Run Policy Gate Check (≤2 Shorts/day/channel, ≥30m cross-channel stagger, unique opening templates, zero macabre titles)."
];

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
function fmt(n) { return n == null ? "—" : Number(n).toLocaleString(); }
function toast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.style.display = "block";
  clearTimeout(window._tt);
  window._tt = setTimeout(() => t.style.display = "none", 2800);
}
function toggleTheme() {
  document.body.classList.toggle("ivory");
  localStorage.setItem("yt_suite_theme", document.body.classList.contains("ivory") ? "ivory" : "obsidian");
}
if (localStorage.getItem("yt_suite_theme") === "ivory") document.body.classList.add("ivory");

function healthPill(h) {
  if (h === "healthy") return '<span class="pill green">● HEALTHY</span>';
  if (h === "watch") return '<span class="pill amber">● WATCH</span>';
  return '<span class="pill red">● ACTION NEEDED</span>';
}
function apvPill(v) {
  if (v == null) return '<span class="pill blue">Live (48h lag)</span>';
  const cls = v >= 85 ? "green" : v >= 60 ? "amber" : "red";
  return `<span class="pill ${cls}">${Number(v).toFixed(0)}% APV</span>`;
}

async function loadInitial() {
  const res = await fetch("/api/data");
  const payload = await res.json();
  DATA = payload.data;
  BRIEF = payload.brief;
  CHECKS = payload.checks || {};
  render();
}

async function refreshLive() {
  const btn = document.getElementById("btn-refresh");
  btn.disabled = true; btn.textContent = "↻ Syncing 3 YouTube Channels...";
  try {
    const res = await fetch("/api/refresh", { method: "POST" });
    const payload = await res.json();
    if (!res.ok) throw new Error(payload.error || "Refresh failed");
    DATA = payload.data; BRIEF = payload.brief;
    render();
    toast("Synced fresh live YouTube numbers across all 3 channels!");
  } catch (e) {
    toast("Refresh error: " + e.message);
  } finally {
    btn.disabled = false; btn.textContent = "↻ Refresh Live YouTube Data";
  }
}

async function runPolicy() {
  const btn = document.getElementById("btn-policy");
  btn.disabled = true; btn.textContent = "Checking...";
  try {
    const res = await fetch("/api/policy-check", { method: "POST" });
    const r = await res.json();
    if (r.ok) toast(`Policy Gate PASSED (${r.count} queued videos compliant)`);
    else toast("Policy Gate BLOCKED: " + (r.errors?.[0] || "Check queue"));
  } catch (e) {
    toast("Policy check error: " + e.message);
  } finally {
    btn.disabled = false; btn.textContent = "✓ Policy Gate Check";
  }
}

function copyBrief() {
  navigator.clipboard.writeText(BRIEF).then(() => toast("Daily brief copied — paste it straight into Antigravity!"));
}

async function toggleCheck(idx) {
  CHECKS[idx] = !CHECKS[idx];
  render();
  await fetch("/api/checklist", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ checks: CHECKS })
  });
}

function renderDailySVG(channels) {
  const days = (channels[0]?.daily_28d || []).slice(-14).map(d => d.date);
  if (!days.length) return '<div class="kpi-sub">No daily chart data yet.</div>';
  const W = 740, H = 230, p = { l: 50, r: 18, t: 18, b: 30 };
  const maxY = Math.max(100, ...channels.flatMap(c => (c.daily_28d || []).slice(-14).map(d => d.views)));
  const xAt = i => p.l + (i / Math.max(1, days.length - 1)) * (W - p.l - p.r);
  const yAt = v => H - p.b - (v / maxY) * (H - p.t - p.b);

  let defs = "<defs>";
  channels.forEach(c => {
    const col = CH_COLORS[c.slug] || "#e5c158";
    defs += `<linearGradient id="g-${c.slug}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${col}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="${col}" stop-opacity="0.0"/>
    </linearGradient>`;
  });
  defs += "</defs>";

  let grid = "";
  for (let i = 0; i <= 4; i++) {
    const val = Math.round(maxY * i / 4);
    const y = yAt(val);
    grid += `<line x1="${p.l}" y1="${y}" x2="${W - p.r}" y2="${y}" stroke="currentColor" opacity="0.1"/>`;
    grid += `<text x="${p.l - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="currentColor" opacity="0.55">${val.toLocaleString()}</text>`;
  }
  const xlbls = days.map((d, i) => (i % 2 === 0 || i === days.length - 1)
    ? `<text x="${xAt(i)}" y="${H - 8}" text-anchor="middle" font-size="10.5" fill="currentColor" opacity="0.55">${d.slice(5)}</text>` : "").join("");

  let paths = "";
  channels.forEach(c => {
    const pts = (c.daily_28d || []).slice(-14);
    const col = CH_COLORS[c.slug] || "#e5c158";
    const lineD = pts.map((pt, i) => `${i === 0 ? "M" : "L"}${xAt(i).toFixed(1)},${yAt(pt.views).toFixed(1)}`).join(" ");
    const areaD = `${lineD} L${xAt(pts.length - 1).toFixed(1)},${yAt(0).toFixed(1)} L${xAt(0).toFixed(1)},${yAt(0).toFixed(1)} Z`;
    paths += `<path d="${areaD}" fill="url(#g-${c.slug})"/>`;
    paths += `<path d="${lineD}" fill="none" stroke="${col}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`;
    pts.forEach((pt, i) => {
      paths += `<circle cx="${xAt(i).toFixed(1)}" cy="${yAt(pt.views).toFixed(1)}" r="3.6" fill="${col}" stroke="var(--bg)" stroke-width="1.5"><title>${esc(c.youtube_title || c.label)} · ${pt.date}: ${pt.views.toLocaleString()} views</title></circle>`;
    });
  });

  const legend = channels.map(c =>
    `<span style="margin-right:16px;font-size:12px;color:var(--muted);"><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:${CH_COLORS[c.slug]};margin-right:6px;"></span>${esc(c.youtube_title || c.label)}</span>`
  ).join("");
  return `<div style="margin-bottom:10px;">${legend}</div><svg viewBox="0 0 ${W} ${H}">${defs}${grid}${xlbls}${paths}</svg>`;
}

function renderRetentionSVG(curves) {
  if (!curves || !curves.length) return '<div class="kpi-sub">No retention curves yet (needs ~10+ Analytics views).</div>';
  const xs = [1, 5, 10, 25, 50, 75, 95];
  const W = 680, H = 215, p = { l: 44, r: 16, t: 16, b: 28 };
  const maxY = Math.max(120, ...curves.flatMap(c => xs.map(x => c.marks[String(x)] || 0)));
  const xAt = x => p.l + (x / 100) * (W - p.l - p.r);
  const yAt = v => H - p.b - (v / maxY) * (H - p.t - p.b);
  const palette = ["#e5c158", "#56ccf2", "#34d399", "#c084fc", "#fb7185"];

  let grid = [0, 50, 100, Math.round(maxY)].map(val => {
    const y = yAt(val);
    return `<line x1="${p.l}" y1="${y}" x2="${W - p.r}" y2="${y}" stroke="currentColor" opacity="${val===100?0.35:0.1}" stroke-dasharray="${val===100?'5 5':''}"/>
            <text x="${p.l - 7}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="currentColor" opacity="0.58">${val}%</text>`;
  }).join("");
  const xlbls = xs.map(x => `<text x="${xAt(x)}" y="${H - 8}" text-anchor="middle" font-size="10.5" fill="currentColor" opacity="0.58">${x}%</text>`).join("");
  let paths = "", legend = "";
  curves.slice(0, 5).forEach((c, i) => {
    const col = palette[i % palette.length];
    const pts = xs.filter(x => c.marks[String(x)] != null).map(x => [x, c.marks[String(x)]]);
    const dStr = pts.map((pt, k) => `${k===0?"M":"L"}${xAt(pt[0]).toFixed(1)},${yAt(pt[1]).toFixed(1)}`).join(" ");
    paths += `<path d="${dStr}" fill="none" stroke="${col}" stroke-width="2.6" stroke-linecap="round"/>`;
    legend += `<div style="font-size:12px;margin-top:4px;display:flex;align-items:center;gap:8px;"><span style="width:9px;height:9px;border-radius:2px;background:${col};flex-shrink:0;"></span><b>${c.avg_view_pct}% APV</b><span style="color:var(--muted);">${esc(c.title.slice(0, 52))} (${fmt(c.views)} views)</span></div>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}">${grid}${xlbls}${paths}</svg><div style="margin-top:8px;">${legend}</div>`;
}

function renderOverview() {
  const totSubs = DATA.channels.reduce((a, c) => a + (c.subscribers || 0), 0);
  const tot7d = DATA.channels.reduce((a, c) => a + (c.views_7d || 0), 0);
  const tot90 = DATA.channels.reduce((a, c) => a + (c.ypp_progress?.shorts_views_90d || 0), 0);
  const totLong = DATA.channels.reduce((a, c) => a + (c.ypp_progress?.long_watch_hours_365d || 0), 0);
  const daysLeft = DATA.channels[0]?.ypp_progress?.days_remaining ?? 39;
  const doneCount = CHECKLIST_ITEMS.filter((_, i) => CHECKS[i]).length;

  const kpis = `
    <div class="grid g4" style="margin-bottom:16px;">
      <div class="card gold-rim">
        <div class="kpi-lbl">Portfolio Subscribers</div>
        <div class="kpi-val" style="color:var(--gold)">${fmt(totSubs)}</div>
        <div class="kpi-sub">Target: 1,000 per channel</div>
      </div>
      <div class="card">
        <div class="kpi-lbl">7-Day Analytics Views</div>
        <div class="kpi-val">${fmt(tot7d)}</div>
        <div class="kpi-sub">Private Analytics (24–48h lag)</div>
      </div>
      <div class="card">
        <div class="kpi-lbl">90-Day Shorts Views</div>
        <div class="kpi-val">${fmt(tot90)}</div>
        <div class="kpi-sub">YPP Shorts track: 20M / channel</div>
      </div>
      <div class="card">
        <div class="kpi-lbl">YPP Countdown · Long Hrs</div>
        <div class="kpi-val">${totLong.toFixed(1)}h <span style="font-size:15px;color:var(--gold);font-weight:700;">· ${daysLeft}d</span></div>
        <div class="kpi-sub">Goal: 8,000h by Feb 1, 2027</div>
      </div>
    </div>`;

  const cards = DATA.channels.map(ch => {
    const yp = ch.ypp_progress || {};
    const d = ch.diagnosis;
    const col = CH_COLORS[ch.slug];
    const subsPct = Math.min(100, Math.max(2, yp.subs_pct || 0));
    const longPct = Math.min(100, Math.max(1, (yp.long_watch_hours_pct || 0) * 10));
    return `
      <div class="card gold-rim clickable" onclick="setTab('${ch.slug}')">
        <div class="card-head">
          <div>
            <h3 class="card-title serif" style="font-size:19px;color:${col};">${esc(ch.youtube_title || ch.label)}</h3>
            <div class="kpi-sub">${esc(ch.niche)} · ${(ch.scheduled_uploads || []).length} Studio · ${ch.queued_repo.length} PR queue</div>
          </div>
          ${healthPill(d.health)}
        </div>
        <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:10px;padding:12px 0;border-top:1px solid var(--border-soft);border-bottom:1px solid var(--border-soft);">
          <div><div class="kpi-lbl">Subs</div><div style="font-size:21px;font-weight:800;">${fmt(ch.subscribers)}</div></div>
          <div><div class="kpi-lbl">7d Views</div><div style="font-size:21px;font-weight:800;">${fmt(ch.views_7d)}</div></div>
          <div><div class="kpi-lbl">Best APV</div><div style="font-size:21px;font-weight:800;">${d.best_apv != null ? d.best_apv + "%" : "—"}</div></div>
        </div>
        <div class="progress-wrap">
          <div class="progress-row"><span>Subscribers to YPP</span><span>${yp.subs || 0} / 1,000 (${yp.subs_pct || 0}%)</span></div>
          <div class="bar-bg"><div class="bar-fill" style="width:${subsPct}%;background:${col};"></div></div>
        </div>
        <div class="progress-wrap">
          <div class="progress-row"><span>Long-Form Watch Hours</span><span>${(yp.long_watch_hours_365d || 0).toFixed(1)} / 8,000h</span></div>
          <div class="bar-bg"><div class="bar-fill" style="width:${longPct}%;background:var(--emerald);"></div></div>
        </div>
        <div style="margin-top:14px;">
          <div class="kpi-lbl" style="margin-bottom:6px;color:var(--gold);">Today's Production Directive</div>
          <div class="rule">${esc(d.recommendations[0] || "")}</div>
        </div>
      </div>`;
  }).join("");

  const checklistHtml = CHECKLIST_ITEMS.map((txt, i) => `
    <label class="check-item ${CHECKS[i] ? 'done' : ''}">
      <input type="checkbox" ${CHECKS[i] ? 'checked' : ''} onchange="toggleCheck(${i})" />
      <span>${esc(txt)}</span>
    </label>`).join("");

  return kpis +
    `<div class="grid g3" style="margin-bottom:16px;">${cards}</div>` +
    `<div class="grid g2">
      <div class="card"><div class="card-head"><h3 class="card-title serif" style="font-size:18px;">14-Day Portfolio Velocity</h3><span class="pill gold">ANALYTICS API</span></div>${renderDailySVG(DATA.channels)}</div>
      <div class="card gold-rim"><div class="card-head"><h3 class="card-title serif" style="font-size:18px;">Pre-Production Ritual</h3><span class="pill ${doneCount===CHECKLIST_ITEMS.length?'green':'gold'}">${doneCount} / ${CHECKLIST_ITEMS.length} COMPLETE</span></div>${checklistHtml}</div>
    </div>`;
}

function renderChannel(slug) {
  const ch = DATA.channels.find(c => c.slug === slug);
  if (!ch) return "";
  const d = ch.diagnosis;
  const col = CH_COLORS[ch.slug];
  const rows = ch.merged_videos.slice(0, 22).map(v => {
    const eng = (v.engaged_views != null && v.analytics_views > 0) ? Math.round(100 * v.engaged_views / v.analytics_views) + "%" : "—";
    return `<tr>
      <td><span class="pill ${v.kind==='LONG'?'blue':'gold'}">${v.kind} ${v.duration_sec}s</span></td>
      <td class="mono" style="font-size:12px;color:var(--muted);">${esc(v.published_at)}</td>
      <td><a href="${esc(v.url)}" target="_blank">${esc(v.title)}</a></td>
      <td class="num"><b>${fmt(v.live_views)}</b></td>
      <td class="num" style="color:var(--muted);">${eng}</td>
      <td class="num">${apvPill(v.avg_view_pct)}</td>
      <td class="num">${fmt(v.likes)}</td>
    </tr>`;
  }).join("");

  const studioSched = (ch.scheduled_uploads || []).map(u => {
    const bad = /🔪|🩸|☠|Awake for the Whole Surgery|Body Rot/i.test(u.title);
    return `<li class="sched-item ${bad ? 'flagged' : ''}"><span class="mono" style="color:var(--muted);flex-shrink:0;">${esc(u.publish_at.replace("T"," ").slice(0,16))}Z</span><span>${esc(u.title)} ${bad ? '<span class="pill red">POLICY FLAG</span>' : ''}</span></li>`;
  }).join("") || '<li class="kpi-sub">None scheduled in YouTube Studio.</li>';

  const repoSched = (ch.queued_repo || []).map(q =>
    `<li class="sched-item"><span class="mono" style="color:var(--muted);flex-shrink:0;">${esc(q.at.replace("T"," "))}</span><span class="pill ${q.template==='cinematic'?'green':'blue'}">${esc(q.template)}</span><span>${esc(q.title)}</span></li>`
  ).join("") || '<li class="kpi-sub">None queued in autopost/queue.json.</li>';

  return `
    <div class="grid g2" style="margin-bottom:16px;">
      <div class="card gold-rim">
        <div class="card-head">
          <div>
            <h2 class="card-title serif" style="font-size:22px;color:${col};">${esc(ch.youtube_title || ch.label)}</h2>
            <div class="kpi-sub mono">${esc(ch.channel_id)} · ${esc(ch.niche)}</div>
          </div>
          ${healthPill(d.health)}
        </div>
        ${d.recommendations.map(r => `<div class="rule">✦ ${esc(r)}</div>`).join("")}
      </div>
      <div class="card">
        <div class="card-head"><h3 class="card-title serif" style="font-size:18px;">Retention Drop-Off Curves</h3><span class="pill gold">STILL WATCHING %</span></div>
        ${renderRetentionSVG(ch.retention_curves)}
      </div>
    </div>
    <div class="grid g2" style="margin-bottom:16px;">
      <div class="card"><div class="card-head"><h3 class="card-title">Scheduled on YouTube Studio</h3><span class="pill amber">${(ch.scheduled_uploads||[]).length} LIVE</span></div><ul class="sched-list">${studioSched}</ul></div>
      <div class="card"><div class="card-head"><h3 class="card-title">Queued in Repo (autopost/queue.json)</h3><span class="pill green">${ch.queued_repo.length} READY</span></div><ul class="sched-list">${repoSched}</ul></div>
    </div>
    <div class="card">
      <div class="card-head"><h3 class="card-title serif" style="font-size:18px;">Winners vs. Flops (Live Data API + Private Analytics)</h3></div>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Format</th><th>Date</th><th>Title</th><th class="num">Live Views</th><th class="num">Engaged</th><th class="num">APV%</th><th class="num">Likes</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </div>`;
}

function renderQueueTab() {
  const rows = DATA.queue.map(q => {
    const col = CH_COLORS[q.channel] || "#e5c158";
    return `<tr>
      <td class="mono" style="font-size:12px;color:var(--muted);">${esc(q.at.replace("T"," "))}</td>
      <td style="color:${col};font-weight:700;">${esc(q.channel)}</td>
      <td>${q.long ? '<span class="pill green">LONG</span>' : '<span class="pill blue">SHORT</span>'}</td>
      <td class="mono" style="font-size:12px;">${esc(q.template)}</td>
      <td>${esc(q.title)}</td>
      <td class="num">${q.policy_ok ? '<span class="pill green">PASS</span>' : '<span class="pill red">BLOCKED</span>'}</td>
    </tr>`;
  }).join("");
  return `<div class="card gold-rim">
    <div class="card-head"><h3 class="card-title serif" style="font-size:19px;">Staggered Policy-Clean Queue (Tirana Time)</h3><span class="pill gold">${DATA.queue.length} SCHEDULED</span></div>
    <div style="overflow-x:auto;">
      <table>
        <thead><tr><th>Publish At</th><th>Channel</th><th>Kind</th><th>Template</th><th>Title</th><th class="num">Policy</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  </div>`;
}

function setTab(id) { activeTab = id; render(); }

function render() {
  if (!DATA) return;
  document.getElementById("meta-line").textContent = `Live YouTube Data pulled ${DATA.generated_at} · Local Command Suite built ${DATA.local_built_at}`;
  document.getElementById("global-alerts").innerHTML = DATA.global_alerts.map(a =>
    `<div class="alert-box ${a.level === 'warn' ? 'warn' : ''}"><span class="alert-tag">${a.level === 'warn' ? 'WATCH' : 'CRITICAL'}</span><div><b>${esc(a.channel)}:</b> ${esc(a.text)}</div></div>`
  ).join("");

  const tabs = [
    ["overview", "All 3 Channels"],
    ...DATA.channels.map(c => [c.slug, c.youtube_title || c.label]),
    ["queue", `Queue (${DATA.queue.length})`]
  ];
  document.getElementById("tabs").innerHTML = tabs.map(([id, lbl]) =>
    `<button class="tab ${activeTab === id ? 'active' : ''}" onclick="setTab('${id}')">${esc(lbl)}</button>`
  ).join("");

  const view = document.getElementById("view");
  if (activeTab === "overview") view.innerHTML = renderOverview();
  else if (activeTab === "queue") view.innerHTML = renderQueueTab();
  else view.innerHTML = renderChannel(activeTab);
}

loadInitial();
</script>
</body>
</html>
"""


class DashboardHandler(BaseHTTPRequestHandler):
    login_path: str | None = None

    def log_message(self, format: str, *args: Any) -> None:
        return  # keep console clean

    def _send_json(self, obj: Any, status: int = 200) -> None:
        raw = json.dumps(obj).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def _send_html(self, html_text: str) -> None:
        raw = html_text.encode("utf-8")
        try:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send_html(LUXURY_HTML)
        elif self.path == "/api/data":
            try:
                data, brief = _load_or_refresh(force_refresh=False, login_path=self.login_path)
                self._send_json({"data": data, "brief": brief, "checks": _load_checklist()})
            except Exception as exc:
                self._send_json({"error": f"{type(exc).__name__}: {exc}"}, status=500)
        elif self.path == "/api/brief":
            _, brief = _load_or_refresh(force_refresh=False, login_path=self.login_path)
            raw = brief.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length) if length else b"{}"
        if self.path == "/api/refresh":
            try:
                data, brief = _load_or_refresh(force_refresh=True, login_path=self.login_path)
                self._send_json({"data": data, "brief": brief, "checks": _load_checklist()})
            except Exception as exc:
                self._send_json({"error": f"{type(exc).__name__}: {exc}"}, status=500)
        elif self.path == "/api/checklist":
            try:
                payload = json.loads(body.decode("utf-8") or "{}")
                _save_checklist(payload.get("checks", {}))
                self._send_json({"ok": True})
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
        elif self.path == "/api/policy-check":
            try:
                _mode, vids = post.load_queue(strict=True)
                self._send_json({"ok": True, "count": len(vids), "errors": []})
            except SystemExit as exc:
                self._send_json({"ok": False, "errors": [str(exc)]})
            except Exception as exc:
                self._send_json({"ok": False, "errors": [str(exc)]}, status=500)
        else:
            self.send_error(HTTPStatus.NOT_FOUND)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run the luxury local 3-channel YouTube Command Suite server.")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8744)
    ap.add_argument("--login", help="Path to autopost_login.json")
    ap.add_argument("--open", action="store_true", help="Open the dashboard in the default browser.")
    ap.add_argument("--refresh-on-start", action="store_true", help="Sync live YouTube data on startup.")
    args = ap.parse_args(argv)

    DashboardHandler.login_path = args.login
    _load_or_refresh(force_refresh=args.refresh_on_start, login_path=args.login)

    server = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"YouTube 3-Channel Executive Command Suite running at {url}", flush=True)
    if args.open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Command Suite server.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
