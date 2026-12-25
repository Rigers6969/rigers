"""Daily 3-Channel YouTube Pre-Production Command Center Dashboard.

Generates a self-contained interactive HTML dashboard (`reports/daily_dashboard.html`)
and a crisp copy-paste agent brief (`reports/daily_brief.txt`) combining:
  - Live real-time Data API views/likes/comments (zero lag)
  - Private YouTube Analytics API retention curves, APV%, engaged views, watch hours, subs
  - YPP 2026-2027 progress tracker (1,000 subs + 8,000 long hrs OR 20M Shorts views)
  - Zero-View Jail / Distribution Throttle detector
  - Policy Radar auditing BOTH autopost/queue.json AND YouTube Studio scheduled uploads
  - Queue Runway & Per-Channel "What To Make Today" Rules

Usage:
    python autopost/dashboard.py                 # sync live data + build reports/daily_dashboard.html
    python autopost/dashboard.py --open          # sync + build + open in default browser
    python autopost/dashboard.py --from-json <p> # rebuild HTML from an existing analytics JSON (offline/fast)
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import runpy
import sys
import webbrowser
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
AUTOPOST_DIR = Path(__file__).resolve().parent
ENGINE = ROOT / "longs_src" / "engine"
ENGINE3D = ROOT / "shorts_src" / "engine"
if str(AUTOPOST_DIR) not in sys.path:
    sys.path.insert(0, str(AUTOPOST_DIR))

import analytics_sync  # noqa: E402
import policy  # noqa: E402

TZ = ZoneInfo("Europe/Tirane")
DEFAULT_OUT_DIR = ROOT / "reports"


def _load_queue_items() -> list[dict[str, Any]]:
    qpath = ROOT / "autopost" / "queue.json"
    if not qpath.exists():
        return []
    q = json.loads(qpath.read_text(encoding="utf-8"))
    out = []
    sys.path[:0] = [str(ENGINE), str(ENGINE3D)]
    for it in q.get("videos", []):
        src = (ROOT / it["src"]).resolve()
        title = it["src"]
        tmpl = "custom"
        desc = ""
        if (src / "spec.py").exists():
            try:
                spec = runpy.run_path(str(src / "spec.py"))
                title = spec.get("UPLOAD", {}).get("title", title)
                desc = spec.get("UPLOAD", {}).get("description", "")
                tmpl = policy.opening_template(spec)
            except Exception:
                pass
        rep = policy.check_item_content(title, desc, channel=it["channel"], allow_chapters_placeholder=True)
        out.append({
            "channel": it["channel"],
            "at": it["at"],
            "src": it["src"],
            "long": bool(it.get("long")),
            "title": title,
            "template": tmpl,
            "policy_ok": rep.ok,
            "policy_errors": rep.errors,
            "policy_warnings": rep.warnings,
        })
    return sorted(out, key=lambda x: x["at"])


def _merge_videos(ch: dict[str, Any]) -> list[dict[str, Any]]:
    """Merge real-time Data API stats (recent_public) with private Analytics API metrics (videos_28d)."""
    by_id: dict[str, dict[str, Any]] = {}
    for v in ch.get("videos_28d", []):
        by_id[v["id"]] = {
            "id": v["id"],
            "url": v.get("url") or f"https://youtu.be/{v['id']}",
            "title": v["title"],
            "published_at": v.get("published_at", "")[:10],
            "kind": v.get("kind", "SHORT"),
            "duration_sec": v.get("duration_sec", 0),
            "live_views": v.get("views", 0),
            "analytics_views": v.get("views", 0),
            "engaged_views": v.get("engaged_views"),
            "avg_view_duration_sec": v.get("avg_view_duration_sec"),
            "avg_view_pct": v.get("avg_view_pct"),
            "subs_gained": v.get("subs_gained", 0),
            "likes": v.get("likes", 0),
            "comments": v.get("comments", 0),
            "shares": v.get("shares", 0),
        }
    for u in ch.get("recent_public", []):
        vid = u["id"]
        if vid in by_id:
            by_id[vid]["live_views"] = max(by_id[vid]["live_views"], u.get("public_views", 0))
            by_id[vid]["likes"] = max(by_id[vid]["likes"], u.get("public_likes", 0))
            by_id[vid]["comments"] = max(by_id[vid]["comments"], u.get("public_comments", 0))
            by_id[vid]["published_ts"] = u.get("published_at", "")
        else:
            by_id[vid] = {
                "id": vid,
                "url": f"https://youtu.be/{vid}",
                "title": u["title"],
                "published_at": (u.get("published_at") or "")[:10],
                "published_ts": u.get("published_at", ""),
                "kind": u.get("kind", "SHORT"),
                "duration_sec": u.get("duration_sec", 0),
                "live_views": u.get("public_views", 0),
                "analytics_views": None,
                "engaged_views": None,
                "avg_view_duration_sec": None,
                "avg_view_pct": None,
                "subs_gained": None,
                "likes": u.get("public_likes", 0),
                "comments": u.get("public_comments", 0),
                "shares": None,
            }
    rows = list(by_id.values())
    rows.sort(key=lambda x: (x.get("published_ts") or x.get("published_at") or "", x["live_views"]), reverse=True)
    return rows


def _diagnose_channel(ch: dict[str, Any], merged_videos: list[dict[str, Any]], queue_items: list[dict[str, Any]]) -> dict[str, Any]:
    alerts: list[dict[str, str]] = []
    recommendations: list[str] = []

    if ch.get("status") != "ok":
        return {
            "health": "error",
            "alerts": [{"level": "error", "text": f"Auth/API error: {ch.get('error', 'unknown')}"}],
            "recommendations": ["Reconnect channel OAuth in autopost_login.json"],
            "best_apv": None,
            "avg_apv": None,
            "zero_view_streak": 0,
            "live_views_48h": 0,
        }

    # Check real-time 0-view streak on recent public Shorts
    recent_shorts = [v for v in merged_videos if v["kind"] == "SHORT"][:6]
    zero_streak = 0
    for v in recent_shorts:
        if v["live_views"] <= 5:
            zero_streak += 1
        else:
            break
    if zero_streak >= 2:
        alerts.append({
            "level": "error",
            "text": f"0-View Shelf Freeze detected: last {zero_streak} public Shorts have ≤5 live views. Slow to 1 high-craft cinematic Short/day and avoid automated burst drops.",
        })

    # Audit already-scheduled YouTube Studio uploads against policy.py
    for u in ch.get("scheduled_uploads", []):
        rep = policy.check_item_content(u["title"], "", channel=ch["slug"])
        if not rep.ok:
            alerts.append({
                "level": "error",
                "text": f"YouTube Studio scheduled video fails policy ({u['publish_at'][:16]}Z): {u['title']} — {'; '.join(rep.errors)}",
            })

    # Check queue runway
    ch_queue = [q for q in queue_items if q["channel"] == ch["slug"]]
    if not ch_queue:
        alerts.append({
            "level": "warn",
            "text": "Repo autopost/queue.json has 0 upcoming videos for this channel.",
        })

    # Retention & APV stats
    apvs = [v["avg_view_pct"] for v in merged_videos if v.get("avg_view_pct") is not None and (v.get("analytics_views") or 0) >= 20]
    best_apv = round(max(apvs), 1) if apvs else None
    avg_apv = round(sum(apvs) / len(apvs), 1) if apvs else None

    # Last 48h live views
    recent_pub = ch.get("recent_public", [])[:6]
    live_recent = sum(u.get("public_views", 0) for u in recent_pub)

    # Channel-specific smart production advice
    slug = ch["slug"]
    if slug == "what-if-lab":
        recommendations = [
            "Double down on 22–32s full-screen visual comparisons & extreme physics (your top loopers hit 157%–253% APV).",
            "Open frame 1 with an instant visual question ('Which lands last?', 'What if oxygen vanished for 5s?').",
            "Add 1 Sunday long-form science documentary to start building toward the 8,000 watch-hour YPP track.",
        ]
    elif slug == "how-they-profit":
        recommendations = [
            "STOP using static 16:9 card-in-a-box Shorts — switch 100% to full-screen price_split / versus_scale / Option 1 cinematic 3D keyframes.",
            "Because the last 6 Shorts got 0 views, drop cadence to 1 high-craft Short/day + 1 Sunday long-form (McDonald's $10.4B Rent) until Shorts shelf unlocks.",
            "Lead 0–2s with a shocking brand paradox ('Starbucks holds $1.8B like a bank and pays 0% interest').",
        ]
    else:
        recommendations = [
            "ZERO macabre titles or knife/gore emojis — replace/rename tomorrow's 'Awake for the Whole Surgery 🔪' in YouTube Studio.",
            "Double down on Option 1 Pixar/3D-style cinematic Shorts (like 'One Unwashed Dish Saved 500M Lives') at 30–38 seconds.",
            "Publish Sunday long-form ('The Woman Whose Cells Never Died', rebranded to THE ARCHIVE) to build watch hours.",
        ]

    health = "healthy"
    if any(a["level"] == "error" for a in alerts):
        health = "alert"
    elif any(a["level"] == "warn" for a in alerts) or (avg_apv is not None and avg_apv < 60):
        health = "watch"

    return {
        "health": health,
        "alerts": alerts,
        "recommendations": recommendations,
        "best_apv": best_apv,
        "avg_apv": avg_apv,
        "zero_view_streak": zero_streak,
        "live_recent_views": live_recent,
    }


def build_dashboard_data(analytics: dict[str, Any]) -> dict[str, Any]:
    queue_items = _load_queue_items()
    channels_out = []
    global_alerts: list[dict[str, str]] = []

    for ch in analytics.get("channels", []):
        merged = _merge_videos(ch)
        diag = _diagnose_channel(ch, merged, queue_items)
        for a in diag["alerts"]:
            global_alerts.append({"channel": ch.get("youtube_title", ch["label"]), **a})
        channels_out.append({
            **ch,
            "merged_videos": merged,
            "diagnosis": diag,
            "queued_repo": [q for q in queue_items if q["channel"] == ch["slug"]],
        })

    return {
        "generated_at": analytics.get("generated_at", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")),
        "local_built_at": dt.datetime.now(TZ).strftime("%Y-%m-%d %H:%M %Z"),
        "channels": channels_out,
        "queue": queue_items,
        "global_alerts": global_alerts,
    }


def render_daily_brief_text(data: dict[str, Any]) -> str:
    lines = [
        f"DAILY YOUTUBE PRE-PRODUCTION BRIEF ({data['generated_at']})",
        "=" * 62,
        "",
    ]
    if data["global_alerts"]:
        lines.append("CRITICAL ALERTS BEFORE MAKING ANY VIDEO:")
        for a in data["global_alerts"]:
            lines.append(f"  - [{a['level'].upper()}] {a['channel']}: {a['text']}")
        lines.append("")

    for ch in data["channels"]:
        yp = ch.get("ypp_progress", {})
        diag = ch["diagnosis"]
        lines.append(f"### {ch.get('youtube_title', ch['label'])} ({ch['slug']}) — Status: {diag['health'].upper()}")
        lines.append(
            f"  Subs: {ch.get('subscribers', 0)}/1000 | 7d Views: {ch.get('views_7d', 0):,} | "
            f"90d Shorts: {yp.get('shorts_views_90d', 0):,} | Long Hrs: {yp.get('long_watch_hours_365d', 0):.1f}/8000 | "
            f"Best APV: {diag['best_apv'] or '-'}%"
        )
        top = sorted(ch["merged_videos"], key=lambda v: v["live_views"], reverse=True)[:3]
        if top:
            lines.append("  Top Live Videos:")
            for v in top:
                apv = f" | APV {v['avg_view_pct']:.0f}%" if v.get("avg_view_pct") is not None else " | (live)"
                lines.append(f"    * [{v['published_at']}] {v['live_views']:,} views{apv} — {v['title']}")
        lines.append("  Rules for Today:")
        for rec in diag["recommendations"]:
            lines.append(f"    -> {rec}")
        lines.append("")
    return "\n".join(lines)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>YouTube 3-Channel Daily Command Center</title>
<style>
  :root {
    --bg: #0b0f19; --card: #121826; --card2: #182135; --border: #26324d;
    --fg: #eef2ff; --muted: #94a3b8; --primary: #38bdf8; --accent: #f59e0b;
    --green: #22c55e; --red: #ef4444; --amber: #f59e0b;
    --c1: #38bdf8; --c2: #22c55e; --c3: #f59e0b;
  }
  body.light {
    --bg: #f4f6fb; --card: #ffffff; --card2: #f8fafc; --border: #dbe3f0;
    --fg: #0f172a; --muted: #475569; --primary: #0284c7; --accent: #d97706;
    --green: #16a34a; --red: #dc2626; --amber: #d97706;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif; background: var(--bg); color: var(--fg); font-size: 14px; line-height: 1.45; }
  .wrap { max-width: 1320px; margin: 0 auto; padding: 20px; }
  .topbar { display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center; padding-bottom: 16px; border-bottom: 1px solid var(--border); margin-bottom: 18px; }
  .title { font-size: 22px; font-weight: 800; letter-spacing: -0.02em; }
  .sub { color: var(--muted); font-size: 12px; margin-top: 2px; }
  .btn-row { display: flex; gap: 8px; flex-wrap: wrap; }
  .btn { background: var(--card2); color: var(--fg); border: 1px solid var(--border); border-radius: 8px; padding: 8px 13px; font-size: 12px; font-weight: 600; cursor: pointer; }
  .btn:hover { border-color: var(--primary); }
  .btn.primary { background: var(--primary); color: #04101c; border-color: var(--primary); }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }
  .tab { padding: 8px 14px; border-radius: 999px; border: 1px solid var(--border); background: var(--card); color: var(--muted); font-weight: 600; font-size: 13px; cursor: pointer; }
  .tab.active { background: var(--primary); color: #04101c; border-color: var(--primary); }
  .grid { display: grid; gap: 14px; }
  .g3 { grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); }
  .g2 { grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); }
  .g4 { grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 16px; }
  .card h3 { margin: 0 0 10px 0; font-size: 15px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .kpi-val { font-size: 28px; font-weight: 800; font-variant-numeric: tabular-nums; }
  .kpi-lbl { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  .pill { display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  .pill.green { background: rgba(34,197,94,.16); color: var(--green); }
  .pill.amber { background: rgba(245,158,11,.18); color: var(--amber); }
  .pill.red { background: rgba(239,68,68,.18); color: var(--red); }
  .pill.blue { background: rgba(56,189,248,.16); color: var(--primary); }
  .alert { padding: 10px 12px; border-radius: 10px; border-left: 4px solid var(--red); background: rgba(239,68,68,.10); margin-bottom: 8px; font-size: 13px; }
  .alert.warn { border-left-color: var(--amber); background: rgba(245,158,11,.10); }
  .bar-bg { height: 8px; background: var(--card2); border-radius: 999px; overflow: hidden; margin-top: 5px; }
  .bar-fill { height: 100%; border-radius: 999px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { text-align: left; color: var(--muted); font-size: 11px; text-transform: uppercase; padding: 8px; border-bottom: 1px solid var(--border); }
  td { padding: 9px 8px; border-bottom: 1px solid var(--border); vertical-align: middle; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  a { color: var(--primary); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .checklist label { display: flex; align-items: flex-start; gap: 9px; padding: 7px 0; border-bottom: 1px dashed var(--border); cursor: pointer; }
  .checklist label:last-child { border-bottom: 0; }
  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; }
  .toast { position: fixed; bottom: 20px; right: 20px; background: var(--green); color: #03150a; padding: 10px 16px; border-radius: 10px; font-weight: 700; display: none; box-shadow: 0 10px 25px rgba(0,0,0,.4); }
  svg { width: 100%; height: auto; display: block; }
  .rule-item { padding: 7px 10px; background: var(--card2); border-radius: 8px; margin-bottom: 7px; font-size: 13px; }
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div>
      <div class="title">YouTube 3-Channel Daily Command Center</div>
      <div class="sub" id="meta-line">Loading...</div>
    </div>
    <div class="btn-row">
      <button class="btn primary" onclick="copyBrief()">Copy Daily Brief for Antigravity</button>
      <button class="btn" onclick="document.body.classList.toggle('light')">Toggle Light / Dark</button>
    </div>
  </div>

  <div id="global-alerts"></div>
  <div class="tabs" id="tabs"></div>
  <div id="view"></div>
</div>
<div class="toast" id="toast">Copied daily brief to clipboard! Paste it to Antigravity.</div>

<script>
const DATA = __DASHBOARD_DATA__;
const BRIEF_TEXT = __BRIEF_TEXT__;
const COLORS = { "what-if-lab": "#38bdf8", "how-they-profit": "#22c55e", "forgotten-lab": "#f59e0b" };
let activeTab = "overview";

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
function fmt(n) { return n == null ? "—" : Number(n).toLocaleString(); }
function apvPill(v) {
  if (v == null) return '<span class="pill blue">Live (48h lag)</span>';
  const cls = v >= 85 ? "green" : v >= 60 ? "amber" : "red";
  return `<span class="pill ${cls}">${Number(v).toFixed(0)}% APV</span>`;
}
function healthPill(h) {
  if (h === "healthy") return '<span class="pill green">HEALTHY</span>';
  if (h === "watch") return '<span class="pill amber">WATCH</span>';
  return '<span class="pill red">ACTION NEEDED</span>';
}

function copyBrief() {
  navigator.clipboard.writeText(BRIEF_TEXT).then(() => {
    const t = document.getElementById("toast");
    t.style.display = "block";
    setTimeout(() => t.style.display = "none", 2600);
  });
}

function renderDailyChart(channels) {
  const days = (channels[0]?.daily_28d || []).slice(-14).map(d => d.date);
  if (!days.length) return '<div class="sub">No daily chart data yet.</div>';
  const W = 760, H = 220, pad = { l: 48, r: 16, t: 16, b: 28 };
  const maxY = Math.max(100, ...channels.flatMap(c => (c.daily_28d || []).slice(-14).map(d => d.views)));
  const xAt = i => pad.l + (i / Math.max(1, days.length - 1)) * (W - pad.l - pad.r);
  const yAt = v => H - pad.b - (v / maxY) * (H - pad.t - pad.b);

  let grid = "";
  for (let i = 0; i <= 4; i++) {
    const val = Math.round(maxY * i / 4);
    const y = yAt(val);
    grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="currentColor" opacity="0.12" />`;
    grid += `<text x="${pad.l - 6}" y="${y + 4}" text-anchor="end" font-size="10" fill="currentColor" opacity="0.55">${val.toLocaleString()}</text>`;
  }
  let xlbls = "";
  days.forEach((d, i) => {
    if (i % 2 === 0 || i === days.length - 1) {
      xlbls += `<text x="${xAt(i)}" y="${H - 8}" text-anchor="middle" font-size="10" fill="currentColor" opacity="0.55">${d.slice(5)}</text>`;
    }
  });
  let paths = "";
  channels.forEach(ch => {
    const pts = (ch.daily_28d || []).slice(-14);
    const col = COLORS[ch.slug] || "#38bdf8";
    const dStr = pts.map((p, i) => `${i === 0 ? "M" : "L"}${xAt(i).toFixed(1)},${yAt(p.views).toFixed(1)}`).join(" ");
    paths += `<path d="${dStr}" fill="none" stroke="${col}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`;
    pts.forEach((p, i) => {
      paths += `<circle cx="${xAt(i).toFixed(1)}" cy="${yAt(p.views).toFixed(1)}" r="3.4" fill="${col}"><title>${esc(ch.label)} ${p.date}: ${p.views.toLocaleString()} views</title></circle>`;
    });
  });
  const legend = channels.map(ch => `<span style="margin-right:14px;font-size:12px;"><span style="display:inline-block;width:10px;height:10px;border-radius:3px;background:${COLORS[ch.slug]};margin-right:5px;"></span>${esc(ch.youtube_title || ch.label)}</span>`).join("");
  return `<div style="margin-bottom:8px;">${legend}</div><svg viewBox="0 0 ${W} ${H}">${grid}${xlbls}${paths}</svg>`;
}

function renderRetentionChart(curves) {
  if (!curves || !curves.length) return '<div class="sub">No retention curves yet (needs ~10+ Analytics views).</div>';
  const xs = [1, 5, 10, 25, 50, 75, 95];
  const W = 720, H = 220, pad = { l: 44, r: 16, t: 16, b: 28 };
  const maxY = Math.max(120, ...curves.flatMap(c => xs.map(x => c.marks[String(x)] || 0)));
  const xAt = x => pad.l + (x / 100) * (W - pad.l - pad.r);
  const yAt = v => H - pad.b - (v / maxY) * (H - pad.t - pad.b);
  const palette = ["#38bdf8", "#22c55e", "#f59e0b", "#a78bfa", "#f43f5e"];

  let grid = "";
  [0, 50, 100, Math.round(maxY)].forEach(val => {
    const y = yAt(val);
    grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="currentColor" opacity="${val===100?0.35:0.12}" stroke-dasharray="${val===100?'4 4':''}" />`;
    grid += `<text x="${pad.l - 6}" y="${y + 4}" text-anchor="end" font-size="10" fill="currentColor" opacity="0.6">${val}%</text>`;
  });
  let xlbls = xs.map(x => `<text x="${xAt(x)}" y="${H - 8}" text-anchor="middle" font-size="10" fill="currentColor" opacity="0.6">${x}%</text>`).join("");
  let paths = "";
  let legend = "";
  curves.slice(0, 5).forEach((c, idx) => {
    const col = palette[idx % palette.length];
    const pts = xs.filter(x => c.marks[String(x)] != null).map(x => [x, c.marks[String(x)]]);
    const dStr = pts.map((p, i) => `${i===0?'M':'L'}${xAt(p[0]).toFixed(1)},${yAt(p[1]).toFixed(1)}`).join(" ");
    paths += `<path d="${dStr}" fill="none" stroke="${col}" stroke-width="2.5" />`;
    legend += `<div style="font-size:12px;margin-bottom:3px;"><span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${col};margin-right:6px;"></span><b>${c.avg_view_pct}% APV</b> · ${esc(c.title.slice(0, 54))} (${fmt(c.views)} views)</div>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}">${grid}${xlbls}${paths}</svg><div style="margin-top:8px;">${legend}</div>`;
}

function renderOverview() {
  const totalSubs = DATA.channels.reduce((a, c) => a + (c.subscribers || 0), 0);
  const total7d = DATA.channels.reduce((a, c) => a + (c.views_7d || 0), 0);
  const total90s = DATA.channels.reduce((a, c) => a + (c.ypp_progress?.shorts_views_90d || 0), 0);
  const totalLongH = DATA.channels.reduce((a, c) => a + (c.ypp_progress?.long_watch_hours_365d || 0), 0);
  const daysLeft = DATA.channels[0]?.ypp_progress?.days_remaining ?? 39;

  const kpis = `
    <div class="grid g4" style="margin-bottom:14px;">
      <div class="card"><div class="kpi-lbl">Total Subscribers</div><div class="kpi-val">${fmt(totalSubs)}</div><div class="sub">Goal: 1,000 per channel</div></div>
      <div class="card"><div class="kpi-lbl">7-Day Views (Analytics)</div><div class="kpi-val">${fmt(total7d)}</div><div class="sub">Excludes last 24–48h live spike</div></div>
      <div class="card"><div class="kpi-lbl">90d Shorts Views</div><div class="kpi-val">${fmt(total90s)}</div><div class="sub">YPP Shorts path: 20M / channel</div></div>
      <div class="card"><div class="kpi-lbl">Long Watch Hours / Countdown</div><div class="kpi-val">${totalLongH.toFixed(1)}h</div><div class="sub">${daysLeft} days to Feb 1, 2027 (Goal: 8,000h)</div></div>
    </div>`;

  const cards = DATA.channels.map(ch => {
    const yp = ch.ypp_progress || {};
    const d = ch.diagnosis;
    const col = COLORS[ch.slug];
    return `
      <div class="card" style="cursor:pointer;" onclick="setTab('${ch.slug}')">
        <h3>
          <span style="color:${col}">${esc(ch.youtube_title || ch.label)}</span>
          ${healthPill(d.health)}
        </h3>
        <div class="sub" style="margin-bottom:10px;">${esc(ch.niche)} · ${ch.video_count || 0} public · ${(ch.scheduled_uploads || []).length} scheduled on YT · ${ch.queued_repo.length} in repo queue</div>
        <div class="grid g2" style="gap:8px;margin-bottom:10px;">
          <div><div class="kpi-lbl">Subs</div><div style="font-size:20px;font-weight:800;">${fmt(ch.subscribers)}</div></div>
          <div><div class="kpi-lbl">Best APV%</div><div style="font-size:20px;font-weight:800;">${d.best_apv != null ? d.best_apv + '%' : '—'}</div></div>
        </div>
        <div class="sub">Subs to YPP: ${yp.subs || 0} / 1,000 (${yp.subs_pct || 0}%)</div>
        <div class="bar-bg"><div class="bar-fill" style="width:${Math.min(100, Math.max(2, yp.subs_pct || 0))}%;background:${col};"></div></div>
        <div class="sub" style="margin-top:8px;">Long-form watch hours: ${(yp.long_watch_hours_365d || 0).toFixed(1)} / 8,000h</div>
        <div class="bar-bg"><div class="bar-fill" style="width:${Math.min(100, Math.max(1, (yp.long_watch_hours_pct || 0) * 10))}%;background:var(--green);"></div></div>
        <div style="margin-top:12px;">
          <div class="kpi-lbl" style="margin-bottom:4px;">Top Rule Before Making Today's Video</div>
          <div class="rule-item">${esc(d.recommendations[0] || "")}</div>
        </div>
      </div>`;
  }).join("");

  const checklist = `
    <div class="card checklist">
      <h3>Daily Pre-Production Checklist (Do Before Making 1 Video) <span class="pill blue">5-MIN ROUTINE</span></h3>
      <label><input type="checkbox" /> <span><b>1. Check Red Alerts above:</b> Fix any 0-View Shelf Freeze or Studio policy violations before uploading more Shorts.</span></label>
      <label><input type="checkbox" /> <span><b>2. Check Queue Runway:</b> Make sure every channel has at least 48 hours scheduled in <code class="mono">autopost/queue.json</code>.</span></label>
      <label><input type="checkbox" /> <span><b>3. Pick Winning Format Only:</b> Match the channel's highest-APV duration & visual style (no static card boxes).</span></label>
      <label><input type="checkbox" /> <span><b>4. Hook Test (0–2s):</b> Does frame 1 create an instant visual curiosity gap with zero intro fluff?</span></label>
      <label><input type="checkbox" /> <span><b>5. Policy & Diversity Gate:</b> Run <code class="mono">python autopost/post.py check --strict</code> (≤2 Shorts/day/ch, ≥30m stagger, unique opening templates, zero macabre titles).</span></label>
    </div>`;

  return kpis + `<div class="grid g3" style="margin-bottom:14px;">${cards}</div>` +
    `<div class="grid g2"><div class="card"><h3>14-Day Daily Views Trend (Analytics API)</h3>${renderDailyChart(DATA.channels)}</div>${checklist}</div>`;
}

function renderChannel(slug) {
  const ch = DATA.channels.find(c => c.slug === slug);
  if (!ch) return "";
  const d = ch.diagnosis;
  const col = COLORS[ch.slug];
  const rows = ch.merged_videos.slice(0, 22).map(v => {
    const engPct = (v.engaged_views != null && v.analytics_views > 0) ? Math.round(100 * v.engaged_views / v.analytics_views) + "%" : "—";
    return `<tr>
      <td><span class="pill ${v.kind === 'LONG' ? 'blue' : 'amber'}">${v.kind} ${v.duration_sec}s</span></td>
      <td class="mono">${esc(v.published_at)}</td>
      <td><a href="${esc(v.url)}" target="_blank">${esc(v.title)}</a></td>
      <td class="num"><b>${fmt(v.live_views)}</b></td>
      <td class="num">${engPct}</td>
      <td class="num">${apvPill(v.avg_view_pct)}</td>
      <td class="num">${fmt(v.likes)}</td>
    </tr>`;
  }).join("");

  const studioSched = (ch.scheduled_uploads || []).map(u => {
    return `<li><span class="mono">${esc(u.publish_at.replace("T"," ").slice(0,16))}Z</span> · [${u.kind} ${u.duration_sec}s] ${esc(u.title)}</li>`;
  }).join("") || '<li class="sub">None scheduled on YouTube Studio.</li>';

  const repoSched = (ch.queued_repo || []).map(q => {
    return `<li><span class="mono">${esc(q.at.replace("T"," "))}</span> · <span class="pill blue">${esc(q.template)}</span> ${q.long ? '<span class="pill green">LONG</span>' : ''} ${esc(q.title)}</li>`;
  }).join("") || '<li class="sub">None in autopost/queue.json.</li>';

  return `
    <div class="grid g2" style="margin-bottom:14px;">
      <div class="card">
        <h3><span style="color:${col}">${esc(ch.youtube_title || ch.label)}</span> ${healthPill(d.health)}</h3>
        <div class="sub" style="margin-bottom:10px;">Channel ID: <span class="mono">${esc(ch.channel_id)}</span> · ${esc(ch.niche)}</div>
        ${d.recommendations.map(r => `<div class="rule-item">👉 ${esc(r)}</div>`).join("")}
      </div>
      <div class="card">
        <h3>Audience Retention Curves (Where Viewers Drop Off)</h3>
        ${renderRetentionChart(ch.retention_curves)}
      </div>
    </div>
    <div class="grid g2" style="margin-bottom:14px;">
      <div class="card"><h3>Already Scheduled on YouTube Studio</h3><ul style="padding-left:18px;margin:0;">${studioSched}</ul></div>
      <div class="card"><h3>Queued in Repo (autopost/queue.json)</h3><ul style="padding-left:18px;margin:0;">${repoSched}</ul></div>
    </div>
    <div class="card">
      <h3>Winners vs. Flops (Live Views + Private APV%)</h3>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Kind</th><th>Date</th><th>Title</th><th class="num">Live Views</th><th class="num">Engaged%</th><th class="num">Retention (APV%)</th><th class="num">Likes</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </div>`;
}

function renderQueueTab() {
  const rows = DATA.queue.map(q => {
    const col = COLORS[q.channel] || "#38bdf8";
    const status = q.policy_ok ? '<span class="pill green">PASS</span>' : '<span class="pill red">BLOCKED</span>';
    return `<tr>
      <td class="mono">${esc(q.at.replace("T"," "))}</td>
      <td style="color:${col};font-weight:700;">${esc(q.channel)}</td>
      <td>${q.long ? '<span class="pill green">LONG</span>' : '<span class="pill blue">SHORT</span>'}</td>
      <td class="mono">${esc(q.template)}</td>
      <td>${esc(q.title)}</td>
      <td>${status}</td>
    </tr>`;
  }).join("");
  return `<div class="card">
    <h3>Full Scheduled Queue (autopost/queue.json — Tirana Time)</h3>
    <div style="overflow-x:auto;">
      <table>
        <thead><tr><th>Publish At</th><th>Channel</th><th>Format</th><th>Template</th><th>Title</th><th>Policy</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  </div>`;
}

function setTab(id) {
  activeTab = id;
  render();
}

function render() {
  document.getElementById("meta-line").textContent = `Live YouTube Data pulled ${DATA.generated_at} · Built ${DATA.local_built_at}`;
  const alDiv = document.getElementById("global-alerts");
  alDiv.innerHTML = DATA.global_alerts.map(a =>
    `<div class="alert ${a.level === 'warn' ? 'warn' : ''}"><b>${esc(a.channel)}:</b> ${esc(a.text)}</div>`
  ).join("");

  const tabs = [
    ["overview", "All 3 Channels (Overview)"],
    ...DATA.channels.map(c => [c.slug, c.youtube_title || c.label]),
    ["queue", `Upcoming Queue (${DATA.queue.length})`],
  ];
  document.getElementById("tabs").innerHTML = tabs.map(([id, lbl]) =>
    `<button class="tab ${activeTab === id ? 'active' : ''}" onclick="setTab('${id}')">${esc(lbl)}</button>`
  ).join("");

  const view = document.getElementById("view");
  if (activeTab === "overview") view.innerHTML = renderOverview();
  else if (activeTab === "queue") view.innerHTML = renderQueueTab();
  else view.innerHTML = renderChannel(activeTab);
}

render();
</script>
</body>
</html>
"""


