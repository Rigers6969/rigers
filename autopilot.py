"""Autopilot: makes and uploads the documentary channels' videos by itself.

Once a day, at the time you pick, for every channel that is switched on and
due a new video:
  1. Research  - researcher.py finds today's best fresh topic for the channel
                 (one it hasn't used before)
  2. Produce   - producer.py writes the script, records the voice-over, finds
                 footage, assembles the video, adds captions/music
  3. Upload    - "review" (the default) puts it in the Review list: nothing
                 goes on YouTube until you watch it and press Approve (then
                 it's scheduled for the posting hour). "schedule" uploads it
                 straight away to go public at the posting hour; "private"
                 uploads it private.

Each channel needs its own YouTube login once (the "Connect" button: Google's
own sign-in page opens in your browser on this PC, and the key it gives back
is saved as tokens/yt_<channel>.json on this PC only). The app must stay open
for the Autopilot to run.
"""
from __future__ import annotations

import json
import re
import shutil
import threading
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

APP_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = APP_DIR / "autopilot.json"
STATE_FILE = APP_DIR / "autopilot_state.json"
TOKENS_DIR = APP_DIR / "tokens"
CLIENT_SECRET = APP_DIR / "client_secret.json"
READY_DIR = APP_DIR / "ready_videos"


def find_client_secret() -> Optional[Path]:
    """The Google key file: client_secret.json here, Google's own long name for it
    (client_secret_....apps.googleusercontent.com.json, also with a doubled .json),
    or the one Clip Factory already uses. A copy found elsewhere is saved here."""
    if CLIENT_SECRET.exists():
        return CLIENT_SECRET
    places = [APP_DIR, APP_DIR / "clip-factory", Path.home() / "ClipFactory", Path.home() / "Downloads", Path.home() / "Desktop"]
    for folder in places:
        if not folder.is_dir():
            continue
        for f in sorted(folder.glob("client_secret*.json*"), key=lambda p: -p.stat().st_mtime):
            try:
                data = json.loads(f.read_text(encoding="utf-8-sig"))
            except (OSError, json.JSONDecodeError):
                continue
            if "installed" in data or "web" in data:
                CLIENT_SECRET.write_text(json.dumps(data), encoding="utf-8")
                return CLIENT_SECRET
    return None
MAX_LOG = 200

DEFAULT_SETTINGS = {
    "enabled": False,
    "run_time": "02:30",          # when the nightly run starts (this PC's clock)
    "engine": "ollama",           # script writer, same choices as the Produce page
    "model": "",
    "ollama_host": "http://localhost:11434",
    "anthropic_key": "",
    "channels": [
        {"name": "Paper Trail", "enabled": False, "per_week": 2, "length": "long",
         "voice": "en-GB-RyanNeural", "publish": "review", "publish_hour": 17},
        {"name": "History", "enabled": False, "per_week": 1, "length": "long",
         "voice": "en-GB-ThomasNeural", "publish": "review", "publish_hour": 17},
        {"name": "The Forgotten Lab", "enabled": True, "per_week": 1, "length": "long",
         "voice": "en-GB-RyanNeural", "publish": "review", "publish_hour": 17},
        {"name": "How They Profit", "enabled": True, "per_week": 1, "length": "long",
         "voice": "en-GB-RyanNeural", "publish": "review", "publish_hour": 18},
        {"name": "What If Lab", "enabled": True, "per_week": 7, "length": "short",
         "voice": "en-US-GuyNeural", "publish": "review", "publish_hour": 19},
    ],
}


class AutopilotError(Exception):
    pass


# ---------- settings and state ----------

