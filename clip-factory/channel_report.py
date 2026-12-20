"""Channel Report - your real YouTube numbers, for every connected channel.

Double-click "Channel Report" on the Desktop (channel_report.bat). It reads
YouTube Analytics for each channel connected in Clip Factory's Publish tab
(free - Google's own API, no vidIQ credits), writes reports/channel_report.txt,
copies it to the clipboard and opens it. Paste it to Claude so it can see
which videos hold viewers and which lose them.

One-time setup:
  1. Google Cloud Console -> the same project as client_secret.json ->
     APIs & Services -> Enable "YouTube Analytics API".
  2. Clip Factory -> Publish -> press Connect again on each channel, so the
     login also allows reading analytics.

Nothing here can post, change or delete anything: read-only.
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
TOKENS_DIR = APP_DIR / "tokens"
SETTINGS_FILE = APP_DIR / "publisher.json"
OUT = APP_DIR / "reports" / "channel_report.txt"
ANALYTICS_SCOPE = "https://www.googleapis.com/auth/yt-analytics.readonly"
DAYS = 28

VIDEO_METRICS = ["views", "engagedViews", "estimatedMinutesWatched", "averageViewDuration",
                 "averageViewPercentage", "subscribersGained", "likes", "comments", "shares"]


def _creds(path: Path):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    info = json.loads(path.read_text(encoding="utf-8"))
    creds = Credentials.from_authorized_user_info(info)      # keep the scopes the login actually granted
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
        path.write_text(creds.to_json(), encoding="utf-8")
    return creds, ANALYTICS_SCOPE in (info.get("scopes") or [])


def _secs(iso: str) -> int:
    """PT1M5S -> 65"""
    import re
    m = re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return 0 if not m else int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)


def channel_section(name: str, path: Path) -> list[str]:
    from googleapiclient.discovery import build
    creds, has_scope = _creds(path)
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    ch = (yt.channels().list(part="snippet,statistics", mine=True).execute().get("items") or [{}])[0]
    st = ch.get("statistics", {})
    title = ch.get("snippet", {}).get("title", name)
    lines = [f"=== {title} ({ch.get('id', '?')})",
             f"Total: {st.get('subscriberCount', '?')} subscribers, {st.get('viewCount', '?')} views, "
             f"{st.get('videoCount', '?')} videos"]
    if not has_scope:
        return lines + ["(No analytics yet: in Clip Factory -> Publish, press Connect again on this channel.)", ""]

    ya = build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)
    end = dt.date.today()
    start = end - dt.timedelta(days=DAYS)
    q = dict(ids="channel==MINE", startDate=str(start), endDate=str(end))

    daily = ya.reports().query(**q, metrics="views,estimatedMinutesWatched,subscribersGained",
                               dimensions="day", sort="day").execute().get("rows") or []
    last7 = daily[-7:]
    lines.append(f"Last 7 days: {sum(r[1] for r in last7)} views, {sum(r[2] for r in last7):.0f} minutes watched, "
                 f"+{sum(r[3] for r in last7)} subscribers")
    lines.append("Daily views (last 14): " + ", ".join(f"{r[0][5:]}={r[1]}" for r in daily[-14:]))

    rows = ya.reports().query(**q, metrics=",".join(VIDEO_METRICS), dimensions="video",
                              sort="-views", maxResults=50).execute().get("rows") or []
    if not rows:
        return lines + [f"No video views in the last {DAYS} days yet (YouTube's numbers run 2-3 days behind).", ""]
    meta = {}
    ids = [r[0] for r in rows]
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,contentDetails", id=",".join(ids[i:i + 50])).execute().get("items", []):
            meta[v["id"]] = (v["snippet"]["title"], v["snippet"]["publishedAt"][:10], _secs(v["contentDetails"]["duration"]))
    lines.append(f"Videos, last {DAYS} days (views | engaged | avg watched | % watched | subs | likes | comments | shares):")
    for r in rows:
        vid, views, engaged, _mins, avg_s, pct, subs, likes, comments, shares = r
        t, pub, length = meta.get(vid, ("?", "?", 0))
        kind = "SHORT" if length and length <= 180 else "LONG"
        lines.append(f"- [{kind} {length}s, {pub}] {t}  https://youtu.be/{vid}")
        lines.append(f"    {views} | {engaged} | {avg_s}s | {pct:.0f}% | +{subs} | {likes} | {comments} | {shares}")

    # where viewers drop off, for the 3 newest videos with views
    newest = sorted(rows, key=lambda r: meta.get(r[0], ("", ""))[1], reverse=True)[:3]
    for r in newest:
        try:
            curve = ya.reports().query(**q, metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio",
                                       filters=f"video=={r[0]}").execute().get("rows") or []
        except Exception:
            continue
        if curve:
            pts = {round(x[0] * 100): x[1] for x in curve}
            marks = [pts.get(p) for p in (1, 5, 10, 25, 50, 75, 95)]
            lines.append(f"Still watching ({meta.get(r[0], ('?',))[0][:40]}): " + ", ".join(
                f"{p}%:{m * 100:.0f}" for p, m in zip((1, 5, 10, 25, 50, 75, 95), marks) if m is not None))
    return lines + [""]


def main() -> int:
    tokens = sorted(TOKENS_DIR.glob("*.json")) if TOKENS_DIR.exists() else []
    if not tokens:
        print("No channel is connected. Open Clip Factory -> Publish and press Connect on each channel.")
        return 1
    try:
        names = {k: v.get("title", k) for k, v in json.loads(SETTINGS_FILE.read_text(encoding="utf-8")).get("connected", {}).items()}
    except Exception:
        names = {}
    out = [f"CHANNEL REPORT {dt.datetime.now():%Y-%m-%d %H:%M} (YouTube numbers run 2-3 days behind)", ""]
    for p in tokens:
        try:
            out += channel_section(names.get(p.stem, p.stem), p)
        except Exception as exc:
            msg = str(exc)
            if "accessNotConfigured" in msg or "has not been used" in msg or "disabled" in msg:
                msg = "Turn on 'YouTube Analytics API' in Google Cloud (see the top of channel_report.py)."
            elif "invalid_grant" in msg or "expired" in msg:
                msg = "The Google login expired: in Clip Factory -> Publish, press Connect again."
            out += [f"=== {names.get(p.stem, p.stem)}: could not read ({msg[:200]})", ""]
    text = "\n".join(out)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    if sys.platform == "win32":
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ([Console]::In.ReadToEnd())"],
                           input=text, text=True, encoding="utf-8", timeout=30)
            print("\nCopied. Paste it to Claude (Ctrl+V).")
        except Exception:
            pass
        subprocess.Popen(["notepad", str(OUT)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
