"""Private YouTube Data + Analytics sync for all 3 channels.

Reads OAuth credentials from the YOUTUBE_LOGIN env var (GitHub Actions secret)
or from a local JSON file via --login (e.g. C:\\Users\\GERSI\\ChannelReport\\autopost_login.json).
Never prints credentials or tokens.

Outputs:
  - reports/youtube_analytics_report.json
  - reports/youtube_analytics_report.md

Tracks YouTube 2026-2027 YPP monetization targets:
  - 1,000 subscribers
  - 8,000 long-form public watch hours (365-day window) OR 20,000,000 Shorts views (90-day window)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = ROOT / "reports"

CHANNELS: dict[str, dict[str, str]] = {
    "what-if-lab": {"id": "UCBL9FpFfYCo_foO8ohgUKUQ", "label": "Deep Field44", "niche": "Science / What-If"},
    "how-they-profit": {"id": "UCVpRIQY8NPxzhnu3FbtvNbA", "label": "How do they profit", "niche": "Business / Profit Math"},
    "forgotten-lab": {"id": "UCpcONHy4pAkJWkAyeDa4hYg", "label": "THE Archive", "niche": "Hidden History / Discoveries"},
}

YPP_SUBS_TARGET = 1_000
YPP_LONG_HOURS_TARGET = 8_000
YPP_SHORTS_VIEWS_TARGET = 20_000_000
YPP_DEADLINE = dt.date(2027, 2, 1)

VIDEO_METRICS = [
    "views",
    "engagedViews",
    "estimatedMinutesWatched",
    "averageViewDuration",
    "averageViewPercentage",
    "subscribersGained",
    "likes",
    "comments",
    "shares",
]


def _parse_iso_duration(iso: str) -> int:
    m = re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)


def _load_login_info(login_path: str | None = None) -> dict[str, Any]:
    raw = None
    if login_path:
        raw = Path(login_path).read_text(encoding="utf-8")
    elif os.environ.get("YOUTUBE_LOGIN"):
        raw = os.environ["YOUTUBE_LOGIN"]
    else:
        for candidate in (
            Path(r"C:\Users\GERSI\ChannelReport\autopost_login.json"),
            ROOT / "autopost_login.json",
        ):
            if candidate.exists():
                raw = candidate.read_text(encoding="utf-8")
                break
    if not raw:
        raise RuntimeError("No YOUTUBE_LOGIN env var or autopost_login.json file found.")
    info = json.loads(raw)
    if not all(k in info for k in ("client_id", "client_secret", "tokens")):
        raise RuntimeError("Invalid login JSON: missing client_id, client_secret, or tokens.")
    if os.environ.get("GITHUB_ACTIONS"):
        for secret in (info["client_id"], info["client_secret"], *info["tokens"].values()):
            print(f"::add-mask::{secret}")
    return info


def _build_clients(cid: str, info: dict[str, Any]):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    refresh_token = info["tokens"].get(cid)
    if not refresh_token:
        raise KeyError(f"Channel {cid} is not present in login tokens.")
    creds = Credentials(
        None,
        refresh_token=refresh_token,
        client_id=info["client_id"],
        client_secret=info["client_secret"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    creds.refresh(Request())
    if os.environ.get("GITHUB_ACTIONS") and creds.token:
        print(f"::add-mask::{creds.token}")
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    ya = build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)
    return yt, ya


def _fetch_uploads(yt, uploads_playlist: str, max_items: int = 100) -> list[dict[str, Any]]:
    ids: list[str] = []
    page = None
    while len(ids) < max_items:
        resp = yt.playlistItems().list(
            part="contentDetails,status",
            playlistId=uploads_playlist,
            maxResults=min(50, max_items - len(ids)),
            pageToken=page,
        ).execute()
        for item in resp.get("items", []):
            vid = item.get("contentDetails", {}).get("videoId")
            if vid:
                ids.append(vid)
        page = resp.get("nextPageToken")
        if not page:
            break

    out: list[dict[str, Any]] = []
    for i in range(0, len(ids), 50):
        resp = yt.videos().list(
            part="snippet,contentDetails,statistics,status",
            id=",".join(ids[i : i + 50]),
        ).execute()
        for v in resp.get("items", []):
            dur = _parse_iso_duration(v.get("contentDetails", {}).get("duration", ""))
            st = v.get("statistics", {})
            sn = v.get("snippet", {})
            vst = v.get("status", {})
            out.append({
                "id": v["id"],
                "title": sn.get("title", ""),
                "published_at": sn.get("publishedAt", ""),
                "publish_at": vst.get("publishAt"),
                "privacy": vst.get("privacyStatus", ""),
                "duration_sec": dur,
                "kind": "SHORT" if 0 < dur <= 180 else "LONG",
                "public_views": int(st.get("viewCount", 0) or 0),
                "public_likes": int(st.get("likeCount", 0) or 0),
                "public_comments": int(st.get("commentCount", 0) or 0),
            })
    return out


def fetch_channel_report(slug: str, meta: dict[str, str], info: dict[str, Any], days: int = 28) -> dict[str, Any]:
    cid = meta["id"]
    report: dict[str, Any] = {
        "slug": slug,
        "channel_id": cid,
        "label": meta["label"],
        "niche": meta["niche"],
        "status": "ok",
    }
    try:
        yt, ya = _build_clients(cid, info)
    except Exception as exc:
        report["status"] = "auth_error"
        report["error"] = f"{type(exc).__name__}: {str(exc)[:240]}"
        return report

    ch_items = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute().get("items") or []
    if not ch_items:
        report["status"] = "channel_missing"
        return report
    ch = ch_items[0]
    st = ch.get("statistics", {})
    subs = int(st.get("subscriberCount", 0) or 0)
    total_views = int(st.get("viewCount", 0) or 0)
    video_count = int(st.get("videoCount", 0) or 0)
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]

    uploads = _fetch_uploads(yt, uploads_pl, max_items=100)
    uploads_by_id = {u["id"]: u for u in uploads}

    today = dt.date.today()
    start_28 = today - dt.timedelta(days=days)
    start_90 = today - dt.timedelta(days=90)
    start_365 = today - dt.timedelta(days=365)

    analytics_ok = True
    analytics_error = None
    daily_28: list[dict[str, Any]] = []
    videos_28: list[dict[str, Any]] = []
    traffic_sources_28: list[dict[str, Any]] = []
    retention_curves: list[dict[str, Any]] = []
    ypp_long_watch_hours_365 = 0.0
    ypp_shorts_views_90 = 0
    total_watch_hours_28 = 0.0

    try:
        daily_rows = ya.reports().query(
            ids="channel==MINE",
            startDate=str(start_28),
            endDate=str(today),
            metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost",
            dimensions="day",
            sort="day",
        ).execute().get("rows") or []
        for r in daily_rows:
            daily_28.append({
                "date": r[0],
                "views": int(r[1]),
                "watch_minutes": round(float(r[2]), 1),
                "subs_gained": int(r[3]),
                "subs_lost": int(r[4]),
            })
        total_watch_hours_28 = round(sum(d["watch_minutes"] for d in daily_28) / 60.0, 2)

        # Per-video analytics (last 28 days)
        vid_rows = ya.reports().query(
            ids="channel==MINE",
            startDate=str(start_28),
            endDate=str(today),
            metrics=",".join(VIDEO_METRICS),
            dimensions="video",
            sort="-views",
            maxResults=50,
        ).execute().get("rows") or []

        for r in vid_rows:
            vid, views, engaged, mins, avg_s, pct, subs_g, likes, comments, shares = r
            u = uploads_by_id.get(vid, {})
            v_int = int(views)
            e_int = int(engaged)
            s_int = int(subs_g)
            engaged_pct = round(100.0 * e_int / v_int, 1) if v_int > 0 else 0.0
            subs_per_1k = round(1000.0 * s_int / v_int, 2) if v_int > 0 else 0.0
            eng_rate_pct = round(100.0 * (int(likes) + int(comments) + int(shares)) / v_int, 2) if v_int > 0 else 0.0
            videos_28.append({
                "id": vid,
                "url": f"https://youtu.be/{vid}",
                "title": u.get("title", vid),
                "published_at": (u.get("published_at") or "")[:10],
                "privacy": u.get("privacy", ""),
                "kind": u.get("kind", "SHORT"),
                "duration_sec": u.get("duration_sec", 0),
                "views": v_int,
                "engaged_views": e_int,
                "engaged_pct": engaged_pct,
                "watch_minutes": round(float(mins), 2),
                "avg_view_duration_sec": round(float(avg_s), 1),
                "avg_view_pct": round(float(pct), 1),
                "subs_gained": s_int,
                "subs_per_1k": subs_per_1k,
                "engagement_rate_pct": eng_rate_pct,
                "likes": int(likes),
                "comments": int(comments),
                "shares": int(shares),
            })

        # Traffic source breakdown (Browse / Suggested / Shorts Feed / Search)
        try:
            ts_rows = ya.reports().query(
                ids="channel==MINE",
                startDate=str(start_28),
                endDate=str(today),
                metrics="views,estimatedMinutesWatched",
                dimensions="insightTrafficSourceType",
                sort="-views",
            ).execute().get("rows") or []
            total_ts_views = sum(int(r[1]) for r in ts_rows) or 1
            for src_type, src_views, src_mins in ts_rows:
                traffic_sources_28.append({
                    "source": str(src_type),
                    "views": int(src_views),
                    "share_pct": round(100.0 * int(src_views) / total_ts_views, 1),
                    "watch_hours": round(float(src_mins) / 60.0, 2),
                })
        except Exception:
            pass

        # YPP 90-day Shorts views & 365-day Long-form watch hours (computed via per-video breakdown)
        rows_90 = ya.reports().query(
            ids="channel==MINE",
            startDate=str(start_90),
            endDate=str(today),
            metrics="views,estimatedMinutesWatched",
            dimensions="video",
            sort="-views",
            maxResults=200,
        ).execute().get("rows") or []
        for vid, v_cnt, _mins in rows_90:
            u = uploads_by_id.get(vid)
            if u and u["kind"] == "SHORT":
                ypp_shorts_views_90 += int(v_cnt)

        rows_365 = ya.reports().query(
            ids="channel==MINE",
            startDate=str(start_365),
            endDate=str(today),
            metrics="views,estimatedMinutesWatched",
            dimensions="video",
            sort="-estimatedMinutesWatched",
            maxResults=200,
        ).execute().get("rows") or []
        long_mins_365 = 0.0
        for vid, _v_cnt, mins in rows_365:
            u = uploads_by_id.get(vid)
            if u and u["kind"] == "LONG":
                long_mins_365 += float(mins)
        ypp_long_watch_hours_365 = round(long_mins_365 / 60.0, 2)

        # Retention drop-off curves for top 5 recent/viewed videos
        curve_targets = sorted(
            [v for v in videos_28 if v["views"] >= 10],
            key=lambda x: (x["published_at"], x["views"]),
            reverse=True,
        )[:5]
        for v in curve_targets:
            try:
                curve = ya.reports().query(
                    ids="channel==MINE",
                    startDate=str(start_28),
                    endDate=str(today),
                    metrics="audienceWatchRatio",
                    dimensions="elapsedVideoTimeRatio",
                    filters=f"video=={v['id']}",
                ).execute().get("rows") or []
                if curve:
                    pts = {round(float(x[0]) * 100): round(float(x[1]) * 100, 1) for x in curve}
                    marks = {str(p): pts.get(p) for p in (1, 5, 10, 25, 50, 75, 95) if p in pts}
                    ret_30s = None
                    dur_s = v.get("duration_sec") or 0
                    if dur_s >= 30:
                        pct_30 = max(1, min(99, round(30.0 * 100.0 / dur_s)))
                        closest_k = min(pts.keys(), key=lambda k: abs(k - pct_30))
                        ret_30s = pts.get(closest_k)
                    retention_curves.append({
                        "id": v["id"],
                        "title": v["title"],
                        "kind": v["kind"],
                        "duration_sec": dur_s,
                        "views": v["views"],
                        "avg_view_pct": v["avg_view_pct"],
                        "retention_30s_pct": ret_30s,
                        "marks": marks,
                    })
            except Exception:
                continue
    except Exception as exc:
        analytics_ok = False
        analytics_error = f"{type(exc).__name__}: {str(exc)[:240]}"

    scheduled = [u for u in uploads if u.get("publish_at") and u.get("privacy") == "private"]
    recent_public = [u for u in uploads if u.get("privacy") == "public"][:20]

    report.update({
        "youtube_title": ch.get("snippet", {}).get("title", meta["label"]),
        "subscribers": subs,
        "total_views": total_views,
        "video_count": video_count,
        "analytics_ok": analytics_ok,
        "analytics_error": analytics_error,
        "window_days": days,
        "watch_hours_28d": total_watch_hours_28,
        "views_7d": sum(d["views"] for d in daily_28[-7:]),
        "views_28d": sum(d["views"] for d in daily_28),
        "subs_net_28d": sum(d["subs_gained"] - d["subs_lost"] for d in daily_28),
        "ypp_progress": {
            "deadline": str(YPP_DEADLINE),
            "days_remaining": (YPP_DEADLINE - today).days,
            "subs": subs,
            "subs_target": YPP_SUBS_TARGET,
            "subs_pct": round(100.0 * subs / YPP_SUBS_TARGET, 2),
            "long_watch_hours_365d": ypp_long_watch_hours_365,
            "long_watch_hours_target": YPP_LONG_HOURS_TARGET,
            "long_watch_hours_pct": round(100.0 * ypp_long_watch_hours_365 / YPP_LONG_HOURS_TARGET, 3),
            "shorts_views_90d": ypp_shorts_views_90,
            "shorts_views_target": YPP_SHORTS_VIEWS_TARGET,
            "shorts_views_pct": round(100.0 * ypp_shorts_views_90 / YPP_SHORTS_VIEWS_TARGET, 4),
        },
        "daily_28d": daily_28,
        "videos_28d": videos_28,
        "traffic_sources_28d": traffic_sources_28,
        "retention_curves": retention_curves,
        "scheduled_uploads": scheduled,
        "recent_public": recent_public,
    })
    return report


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        f"# YouTube 3-Channel Analytics Report ({payload['generated_at']})",
        "",
        f"YPP 2026–2027 Target (by {YPP_DEADLINE}): **{YPP_SUBS_TARGET:,} subs** + "
        f"**{YPP_LONG_HOURS_TARGET:,} long-form watch hours** (365d) OR **{YPP_SHORTS_VIEWS_TARGET:,} Shorts views** (90d).",
        "",
        "## Portfolio Snapshot",
        "",
        "| Channel | Niche | Subs | Total Views | 7d Views | 28d Views | 90d Shorts Views | 365d Long Hours | Scheduled |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for ch in payload["channels"]:
        if ch["status"] != "ok":
            lines.append(f"| {ch['label']} | {ch['niche']} | ERR | - | - | - | - | - | {ch.get('error', '')[:40]} |")
            continue
        yp = ch["ypp_progress"]
        lines.append(
            f"| **{ch['youtube_title']}** (`{ch['slug']}`) | {ch['niche']} | "
            f"{ch['subscribers']:,} ({yp['subs_pct']:.1f}%) | {ch['total_views']:,} | "
            f"{ch['views_7d']:,} | {ch['views_28d']:,} | {yp['shorts_views_90d']:,} | "
            f"{yp['long_watch_hours_365d']:.1f}h | {len(ch['scheduled_uploads'])} |"
        )
    lines.append("")

    for ch in payload["channels"]:
        lines.append(f"## {ch.get('youtube_title', ch['label'])} (`{ch['slug']}` · `{ch['channel_id']}`)")
        if ch["status"] != "ok":
            lines.append(f"- **Error:** {ch.get('error')}")
            lines.append("")
            continue
        if not ch.get("analytics_ok"):
            lines.append(f"- **Analytics API note:** {ch.get('analytics_error')}")
        yp = ch["ypp_progress"]
        lines.append(
            f"- **Totals:** {ch['subscribers']:,} subs · {ch['total_views']:,} views · {ch['video_count']} public videos"
        )
        lines.append(
            f"- **Last 28d:** {ch['views_28d']:,} views · {ch['watch_hours_28d']:.1f} watch hrs · net {ch['subs_net_28d']:+d} subs"
        )
        lines.append(
            f"- **YPP Progress ({yp['days_remaining']}d to {yp['deadline']}):** "
            f"Subs {yp['subs']:,}/{yp['subs_target']:,} ({yp['subs_pct']:.1f}%) | "
            f"Long hrs {yp['long_watch_hours_365d']:.1f}/{yp['long_watch_hours_target']:,} | "
            f"Shorts 90d {yp['shorts_views_90d']:,}/{yp['shorts_views_target']:,}"
        )
        if ch["daily_28d"]:
            tail = ", ".join(f"{d['date'][5:]}={d['views']}" for d in ch["daily_28d"][-14:])
            lines.append(f"- **Daily views (last 14d):** {tail}")

        if ch.get("traffic_sources_28d"):
            ts_str = ", ".join(
                f"{t['source']}={t['share_pct']}% ({t['views']:,}v / {t['watch_hours']}h)"
                for t in ch["traffic_sources_28d"][:6]
            )
            lines.append(f"- **Traffic sources (28d):** {ts_str}")
        lines.append(
            "- **Sunday Studio Manual Check:** Log Long-Form **Impressions CTR %** and exact Shorts **Viewed vs. Swiped Away %** from YouTube Studio (not exposed by YouTube Analytics API v2)."
        )

        if ch["videos_28d"]:
            lines.append("")
            lines.append("### Top Videos (Last 28 Days — Private YouTube Analytics)")
            lines.append("")
            lines.append("| Kind | Dur | Pub | Views | Engaged | Eng% | Avg Dur | APV% | Subs | Subs/1K | Likes | Cmt | Shr | Title |")
            lines.append("| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
            for v in ch["videos_28d"][:20]:
                lines.append(
                    f"| {v['kind']} | {v['duration_sec']}s | {v['published_at']} | {v['views']:,} | "
                    f"{v['engaged_views']:,} | {v.get('engaged_pct', 0):.1f}% | {v['avg_view_duration_sec']}s | {v['avg_view_pct']:.0f}% | "
                    f"+{v['subs_gained']} | {v.get('subs_per_1k', 0):.1f} | {v['likes']} | {v['comments']} | {v['shares']} | {v['title']} |"
                )
        else:
            lines.append("")
            lines.append("_No Analytics API video rows in the last 28 days yet (YouTube Analytics lags 24–48h)._")
            if ch["recent_public"]:
                lines.append("")
                lines.append("### Recent Public Uploads (Live Data API Counts)")
                lines.append("")
                lines.append("| Kind | Dur | Pub | Views | Likes | Comments | Title |")
                lines.append("| :--- | ---: | :--- | ---: | ---: | ---: | :--- |")
                for u in ch["recent_public"][:15]:
                    lines.append(
                        f"| {u['kind']} | {u['duration_sec']}s | {u['published_at'][:10]} | "
                        f"{u['public_views']:,} | {u['public_likes']} | {u['public_comments']} | {u['title']} |"
                    )

        if ch["retention_curves"]:
            lines.append("")
            lines.append("### Audience Retention Curves (Still Watching %)")
            for rc in ch["retention_curves"]:
                marks_str = ", ".join(f"{k}%:{v}%" for k, v in rc["marks"].items())
                r30 = f", 30s: {rc['retention_30s_pct']}%" if rc.get("retention_30s_pct") is not None else ""
                lines.append(f"- **{rc['title']}** ({rc['views']:,} views, APV {rc['avg_view_pct']}%{r30}): {marks_str}")

        if ch["scheduled_uploads"]:
            lines.append("")
            lines.append("### Scheduled on YouTube")
            for u in sorted(ch["scheduled_uploads"], key=lambda x: x["publish_at"]):
                lines.append(f"- `{u['publish_at']}` [{u['kind']} {u['duration_sec']}s] {u['title']}")
        lines.append("")
    return "\n".join(lines)


def sync_all(login_path: str | None = None, out_dir: Path = DEFAULT_OUT_DIR, days: int = 28) -> dict[str, Any]:
    info = _load_login_info(login_path)
    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "days": days,
        "channels": [fetch_channel_report(slug, meta, info, days=days) for slug, meta in CHANNELS.items()],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "youtube_analytics_report.json"
    md_path = out_dir / "youtube_analytics_report.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown(payload), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sync private YouTube Analytics across all 3 channels.")
    ap.add_argument("--login", help="Path to autopost_login.json (defaults to YOUTUBE_LOGIN env var).")
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Directory for JSON + MD reports.")
    ap.add_argument("--days", type=int, default=28, help="Lookback window for per-video metrics.")
    args = ap.parse_args(argv)
    try:
        payload = sync_all(login_path=args.login, out_dir=Path(args.out_dir), days=args.days)
    except Exception as exc:
        print(f"Analytics sync skipped/failed: {type(exc).__name__}: {exc}")
        return 1
    md_path = Path(args.out_dir) / "youtube_analytics_report.md"
    print(f"Wrote {md_path}")
    for ch in payload["channels"]:
        if ch["status"] == "ok":
            yp = ch["ypp_progress"]
            print(
                f"  {ch['slug']:16} | {ch['subscribers']:4d} subs | {ch['views_28d']:6d} views(28d) | "
                f"{yp['shorts_views_90d']:7d} shorts(90d) | {yp['long_watch_hours_365d']:5.1f}h long(365d) | "
                f"{len(ch['scheduled_uploads'])} scheduled"
            )
        else:
            print(f"  {ch['slug']:16} | ERROR: {ch.get('error')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