def _read(path: Path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            pass
    return json.loads(json.dumps(default))


# the 3 channels of plans/3_CHANNEL_PLAN.md - on in a fresh install, and added (switched off) once to
# settings saved before they existed, so nobody has to type them in; a channel you delete stays deleted
PLAN_CHANNELS = ("The Forgotten Lab", "How They Profit", "What If Lab")


def load_settings() -> dict:
    saved = SETTINGS_FILE.exists()
    s = _read(SETTINGS_FILE, DEFAULT_SETTINGS)
    for k, v in DEFAULT_SETTINGS.items():
        s.setdefault(k, v)
    if saved:
        have = {str(c.get("name", "")).lower() for c in s["channels"]}
        offered = set(s.get("offered_channels") or [])
        for d in DEFAULT_SETTINGS["channels"]:
            if d["name"] in PLAN_CHANNELS and d["name"] not in offered and d["name"].lower() not in have:
                s["channels"].append({**d, "enabled": False})
    s["offered_channels"] = sorted(set(s.get("offered_channels") or []) | set(PLAN_CHANNELS))
    return s


def save_settings(changes: dict) -> dict:
    s = load_settings()
    for key in ("enabled",):
        if key in changes:
            s[key] = bool(changes[key])
    if "run_time" in changes:
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(changes["run_time"])):
            raise AutopilotError("Run time must look like 02:30.")
        s["run_time"] = str(changes["run_time"])
    for key in ("engine", "model", "ollama_host", "anthropic_key"):
        if key in changes:
            s[key] = str(changes[key]).strip()
    if s["engine"] not in ("ollama", "claude"):
        s["engine"] = "ollama"
    if "channels" in changes:
        chans = []
        for c in changes["channels"] or []:
            name = str(c.get("name", "")).strip()[:60]
            if not name:
                continue
            chans.append({
                "name": name, "enabled": bool(c.get("enabled")),
                "per_week": max(1, min(7, int(c.get("per_week") or 1))),
                "length": "short" if c.get("length") == "short" else "long",
                "voice": str(c.get("voice") or "en-GB-RyanNeural"),
                "publish": c.get("publish") if c.get("publish") in ("review", "private", "schedule") else "review",
                "publish_hour": max(0, min(23, int(c.get("publish_hour") or 17))),
            })
        s["channels"] = chans
    SETTINGS_FILE.write_text(json.dumps(s, indent=2), encoding="utf-8")
    return s


def load_state() -> dict:
    st = _read(STATE_FILE, {"last_run_day": None, "channels": {}, "log": [], "review": []})
    st.setdefault("channels", {})
    st.setdefault("review", [])
    st.setdefault("log", [])
    return st


def _save_state(st: dict) -> None:
    st["log"] = st["log"][-MAX_LOG:]
    STATE_FILE.write_text(json.dumps(st, indent=2, ensure_ascii=False), encoding="utf-8")


def _log(st: dict, channel: str, msg: str, ok: bool = True, **extra) -> None:
    st["log"].append({"time": datetime.now().isoformat(timespec="seconds"), "channel": channel,
                      "msg": msg, "ok": ok, **extra})
    _save_state(st)


# ---------- YouTube login per channel ----------

def token_path(channel: str) -> Path:
    return TOKENS_DIR / ("yt_" + re.sub(r"[^a-z0-9]+", "_", channel.lower()).strip("_") + ".json")


def connected(channel: str) -> bool:
    return token_path(channel).exists()


def connect(channel: str) -> str:
    """Opens Google's sign-in page in this PC's browser; pick the channel's account there."""
    if not find_client_secret():
        raise AutopilotError("The Google key file wasn't found. Put the file you downloaded from Google Cloud "
                             "(client_secret_....json) in the Wayne Factory folder or in Downloads, then click Connect again.")
    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), ["https://www.googleapis.com/auth/youtube.upload"])
    creds = flow.run_local_server(port=0, prompt="consent", authorization_prompt_message="")
    TOKENS_DIR.mkdir(exist_ok=True)
    token_path(channel).write_text(creds.to_json(), encoding="utf-8")
    return "connected"


# ---------- one channel, one video ----------

def due(chan: dict, st: dict, today: datetime) -> bool:
    last = (st["channels"].get(chan["name"]) or {}).get("last_made")
    if not last:
        return True
    gap = 7 / max(1, chan["per_week"])
    return (today.date() - datetime.fromisoformat(last).date()).days >= round(gap)


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", t.lower())[:80]


