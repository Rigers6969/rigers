"""Autopost: makes the videos in autopost/queue.json and schedules them on YouTube. Runs on GitHub (.github/workflows/autopost.yml),
so no computer has to be on.

    python autopost/post.py check            # test the list + policy gate: no login, no render, no upload
    python autopost/post.py check --strict   # enforce policy gate even on historical entries
    python autopost/post.py logins           # read-only check of saved channel logins
    python autopost/post.py run              # render + upload everything due in the next HOURS hours
    python autopost/post.py report           # sync private YouTube Analytics across channels
    python autopost/post.py dashboard        # build daily pre-production HTML dashboard
    python autopost/post.py serve            # run luxury local Command Suite server (port 8744)

queue.json: {"mode": "off" | "test" | "on", "videos": [{"channel": "what-if-lab", "at": "2026-12-26T09:00", "src": "longs_src/shorts_x"}]}
  off  = nothing happens
  test = the first due video of each channel is uploaded as PRIVATE with TEST in the title, nothing goes public
  on   = each video is uploaded privately with a publish time; YouTube makes it public at that minute
"at" is Albania time. src is a folder with spec.py: longs_src/* (explainer.py) or shorts_src/* (engine.py, 3D scenes); long videos add "long": true.

Login: the YOUTUBE_LOGIN secret (made by connect_autopost.ps1). It is never printed. A video whose title is already on the
channel (public, private or scheduled) is never uploaded again, so running this twice is safe.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
AUTOPOST_DIR = Path(__file__).resolve().parent
ENGINE = ROOT / "longs_src" / "engine"
ENGINE3D = ROOT / "shorts_src" / "engine"
if str(AUTOPOST_DIR) not in sys.path:
    sys.path.insert(0, str(AUTOPOST_DIR))

import analytics_sync  # noqa: E402
import dashboard  # noqa: E402
import dashboard_server  # noqa: E402
import policy  # noqa: E402

TZ = ZoneInfo("Europe/Tirane")
HOURS = 40          # how far ahead to upload
LATE = 5            # a video this many hours late is still posted (publicly, right away); later than that it is skipped
CHANNELS = {
    "what-if-lab": "UCBL9FpFfYCo_foO8ohgUKUQ",
    "how-they-profit": "UCVpRIQY8NPxzhnu3FbtvNbA",
    "forgotten-lab": "UCpcONHy4pAkJWkAyeDa4hYg",
    "inside-you-lab": "UC_WChbrNSn36HDcUqn3Ndpw",
    "maps-gone-wrong": "UCmIfhST62h_zfAqZfdo9vWA",
    "how-big-really": "UCLpAgOk3LpfScAMwhVuxJmA",
}
MAX_A_DAY = 5       # hard upper bound per channel (policy.py further caps Shorts at 2/day/channel)


def norm(title: str) -> str:
    return policy.norm_title(title)


def apply_chapters(description: str, chapters: list[str]) -> str:
    """Resolve {CHAPTERS} placeholder or append a clean Chapters block for long-form videos."""
    if not chapters or len(chapters) <= 2:
        return description.replace("{CHAPTERS}\n\n", "").replace("{CHAPTERS}", "")
    block = "\n".join(chapters)
    if "{CHAPTERS}" in description:
        return description.replace("{CHAPTERS}", block)
    if chapters[0] not in description:
        return description + "\n\nChapters:\n" + block
    return description


# Frozen during the 90-day Deep Field44 (what-if-lab) focus sprint (2026-12-27).
STOPPED = {"how-they-profit", "forgotten-lab", "inside-you-lab", "maps-gone-wrong", "how-big-really"}


def load_queue(*, strict: bool = False, now: dt.datetime | None = None) -> tuple[str, list[dict]]:
    # AUTOPOST_QUEUE: another list with its own rules (newchannels/queue.json: the owner's 3 new channels, 3 Shorts a day each)
    q = json.loads((ROOT / (os.environ.get("AUTOPOST_QUEUE") or "autopost/queue.json")).read_text(encoding="utf-8"))
    stopped = set(q.get("stopped", STOPPED))
    mode, out, seen, per_day = q["mode"], [], set(), {}
    if mode not in ("off", "test", "on"):
        raise SystemExit(f"mode must be off, test or on, not {mode!r}")
    sys.path[:0] = [str(ENGINE), str(ENGINE3D)]
    for it in q["videos"]:
        if it["channel"] in stopped:
            continue
        src = (ROOT / it["src"]).resolve()
        if it["channel"] not in CHANNELS or ROOT not in src.parents or not (src / "spec.py").exists():
            raise SystemExit(f"bad line in queue.json: {it}")
        cwd = os.getcwd()
        os.chdir(ENGINE)
        try:
            spec = runpy.run_path(str(src / "spec.py"))
        finally:
            os.chdir(cwd)
        up, at = spec["UPLOAD"], dt.datetime.fromisoformat(it["at"]).replace(tzinfo=TZ)
        key, day = (it["channel"], norm(up["title"])), (it["channel"], at.date())
        per_day[day] = per_day.get(day, 0) + 1
        if key in seen:
            raise SystemExit(f"twice in queue.json: {up['title']}")
        if per_day[day] > MAX_A_DAY:
            raise SystemExit(f"more than {MAX_A_DAY} videos for {day[0]} on {day[1]}")
        if len(up["title"]) > 100 or re.search(r"[<>]", up["title"] + up["description"]):
            raise SystemExit(f"YouTube would refuse this title or description: {up['title']}")
        seen.add(key)
        out.append(
            dict(
                channel=it["channel"],
                at=at,
                src=src,
                long=bool(it.get("long")),
                slug=spec["SLUG"],
                up=up,
                synthetic_media=policy.synthetic_media_flag(spec),
                opening_template=policy.opening_template(spec),
                native_1080=bool(spec.get("NATIVE_1080", False)),
            )
        )
    out = sorted(out, key=lambda v: v["at"])
    check_now = now or dt.datetime.now(TZ)
    focus_channel = q.get("focus_channel")
    rep = policy.validate_schedule(out, now=check_now, only_future=not strict, focus_channel=focus_channel,
                                   max_shorts_per_day=int(q.get("max_shorts_per_day", policy.MAX_SHORTS_PER_DAY)))
    for w in rep.warnings:
        print(f"POLICY WARN: {w}", flush=True)
    if not rep.ok:
        raise SystemExit("POLICY BLOCKED:\n  - " + "\n  - ".join(rep.errors))
    return mode, out


def login(cid: str, info: dict):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    c = Credentials(
        None,
        refresh_token=info["tokens"][cid],
        client_id=info["client_id"],
        client_secret=info["client_secret"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    c.refresh(Request())
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{c.token}")
    yt = build("youtube", "v3", credentials=c, cache_discovery=False)
    ch = yt.channels().list(part="id,contentDetails", mine=True).execute().get("items") or [{}]
    if ch[0].get("id") != cid:
        raise RuntimeError("this login belongs to a different channel; run the connect window again")
    return yt, ch[0]["contentDetails"]["relatedPlaylists"]["uploads"]


def titles(yt, playlist: str) -> set[str]:
    """The last 100 titles on the channel, private and scheduled ones included."""
    out, page = set(), None
    for _ in range(2):
        r = yt.playlistItems().list(part="snippet", playlistId=playlist, maxResults=50, pageToken=page).execute()
        out |= {norm(x["snippet"]["title"]) for x in r.get("items", [])}
        page = r.get("nextPageToken")
        if not page:
            break
    return out


def render(v: dict) -> Path:
    cmd = [sys.executable, "explainer.py", str(v["src"])] + ([] if v["long"] else ["--vertical"])
    if v["src"].parent.name == "shorts_src":
        cmd = [sys.executable, "engine.py", str(v["src"])]
    env = {**os.environ, "SHORTS_VOICE": "kokoro"}
    if v.get("native_1080"):
        env["SHORTS_SCALE"] = "1"
    cwd = ENGINE3D if "engine.py" in cmd else ENGINE
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=3 * 3600)
    if p.returncode:
        # Cloud runners can get throttled by online TTS; retry with local Kokoro TTS automatically
        fallback_env = {**env, "SHORTS_VOICE": "kokoro", "LONG_VOICE": "kokoro:am_michael"}
        p = subprocess.run(cmd, cwd=cwd, env=fallback_env, capture_output=True, text=True, timeout=3 * 3600)
    f = ROOT / "content" / v["slug"] / "final.mp4"
    if p.returncode or not f.exists() or f.stat().st_size < 300_000:
        raise RuntimeError("the video could not be made: " + (p.stderr or p.stdout).strip()[-400:])
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(f)]
        )
    )
    kinds, secs = {s["codec_type"] for s in info["streams"]}, float(info["format"]["duration"])
    if kinds != {"video", "audio"} or not (120 < secs < 3600 if v["long"] else 8 < secs < 175):
        raise RuntimeError(f"the finished video looks wrong ({kinds}, {secs:.0f} s), so it was not uploaded")
    meta = json.loads(f.with_name("metadata.json").read_text(encoding="utf-8"))
    ch = meta.get("chapters", [])
    if v["long"]:
        v["up"] = {**v["up"], "description": apply_chapters(v["up"]["description"], ch)}
    _build_qa_contact_sheet(f, secs)
    return f


def _build_qa_contact_sheet(video_path: Path, duration_sec: float) -> Path | None:
    """Save a 5-frame QA strip (0s, 2s, 30s/25%, 50%, 95%) next to final.mp4 for fast visual review."""
    try:
        marks = sorted({
            0.0,
            min(2.0, max(0.0, duration_sec - 0.5)),
            min(30.0, duration_sec * 0.25),
            duration_sec * 0.50,
            max(0.0, duration_sec * 0.95),
        })
        tmp_frames = []
        for idx, ts in enumerate(marks):
            frame_p = video_path.with_name(f"_qa_f{idx}.jpg")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(video_path),
                    "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", str(frame_p),
                ],
                capture_output=True,
                timeout=30,
            )
            if frame_p.exists():
                tmp_frames.append(frame_p)
        if not tmp_frames:
            return None
        out_sheet = video_path.with_name("qa_contact_sheet.jpg")
        cmd = ["ffmpeg", "-y"]
        for fp in tmp_frames:
            cmd.extend(["-i", str(fp)])
        cmd.extend([
            "-filter_complex", f"hstack=inputs={len(tmp_frames)}",
            "-frames:v", "1", "-q:v", "3", str(out_sheet),
        ])
        subprocess.run(cmd, capture_output=True, timeout=30)
        for fp in tmp_frames:
            fp.unlink(missing_ok=True)
        return out_sheet if out_sheet.exists() else None
    except Exception:
        return None


def body(v: dict, mode: str, now: dt.datetime) -> dict:
    status = {
        "privacyStatus": "private",
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": bool(v.get("synthetic_media", False)),
    }
    if mode == "on":
        if v["at"] > now + dt.timedelta(minutes=10):
            status["publishAt"] = v["at"].astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            status["privacyStatus"] = "public"
    up = v["up"]
    return {
        "snippet": {
            "title": up["title"],
            "description": up["description"][:4900],
            "tags": up.get("tags", []),
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
            "categoryId": "28" if v["channel"] in ("what-if-lab", "inside-you-lab", "how-big-really") else "27",
        },
        "status": status,
    }


def upload(yt, v: dict, f: Path, mode: str) -> str:
    from googleapiclient.http import MediaFileUpload

    item_rep = policy.check_item_content(
        v["up"]["title"],
        v["up"]["description"],
        channel=v["channel"],
        allow_chapters_placeholder=False,
        tags=v["up"].get("tags"),
    )
    if not item_rep.ok:
        raise RuntimeError("Pre-upload policy gate blocked upload: " + "; ".join(item_rep.errors))
    req = yt.videos().insert(
        part="snippet,status",
        body=body(v, mode, dt.datetime.now(TZ)),
        media_body=MediaFileUpload(str(f), chunksize=16 * 1024 * 1024, resumable=True),
    )
    r = None
    while r is None:
        _, r = req.next_chunk(num_retries=5)
    if v["long"]:
        try:
            yt.thumbnails().set(videoId=r["id"], media_body=MediaFileUpload(str(f.with_name("thumbnail.jpg")))).execute()
        except Exception as exc:
            print(f"{v['channel']}: posted, but the thumbnail was refused ({str(exc)[:160]})")
    return r["id"]


def check_logins() -> int:
    """Read-only: does the saved login open each channel? Posts nothing."""
    info, bad = json.loads(os.environ["YOUTUBE_LOGIN"]), 0
    for s in [info["client_id"], info["client_secret"], *info["tokens"].values()]:
        print(f"::add-mask::{s}")
    for name, cid in CHANNELS.items():
        if cid not in info["tokens"]:
            print(f"{name}: not connected")
            continue
        try:
            login(cid, info)
            print(f"{name}: OK")
        except Exception as exc:
            print(f"{name}: login failed ({type(exc).__name__}: {str(exc)[:200]})")
            bad += 1
    return 1 if bad else 0


def main() -> int:
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    if what == "logins":
        return check_logins()
    if what == "report":
        return analytics_sync.main(sys.argv[2:])
    if what == "dashboard":
        return dashboard.main(sys.argv[2:])
    if what == "serve":
        return dashboard_server.main(sys.argv[2:])
    strict = "--strict" in sys.argv[2:]
    mode, vids = load_queue(strict=strict)
    now = dt.datetime.now(TZ)
    due = [v for v in vids if now - dt.timedelta(hours=LATE) < v["at"] < now + dt.timedelta(hours=HOURS)]
    print(f"mode {mode}, {len(vids)} in the list, {len(due)} due")
    for v in vids if what == "check" else due:
        kind = "LONG " if v["long"] else "SHORT"
        print(f"  {v['at']:%a %d %b %H:%M}  {kind} {v['channel']:16} [{v['opening_template']:14}] {v['up']['title']}")
    if what == "check" or mode == "off" or not due:
        return 0
    if not os.environ.get("YOUTUBE_LOGIN"):
        print("No YouTube login yet: add the YOUTUBE_LOGIN secret (connect_autopost.ps1). Nothing was posted.")
        return 0
    try:
        info = json.loads(os.environ["YOUTUBE_LOGIN"])
        info["client_id"], info["client_secret"], info["tokens"]
    except (ValueError, KeyError):
        print("No YouTube login yet: the YOUTUBE_LOGIN secret was not pasted whole.")
        return 1
    if os.environ.get("GITHUB_ACTIONS"):
        for s in [info["client_id"], info["client_secret"], *info["tokens"].values()]:
            print(f"::add-mask::{s}")
    bad = 0
    for name in dict.fromkeys(v["channel"] for v in due):
        try:
            yt, playlist = login(CHANNELS[name], info)
            have = titles(yt, playlist)
        except KeyError:
            print(f"{name}: not connected yet"); bad += 1; continue
        except Exception as exc:
            print(f"{name}: login failed ({type(exc).__name__}: {str(exc)[:200]})"); bad += 1; continue
        for v in [v for v in due if v["channel"] == name][: 1 if mode == "test" else None]:
            if mode == "test":      # another title, so the test copy never blocks the real video
                v["up"] = {**v["up"], "title": ("TEST " + v["up"]["title"])[:100]}
            if norm(v["up"]["title"]) in have:
                print(f"{name}: already on YouTube: {v['up']['title']}"); continue
            try:
                vid = upload(yt, v, render(v), mode)
                have.add(norm(v["up"]["title"]))
                print(
                    f"{name}: {'PRIVATE TEST' if mode == 'test' else 'scheduled'} https://youtu.be/{vid}  {v['up']['title']}",
                    flush=True,
                )
            except Exception as exc:
                print(f"{name}: FAILED {v['up']['title']} ({type(exc).__name__}: {str(exc)[:900]})", flush=True); bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