def generate_dashboard(
    *,
    login_path: str | None = None,
    from_json: str | None = None,
    out_dir: Path = DEFAULT_OUT_DIR,
    open_browser: bool = False,
) -> tuple[Path, Path]:
    if from_json:
        analytics = json.loads(Path(from_json).read_text(encoding="utf-8"))
    else:
        analytics = analytics_sync.sync_all(login_path=login_path, out_dir=out_dir)

    data = build_dashboard_data(analytics)
    brief = render_daily_brief_text(data)

    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "daily_dashboard.html"
    brief_path = out_dir / "daily_brief.txt"

    page = HTML_TEMPLATE.replace("__DASHBOARD_DATA__", json.dumps(data)).replace("__BRIEF_TEXT__", json.dumps(brief))
    html_path.write_text(page, encoding="utf-8")
    brief_path.write_text(brief, encoding="utf-8")

    if open_browser:
        webbrowser.open(html_path.resolve().as_uri())
    return html_path, brief_path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the daily 3-channel YouTube pre-production dashboard.")
    ap.add_argument("--login", help="Path to autopost_login.json (defaults to YOUTUBE_LOGIN env var or ChannelReport).")
    ap.add_argument("--from-json", help="Build dashboard from an existing youtube_analytics_report.json without calling YouTube APIs.")
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Directory for daily_dashboard.html and daily_brief.txt.")
    ap.add_argument("--open", action="store_true", help="Open daily_dashboard.html in the default web browser.")
    args = ap.parse_args(argv)
    html_path, brief_path = generate_dashboard(
        login_path=args.login,
        from_json=args.from_json,
        out_dir=Path(args.out_dir),
        open_browser=args.open,
    )
    print(f"Dashboard ready: {html_path}")
    print(f"Daily brief:     {brief_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