def _research_settings(name: str) -> Optional[dict]:
    """The channel's Research page settings; the built-in ones if it was never added there."""
    import researcher

    for c in researcher.load_channels():
        if c["name"].lower() == name.lower():
            return c
    for c in researcher.DEFAULT_CHANNELS:
        if c["name"].lower() == name.lower():
            return researcher._clean_channel(c)
    return None


def pick_topic(chan: dict, st: dict, progress: Callable[[str], None], writer=None) -> dict:
    """Your planned topics first (playbooks/topics/), in order. When they're used up, the AI writes 10 new ones
    from the channel's playbook (today's news as ideas); without a playbook, today's best Research topic."""
    import playbook
    import researcher

    name = chan["name"]
    used = list((st["channels"].get(name) or {}).get("used", []))

    def next_planned():
        return next((t for t in playbook.queued_topics(name) if _norm(t["title"]) not in set(used)), None)

    t = next_planned()
    if t:
        progress(f"{name}: next planned topic: {t['title']}")
        return t

    rchan = _research_settings(name)
    if rchan is None and not (writer and playbook.load(name)):
        raise AutopilotError(f"No Research settings named '{name}' - add it on the Research page.")
    found = {"topics": [], "failed": []}
    if rchan is not None:
        try:
            found = researcher.research_channel(rchan, progress, researcher._youtube_key())
        except Exception as exc:
            found["failed"] = [f"{type(exc).__name__}: {exc}"]
    if writer is not None and playbook.load(name):
        progress(f"{name}: planned topics used up - writing 10 new ones that fit the channel...")
        try:
            new = playbook.refill_topics(name, writer, used, news=[x["title"] for x in found["topics"]])
            progress(f"{name}: {len(new)} new topic(s) added to the plan")
        except Exception as exc:  # the news topics below still work
            progress(f"{name}: couldn't write new topics ({type(exc).__name__}: {exc})")
        t = next_planned()
        if t:
            progress(f"{name}: next planned topic: {t['title']}")
            return t
    for t in found["topics"]:
        if _norm(t["title"]) not in set(used):
            return t
    raise AutopilotError("Research found no new topic today" +
                         (f" (could not read: {', '.join(found['failed'])})" if found["failed"] else "") + ".")


def publish_time(hour: int, now: Optional[datetime] = None) -> str:
    """The next time it's `hour` o'clock on this PC, as UTC for YouTube (at least 1 hour away)."""
    now = now or datetime.now()
    when = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if when < now + timedelta(hours=1):
        when += timedelta(days=1)
    return when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def uses_short_engine(chan: dict) -> bool:
    """Shorts for a channel whose playbook is a Shorts format are made by short_maker.py (real_short.py), once the
    stock-video keys are set - without them that engine has no clips, so the regular editor is used instead."""
    import playbook

    if chan.get("length") != "short" or (playbook.load(chan["name"]) or {}).get("format") != "short":
        return False
    try:
        from shotsource import video_clips
        return bool(video_clips.have_keys())
    except Exception:
        return False


def _learn_if_due(name: str, settings: dict, progress: Callable[[str], None]) -> None:
    """Once a week, read this channel's YouTube results and update its lessons before writing the next script."""
    import playbook

    if not playbook.load(name) or not playbook.learning_due(name):
        return
    progress(f"{name}: learning from last videos' results...")
    try:
        from studio_api import make_writer

        out = playbook.learn(name, progress=lambda m: progress(f"{name}: {m}"), writer=make_writer(settings["engine"], settings))
        if out.get("lessons"):
            progress(f"{name}: {len(out['lessons'])} new lesson(s) for the next scripts")
    except Exception as exc:  # learning is a bonus - the video still gets made
        progress(f"{name}: learning skipped ({type(exc).__name__}: {exc})")


def make_one(chan: dict, settings: dict, st: dict, progress: Callable[[str], None] = lambda m: None,
             brief: str = "") -> dict:
    """brief: your own few lines about what the video should say; empty = today's best Research topic."""
    from producer import CONTENT_ROOT, produce_video, resolve_target_words
    from studio_api import make_writer

    name = chan["name"]
    brief = (brief or "").strip()
    if brief:
        first = brief.splitlines()[0].strip()
        topic = {"title": first[:120], "angle": brief}
        prompt_topic = brief
    else:
        progress(f"{name}: researching...")
        topic = pick_topic(chan, st, progress, writer=make_writer(settings["engine"], settings))
        prompt_topic = f"{topic['title']}. Angle: {topic['angle']}"
    _status["topic"] = topic["title"]
    _learn_if_due(name, settings, progress)
    progress(f"{name}: making '{topic['title'][:60]}'...")
    writer = make_writer(settings["engine"], settings)
    if uses_short_engine(chan):  # What If Lab: real clips every ~1.7 s, punches, whooshes, title from frame 1
        from short_maker import make_short

        result = make_short(prompt_topic, name, writer, voice=chan["voice"], progress=lambda m: progress(f"{name}: {m}"))
    else:
        result = produce_video(prompt_topic, name, writer, voice=chan["voice"],
                               target_words=resolve_target_words(chan["length"]), length=chan["length"],
                               progress=lambda m: progress(f"{name}: {m}"))
    cst = st["channels"].setdefault(name, {"used": []})
    cst["used"] = (cst.get("used", []) + [_norm(topic["title"])])[-300:]
    cst["last_made"] = datetime.now().isoformat(timespec="seconds")
    if result.get("video_error"):
        _log(st, name, f"Made the script and voice, but the video failed: {result['video_error']}", False,
             slug=result.get("slug"), topic=topic["title"])
        return result
    vdir = CONTENT_ROOT / result["slug"]
    video = vdir / "final_edited.mp4" if (vdir / "final_edited.mp4").exists() else vdir / "final.mp4"
    meta = json.loads((vdir / "metadata.json").read_text(encoding="utf-8")).get("youtube", {})
    title = str(meta.get("title") or topic["title"])[:100]
    if chan["publish"] == "review":
        st["review"].append({"channel": name, "slug": result["slug"], "title": title, "topic": topic["title"],
                             "description": str(meta.get("description") or ""), "tags": [str(t) for t in meta.get("tags") or []][:30],
                             "made": datetime.now().isoformat(timespec="seconds")})
        _log(st, name, f"Ready for you to check (Review list): {title}", True, slug=result["slug"], topic=topic["title"])
        return result
    if not connected(name):
        _log(st, name, f"Video ready, not uploaded - connect this channel's YouTube first: {title}", False,
             slug=result["slug"], topic=topic["title"])
        return result
    progress(f"{name}: uploading...")
    from publishing import upload_to_youtube

    when = publish_time(chan["publish_hour"]) if chan["publish"] == "schedule" else None
    vid = upload_to_youtube(video, title, str(meta.get("description") or ""), [str(t) for t in meta.get("tags") or []][:30],
                            client_secret_path=str(CLIENT_SECRET), token_path=str(token_path(name)), publish_at=when)
    cst["last_upload"] = vid
    thumb = vdir / "thumb_1.jpg"
    if thumb.exists():
        _set_thumb(vid, thumb, name, st)
    _log(st, name, f"Uploaded: {title}" + (f" (goes public {when})" if when else " (private - check it in YouTube Studio)"),
         True, slug=result["slug"], url=f"https://youtu.be/{vid}", topic=topic["title"])
    return result


# ---------- the nightly run ----------

_status = {"running": False, "message": ""}

# the steps shown on the progress view, and words in the progress messages that mean "we're on this step now"
STEPS = [
    ("research", "Find the topic", ("researching", "reading", "google news", "reddit", "wikipedia", "checking youtube")),
    ("script", "Write the script", ("writing script", "script:", "planning shots", "metadata")),
    ("hooks", "Test 5 hooks", ("hooks",)),
    ("voice", "Record the voice", ("voiceover",)),
    ("footage", "Find the footage", ("stock media", "media:")),
    ("video", "Build the video", ("assembling", "video:")),
    ("edit", "Captions, graphics, music", ("auto-edit", "caption", "graphic", "music", "transcrib", "zoom")),
    ("thumbs", "Make 3 thumbnails", ("thumbnail",)),
    ("upload", "Upload / Review list", ("uploading", "obsidian", "done")),
]


def _progress(msg: str) -> None:
    """Keeps the message and moves the step marker forward (never back) for the progress view."""
    low = msg.lower()
    cur = _status.get("step", 0)
    for i, (_key, _label, words) in enumerate(STEPS):
        if i >= cur and any(w in low for w in words):
            cur = i
    _status.update(message=msg, step=cur)
_lock = threading.Lock()


def status() -> dict:
    s = load_settings()
    st = load_state()
    chans = []
    for c in s["channels"]:
        cst = st["channels"].get(c["name"], {})
        chans.append({**c, "connected": connected(c["name"]), "last_made": cst.get("last_made"),
                      "used": len(cst.get("used", []))})
    safe = {k: v for k, v in s.items() if k != "anthropic_key"} | {"has_anthropic_key": bool(s.get("anthropic_key")),
                                                                   "channels": chans}
    job = {"running": _status["running"], "message": _status.get("message", ""), "step": _status.get("step", 0),
           "steps": [label for _k, label, _w in STEPS], "channel": _status.get("channel"), "topic": _status.get("topic"),
           "length": _status.get("length"), "started": _status.get("started"), "queue": _status.get("queue", [])}
    return {"settings": safe, "running": _status["running"], "message": _status["message"], "job": job,
            "log": list(reversed(st["log"][-60:])), "client_secret": bool(find_client_secret()),
            "last_run_day": st.get("last_run_day"), "claude_cost": _claude_cost()}


def _claude_cost() -> dict:
    try:
        import claude_usage

        return claude_usage.this_month()
    except Exception:
        return {}


def run_now(only: Optional[str] = None, length: Optional[str] = None, brief: str = "") -> bool:
    """only: one channel; length: "short"/"long" for this video (else the channel's own); brief: your own topic notes."""
    with _lock:
        if _status["running"]:
            return False
        _status.update(running=True, message="Starting...", step=0, channel=None, topic=None, length=None,
                       started=datetime.now().isoformat(timespec="seconds"), queue=[])

    def job():
        try:
            settings = load_settings()
            st = load_state()
            st["last_run_day"] = datetime.now().date().isoformat()
            _save_state(st)
            today = datetime.now()
            for chan in settings["channels"]:
                if only and chan["name"] != only:
                    continue
                if not only and (not chan["enabled"] or not due(chan, st, today)):
                    continue
                if length in ("short", "long"):
                    chan = {**chan, "length": length}
                _status.update(channel=chan["name"], length=chan["length"], step=0, topic=None,
                               started=datetime.now().isoformat(timespec="seconds"))
                try:
                    make_one(chan, settings, st, _progress, brief=brief if only else "")
                except Exception as exc:
                    _log(st, chan["name"], f"{type(exc).__name__}: {exc}", False)
                    traceback.print_exc()
        finally:
            _status.update(running=False, message="")
    threading.Thread(target=job, daemon=True).start()
    return True


def _scheduler() -> None:
    while True:
        try:
            s = load_settings()
            if s["enabled"]:
                now = datetime.now()
                st = load_state()
                if st.get("last_run_day") != now.date().isoformat() and now.strftime("%H:%M") >= s["run_time"]:
                    run_now()
        except Exception:
            traceback.print_exc()
        time.sleep(60)


_started = False


def start_scheduler() -> None:
    global _started
    if not _started:
        _started = True
        threading.Thread(target=_scheduler, daemon=True).start()


# ---------- review: you watch it, then approve ----------

def review_list() -> list[dict]:
    from producer import CONTENT_ROOT

    out = []
    for item in load_state()["review"]:
        vdir = CONTENT_ROOT / item["slug"]
        hooks = _read(vdir / "hooks.json", {"hooks": [], "chosen": None})
        thumbs = [n for n in (1, 2, 3) if (vdir / f"thumb_{n}.jpg").exists()]
        checks = _read(vdir / "checks.json", {})
        out.append({**item, "hooks": hooks.get("hooks", [])[:5], "chosen_hook": hooks.get("chosen"), "thumbs": thumbs,
                    "facts": (checks.get("facts") or [])[:40], "fact_error": checks.get("fact_error", ""),
                    "originality": checks.get("originality") or {}, "connected": connected(item["channel"]),
                    "end_screen": (vdir / "end_screen.json").exists(),
                    "exists": (vdir / "final.mp4").exists()})
    return out


def video_file(slug: str) -> Optional[Path]:
    from producer import CONTENT_ROOT

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", slug or ""):
        return None
    vdir = CONTENT_ROOT / slug
    for name in ("final_edited.mp4", "final.mp4"):
        if (vdir / name).exists():
            return vdir / name
    return None


def import_ready() -> int:
    """Finished videos shipped in ready_videos/ (a .json next to each .mp4) are copied into content/<slug>,
    so they show in My videos with Play / Download / Post to YouTube. Already-imported ones are skipped."""
    from producer import CONTENT_ROOT

    n = 0
    for mf in sorted(READY_DIR.glob("*.json")) if READY_DIR.exists() else []:
        item = _read(mf, {})
        slug, video = str(item.get("slug", "")), READY_DIR / str(item.get("video", ""))
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", slug) or not video.is_file() or (CONTENT_ROOT / slug).exists():
            continue
        vdir = CONTENT_ROOT / slug
        vdir.mkdir(parents=True)
        shutil.copyfile(video, vdir / "final.mp4")
        cover = READY_DIR / str(item.get("cover", ""))
        if item.get("cover") and cover.is_file():
            shutil.copyfile(cover, vdir / "thumb_1.jpg")
        (vdir / "metadata.json").write_text(json.dumps({"youtube": {"title": item.get("title", slug), "description": item.get("description", ""),
                                                                     "tags": item.get("tags", [])}}, indent=2, ensure_ascii=False), encoding="utf-8")
        (vdir / "notes.txt").write_text(f"{item.get('channel', '')} - {item.get('title', '')}\n", encoding="utf-8")
        if item.get("posted"):
            st = load_state()
            _log(st, item.get("channel", ""), f"Posted by hand: {item.get('title', slug)}", True, slug=slug,
                 url=item.get("posted") if str(item.get("posted")).startswith("http") else "https://studio.youtube.com")
        n += 1
    return n


def post_now(slug: str) -> dict:
    """Uploads a finished video from My videos to its channel, public right away."""
    from producer import CONTENT_ROOT

    video = video_file(slug)
    if video is None:
        raise AutopilotError("The video file is missing.")
    st = load_state()
    if any(e.get("slug") == slug and e.get("url") for e in st["log"]):
        raise AutopilotError("This video is already on YouTube.")
    vdir = CONTENT_ROOT / slug
    meta = (_read(vdir / "metadata.json", {}).get("youtube") or {})
    first = (vdir / "notes.txt").read_text(encoding="utf-8").splitlines()[:1] if (vdir / "notes.txt").exists() else []
    channel = first[0].split(" - ", 1)[0].strip() if first and " - " in first[0] else ""
    if not channel:
        raise AutopilotError("This video doesn't say which channel it's for.")
    if not connected(channel):
        raise AutopilotError(f"Connect {channel}'s YouTube first: on this page, Channels -> Connect YouTube (one time, on the PC).")
    from publishing import upload_to_youtube

    title = str(meta.get("title") or slug)[:100]
    vid = upload_to_youtube(video, title, str(meta.get("description") or ""), [str(t) for t in meta.get("tags") or []][:30],
                            client_secret_path=str(CLIENT_SECRET), token_path=str(token_path(channel)), privacy_status="public")
    st = load_state()
    st["review"] = [r for r in st["review"] if r["slug"] != slug]
    _log(st, channel, f"Posted to YouTube: {title}", True, slug=slug, url=f"https://youtu.be/{vid}")
    return {"video_id": vid, "url": f"https://youtu.be/{vid}"}


def all_videos(limit: int = 60) -> list[dict]:
    """Every video made (newest first) with its title, channel, length, thumbnail and what happened to it."""
    from producer import CONTENT_ROOT

    try:
        import_ready()
    except OSError:
        pass
    if not CONTENT_ROOT.exists():
        return []
    st = load_state()
    waiting = {r["slug"] for r in st["review"]}
    status: dict[str, dict] = {}
    for entry in st["log"]:  # later log lines win
        if entry.get("slug"):
            status[entry["slug"]] = entry
    out = []
    dirs = [d for d in CONTENT_ROOT.iterdir() if d.is_dir() and not d.name.startswith(("_", "."))]
    for d in sorted(dirs, key=lambda d: d.stat().st_mtime, reverse=True)[:limit]:
        video = video_file(d.name)
        meta = _read(d / "metadata.json", {})
        title = str((meta.get("youtube") or {}).get("title") or d.name.replace("-", " ").capitalize())
        notes = (d / "notes.txt").read_text(encoding="utf-8", errors="replace").splitlines()[:1] if (d / "notes.txt").exists() else []
        channel = notes[0].split(" - ", 1)[0] if notes and " - " in notes[0] else ""
        log = status.get(d.name, {})
        if d.name in waiting:
            state = "review"
        elif log.get("url"):
            state = "uploaded"
        elif "Skipped" in log.get("msg", ""):
            state = "skipped"
        elif video is None:
            state = "failed"
        else:
            state = "made"
        size = 0
        try:
            if video:
                from video_assembler import get_video_dimensions
                w, h = get_video_dimensions(video)
                size = 1 if h > w else 0
        except Exception:
            pass
        out.append({"slug": d.name, "title": title, "channel": channel, "state": state, "url": log.get("url"),
                    "has_video": video is not None, "thumb": (d / "thumb_1.jpg").exists(), "short": bool(size),
                    "made": datetime.fromtimestamp(d.stat().st_mtime).isoformat(timespec="minutes")})
    return out


def approve(slug: str, title: Optional[str] = None, thumb: int = 1) -> dict:
    st = load_state()
    item = next((r for r in st["review"] if r["slug"] == slug), None)
    if item is None:
        raise AutopilotError("That video is not in the Review list any more.")
    chan = next((c for c in load_settings()["channels"] if c["name"] == item["channel"]), None)
    hour = chan["publish_hour"] if chan else 17
    if not connected(item["channel"]):
        raise AutopilotError(f"Connect {item['channel']}'s YouTube first (Connect YouTube button).")
    video = video_file(slug)
    if video is None:
        raise AutopilotError("The video file is missing.")
    from publishing import upload_to_youtube

    title = (title or item["title"]).strip()[:100]
    when = publish_time(hour)
    vid = upload_to_youtube(video, title, item.get("description", ""), item.get("tags", []),
                            client_secret_path=str(CLIENT_SECRET), token_path=str(token_path(item["channel"])),
                            publish_at=when)
    tpath = thumb_file(slug, int(thumb or 1))
    if tpath:
        _set_thumb(vid, tpath, item["channel"], st)
    st["review"] = [r for r in st["review"] if r["slug"] != slug]
    _log(st, item["channel"], f"Approved and uploaded: {title} (goes public {when})", True, slug=slug,
         url=f"https://youtu.be/{vid}")
    return {"video_id": vid, "publish_at": when}


def _set_thumb(video_id: str, path: Path, channel: str, st: dict) -> None:
    try:
        from publishing import set_thumbnail

        set_thumbnail(video_id, path, str(CLIENT_SECRET), str(token_path(channel)))
    except Exception as exc:  # most often: the channel isn't phone-verified for custom thumbnails yet
        _log(st, channel, f"Video uploaded but the thumbnail wasn't set ({type(exc).__name__}: {exc}). "
                          "Verify the channel by phone at youtube.com/verify, then set it in YouTube Studio.", False)


def thumb_file(slug: str, n: int) -> Optional[Path]:
    from producer import CONTENT_ROOT

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", slug or "") or n not in (1, 2, 3):
        return None
    p = CONTENT_ROOT / slug / f"thumb_{n}.jpg"
    return p if p.exists() else None


def mark_uploaded(slug: str, url: str, title: Optional[str] = None) -> dict:
    """You uploaded it yourself in YouTube Studio: it leaves the Review list, and its link goes in the log -
    the weekly learning reads its views from there, exactly as for videos the Autopilot uploads."""
    import playbook
    from producer import CONTENT_ROOT

    vid = playbook._video_id(url)
    if not vid:
        raise AutopilotError("Paste the video's YouTube link (for example https://youtu.be/... or the Studio link).")
    st = load_state()
    item = next((r for r in st["review"] if r["slug"] == slug), None)
    if item is None:
        raise AutopilotError("That video is not in the Review list any more.")
    title = (title or item["title"]).strip()[:100]
    meta_path = CONTENT_ROOT / slug / "metadata.json"
    if title != item["title"] and meta_path.exists():  # the title you really used is the one the learning should see
        meta = _read(meta_path, {})
        meta.setdefault("youtube", {})["title"] = title
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    st["review"] = [r for r in st["review"] if r["slug"] != slug]
    _log(st, item["channel"], f"Uploaded by you: {title}", True, slug=slug, url=f"https://youtu.be/{vid}",
         topic=item.get("topic"))
    return {"video_id": vid}


def upload_text(slug: str) -> dict:
    """Title, description and tags ready to paste into YouTube Studio."""
    from producer import CONTENT_ROOT

    item = next((r for r in load_state()["review"] if r["slug"] == slug), None) or {}
    meta = (_read(CONTENT_ROOT / slug / "metadata.json", {}).get("youtube") or {}) if video_file(slug) else {}
    tags = [str(t).strip().lstrip("#") for t in (item.get("tags") or meta.get("tags") or []) if str(t).strip()]
    return {"title": str(item.get("title") or meta.get("title") or ""), "description": str(item.get("description") or meta.get("description") or ""),
            "tags": ", ".join(tags)[:480]}  # Studio's tag box takes about 500 characters


def reject(slug: str) -> None:
    st = load_state()
    item = next((r for r in st["review"] if r["slug"] == slug), None)
    st["review"] = [r for r in st["review"] if r["slug"] != slug]
    if item:
        _log(st, item["channel"], f"Skipped (not uploaded): {item['title']}", True, slug=slug)
    else:
        _save_state(st)


# ---------- stock media keys (Pexels / Pixabay) ----------

ENV_FILE = APP_DIR / ".env"
MEDIA_KEYS = {"pexels": "PEXELS_API_KEY", "pixabay": "PIXABAY_API_KEY"}


def media_keys() -> dict:
    """Which keys are set - never the keys themselves."""
    import os

    return {name: bool(os.environ.get(env)) for name, env in MEDIA_KEYS.items()}


def save_media_keys(data: dict) -> dict:
    """Writes the given keys into .env (kept on this PC only) and uses them right away. Empty = unchanged."""
    import os

    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    for name, env in MEDIA_KEYS.items():
        val = str(data.get(name) or "").strip()
        if not val:
            continue
        if not re.fullmatch(r"[A-Za-z0-9_\-]{10,120}", val):
            raise AutopilotError(f"That {name.capitalize()} key doesn't look right - copy it again from the website.")
        lines = [ln for ln in lines if not ln.startswith(env + "=")] + [f"{env}={val}"]
        os.environ[env] = val
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return media_keys()
