"""Channel playbooks: the rules each channel's videos follow, and how they get better over time.

A playbook (playbooks/<channel>.json) holds the channel's format, script
structure, hook rules, voice, editing pace and the 5 reference channels it
learns from. Two things make it improve every week:

  1. study_references(channel)  - on your PC: downloads a few of each reference
     channel's most-viewed videos (yt-dlp), writes down every word (Whisper),
     measures cuts, speaking speed and hook (viral.py), and saves the averages
     and the hook/structure patterns. Only the PATTERN is kept, never their
     words or footage.
  2. learn(channel)             - reads the views, likes and comments of this
     channel's own uploaded videos, compares the best ones with the worst
     ones (title, hook, opening, length) and asks the AI writer for a few
     short lessons. The newest lessons are added to every new script prompt,
     so each video is written with what the last ones taught.

Everything it learns is saved in playbooks/learned/<channel>.json (stays on
this PC). The playbook files themselves are never overwritten.
"""
from __future__ import annotations

import json
import re
import statistics
import threading
import traceback
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

APP_DIR = Path(__file__).resolve().parent
PLAYBOOK_DIR = APP_DIR / "playbooks"
LEARNED_DIR = PLAYBOOK_DIR / "learned"
MAX_LESSONS = 12          # newest lessons kept in the prompt
MIN_VIDEOS_TO_LEARN = 4   # fewer uploads than this tells nothing yet

ProgressCB = Callable[[str], None]


class PlaybookError(RuntimeError):
    pass


def slug(channel: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", channel.lower()).strip("_")


def _read(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return json.loads(json.dumps(default))


def load(channel: str) -> Optional[dict]:
    """The channel's playbook, or None if it has none."""
    path = PLAYBOOK_DIR / f"{slug(channel)}.json"
    return _read(path, None) if path.exists() else None


def load_learned(channel: str) -> dict:
    return _read(LEARNED_DIR / f"{slug(channel)}.json", {"lessons": [], "measured": {}, "history": []})


def save_learned(channel: str, data: dict) -> None:
    LEARNED_DIR.mkdir(parents=True, exist_ok=True)
    (LEARNED_DIR / f"{slug(channel)}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


TOPICS_DIR = PLAYBOOK_DIR / "topics"


def _topic_items(items) -> list[dict]:
    return [{"title": str(t["title"]).strip(), "angle": str(t.get("angle", "")).strip()}
            for t in (items if isinstance(items, list) else []) if isinstance(t, dict) and str(t.get("title", "")).strip()]


def _extra_topics_file(channel: str) -> Path:
    # next to the lessons, outside the files update.bat replaces, so refills are never overwritten
    return LEARNED_DIR / f"{slug(channel)}.topics.json"


def queued_topics(channel: str) -> list[dict]:
    """The planned topics, in order: yours (playbooks/topics/<channel>.json) first, then the ones the AI added
    when those ran out (playbooks/learned/<channel>.topics.json). [{"title", "angle"}]"""
    return _topic_items(_read(TOPICS_DIR / f"{slug(channel)}.json", [])) + \
        _topic_items(_read(_extra_topics_file(channel), []))


def _topic_key(title: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", title.lower())[:80]


TOPIC_PROMPT = """You plan the next videos of the faceless YouTube channel "{channel}".

{guide}

Already made or planned - do NOT repeat these or make a near-copy of one:
{used}
{news}
Write {n} NEW topics that fit this channel's format exactly, in the same style as the planned ones above.
Each must be about something real and checkable (no invented events, people or numbers) and have one
surprising angle that pays off at the end. Mix them up: not two about the same subject.

Return ONLY a JSON list: [{{"title": "...", "angle": "one sentence: the surprising angle and the payoff"}}]"""


def refill_topics(channel: str, writer, used: list[str], n: int = 10, news: list[str] | None = None) -> list[dict]:
    """Asks the AI for n new on-format topics and adds them to the channel's queue. Returns the new ones."""
    from json_utils import extract_json_items

    planned = [t["title"] for t in queued_topics(channel)]
    seen = {_topic_key(t) for t in planned} | {_topic_key(u) for u in used}
    shown = (planned + [u for u in used if u])[-80:]
    news_txt = ("\nToday's news headlines - use one ONLY if it truly fits the format:\n" +
                "\n".join(f"- {h}" for h in news[:15]) + "\n") if news else ""
    raw = writer._call_model(TOPIC_PROMPT.format(channel=channel, guide=guide(channel) or f"Channel: {channel}",
                                                 used="\n".join(f"- {t}" for t in shown) or "- (none yet)",
                                                 news=news_txt, n=n), 1500)
    fresh = []
    for t in _topic_items(extract_json_items(raw) or []):
        k = _topic_key(t["title"])
        if k and k not in seen:
            seen.add(k)
            fresh.append(t)
    if fresh:
        LEARNED_DIR.mkdir(parents=True, exist_ok=True)
        path = _extra_topics_file(channel)
        path.write_text(json.dumps(_topic_items(_read(path, [])) + fresh, indent=2, ensure_ascii=False), encoding="utf-8")
    return fresh


def all_channels() -> list[str]:
    return [(_read(p, {}).get("channel") or p.stem) for p in sorted(PLAYBOOK_DIR.glob("*.json"))]


# ------------------------------------------------------------ prompt text

def guide(channel: str, part: str = "script") -> str:
    """The playbook as plain instructions for the AI writer; '' if the channel has no playbook.

    part: "script" (structure, rules, voice, lessons) or "hook" (hook rules and lessons only)."""
    pb = load(channel)
    if not pb:
        return ""
    learned = load_learned(channel)
    lines = [f'CHANNEL PLAYBOOK for "{pb.get("channel", channel)}" ({pb.get("length", "")}). Follow it.']
    hook = pb.get("hook") or {}
    if part == "script":
        s = pb.get("script") or {}
        if s.get("structure"):
            lines.append("Structure:\n" + "\n".join(f"- {b}" for b in s["structure"]))
        if s.get("rules"):
            lines.append("Rules:\n" + "\n".join(f"- {r}" for r in s["rules"]))
        voice = pb.get("voice") or {}
        if voice.get("style"):
            lines.append(f"Narration tone: {voice['style']}.")
    if hook.get("types") or hook.get("rules"):
        lines.append("Hook: use one of these types: " + "; ".join(hook.get("types") or []) + ".")
        lines += [f"- {r}" for r in hook.get("rules") or []]
    m = learned.get("measured") or {}
    if part == "script" and m.get("words_per_sec"):
        lines.append(f"The reference channels' best videos speak about {m['words_per_sec']} words per second"
                     + (f" and their hooks are mostly: {', '.join(m.get('hook_types', [])[:3])}" if m.get("hook_types") else "") + ".")
    lessons = (learned.get("lessons") or [])[-MAX_LESSONS:]
    if lessons:
        lines.append("Lessons from this channel's own results (newest last) - apply them:\n"
                     + "\n".join(f"- {x['text'] if isinstance(x, dict) else x}" for x in lessons))
    if pb.get("avoid"):
        lines.append("Never: " + "; ".join(pb["avoid"]) + ".")
    return "\n".join(lines)


def editing_pace(channel: str) -> Optional[float]:
    """Seconds per shot for this channel: measured from the reference videos if studied, else the playbook's range middle."""
    m = load_learned(channel).get("measured") or {}
    if m.get("sec_per_cut"):
        return float(m["sec_per_cut"])
    pb = load(channel) or {}
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str((pb.get("editing") or {}).get("sec_per_cut", "")))]
    return round(sum(nums) / len(nums), 1) if nums else None


# ------------------------------------------------------------ 1. study the reference channels

def _channel_url(name: str) -> str:
    if name.startswith("http"):
        return name
    return f"https://www.youtube.com/@{re.sub(r'[^A-Za-z0-9_.-]', '', name)}"


def find_channel_url(name: str) -> Optional[str]:
    """A channel's URL found by a YouTube search for its name: the channel most of the top results come from."""
    import yt_dlp

    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True}) as y:
        info = y.extract_info(f"ytsearch10:{name}", download=False) or {}
    counts: dict[str, int] = {}
    want = re.sub(r"[^a-z0-9]", "", name.lower())
    for e in info.get("entries") or []:
        url, title = e.get("channel_url") or "", re.sub(r"[^a-z0-9]", "", str(e.get("channel") or "").lower())
        if url:
            counts[url] = counts.get(url, 0) + (5 if want and (want in title or title in want) else 1)
    return max(counts, key=counts.get) if counts else None


def top_videos(channel_name_or_url: str, n: int = 2, shorts: bool = False, scan: int = 40) -> list[dict]:
    """The n most-viewed of a channel's latest `scan` uploads (yt-dlp, no API key).
    A name whose @handle doesn't exist is looked up with a YouTube search."""
    import yt_dlp

    opts = {"quiet": True, "no_warnings": True, "extract_flat": True, "playlistend": scan}
    tab = "/shorts" if shorts else "/videos"
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(_channel_url(channel_name_or_url).rstrip("/") + tab, download=False) or {}
    except Exception:
        found = None if channel_name_or_url.startswith("http") else find_channel_url(channel_name_or_url)
        if not found:
            raise
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(found.rstrip("/") + tab, download=False) or {}
    entries = [e for e in info.get("entries") or [] if e and e.get("id")]
    entries.sort(key=lambda e: e.get("view_count") or 0, reverse=True)
    return [{"id": e["id"], "title": e.get("title", ""), "views": e.get("view_count"),
             "url": f"https://www.youtube.com/watch?v={e['id']}"} for e in entries[:n]]


def summarize_studies(studies: list[dict]) -> dict:
    """Averages and the most common patterns from viral.analyze() results."""
    stats = [s.get("stats") or {} for s in studies]

    def med(key):
        vals = [float(x[key]) for x in stats if isinstance(x.get(key), (int, float)) and x.get(key)]
        return round(statistics.median(vals), 2) if vals else None

    def common(key, n=4):
        counts: dict[str, int] = {}
        for s in studies:
            v = (s.get("formula") or {}).get(key)
            for item in (v if isinstance(v, list) else [v]):
                if item:
                    k = str(item).strip().lower()[:80]
                    counts[k] = counts.get(k, 0) + 1
        return [k for k, _ in sorted(counts.items(), key=lambda kv: -kv[1])][:n]

    return {
        "videos_studied": len(studies),
        "duration": med("duration"),
        "words_per_sec": med("words_per_sec"),
        "sec_per_cut": med("sec_per_cut"),
        "first_word_at": med("first_word_at"),
        "hook_question_share": round(sum(1 for x in stats if x.get("hook_is_question")) / len(stats), 2) if stats else None,
        "hook_number_share": round(sum(1 for x in stats if x.get("hook_has_number")) / len(stats), 2) if stats else None,
        "hook_types": common("hook_type"),
        "tricks": common("retention_tricks", 6),
        "endings": common("ending_type", 3),
        "examples": [{"title": (s.get("meta") or {}).get("title"), "channel": (s.get("meta") or {}).get("channel"),
                      "hook_3s": (s.get("stats") or {}).get("hook_3s"),
                      "structure": (s.get("formula") or {}).get("structure", [])[:8]} for s in studies],
    }


def study_references(channel: str, per_channel: int = 2, progress: ProgressCB = lambda m: None, writer=None) -> dict:
    """Analyzes the reference channels' top videos and saves what's measured. Runs on your PC (needs ffmpeg + yt-dlp)."""
    import viral

    pb = load(channel)
    if not pb:
        raise PlaybookError(f"No playbook for '{channel}' in playbooks/.")
    shorts = pb.get("format") == "short"
    studies, failed = [], []
    for ref in pb.get("references") or []:
        try:
            progress(f"{ref['name']}: finding its most-viewed {'Shorts' if shorts else 'videos'}...")
            try:
                picks = top_videos(ref.get("url") or ref["name"], per_channel, shorts=shorts)
            except Exception:
                if not ref.get("url"):
                    raise
                picks = top_videos(ref["name"], per_channel, shorts=shorts)  # the saved link moved: search the name
            for v in picks:
                progress(f"{ref['name']}: studying '{v['title'][:50]}'...")
                studies.append(viral.analyze(v["url"], progress, writer))
        except Exception as exc:  # one channel failing (renamed handle, no network) doesn't stop the rest
            failed.append(f"{ref['name']}: {type(exc).__name__}: {exc}"[:200])
    if not studies:
        raise PlaybookError("Could not study any reference video. " + " | ".join(failed))
    learned = load_learned(channel)
    learned["measured"] = summarize_studies(studies)
    learned["measured"]["studied"] = datetime.now().isoformat(timespec="minutes")
    learned["measured"]["failed"] = failed
    save_learned(channel, learned)
    progress(f"Done: studied {len(studies)} videos" + (f", {len(failed)} channel(s) failed" if failed else ""))
    return learned["measured"]


# ------------------------------------------------------------ 2. learn from our own results

LESSON_PROMPT = """You are the head of strategy for the faceless YouTube channel "{channel}".
Below are this channel's uploaded videos, best first, with a performance score (views per day relative to the channel's median: 1.0 = typical).

{rows}

Compare the TOP videos with the BOTTOM videos. Find what the top ones do differently in the title, the hook (first lines) and the length.
Give 3 to 5 lessons the next scripts must apply. Each lesson: one short, concrete instruction (max 25 words), based only on the data above. No generic advice.
Already known lessons (don't repeat them): {known}
Answer with JSON only: ["lesson 1", "lesson 2", ...]"""


def _video_id(url: str) -> Optional[str]:
    """The 11-character id from any YouTube link (watch, youtu.be, Shorts, Studio) or the bare id."""
    url = (url or "").strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url
    m = re.search(r"(?:youtu\.be/|v=|shorts/|/video/|/live/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])", url)
    return m.group(1) if m else None


def own_videos(channel: str) -> list[dict]:
    """This channel's uploaded videos from the Autopilot log, with their title and opening."""
    from autopilot import load_state
    from producer import CONTENT_ROOT

    seen, out = set(), []
    for e in load_state().get("log", []):
        vid = _video_id(e.get("url", ""))
        if not vid or vid in seen or (e.get("channel") or "").lower() != channel.lower():
            continue
        seen.add(vid)
        vdir = CONTENT_ROOT / (e.get("slug") or "_none_")
        script = (vdir / "script.txt").read_text(encoding="utf-8", errors="replace") if (vdir / "script.txt").exists() else ""
        meta = _read(vdir / "metadata.json", {}).get("youtube") or {}
        out.append({"id": vid, "slug": e.get("slug"), "title": meta.get("title") or e.get("topic") or "",
                    "opening": " ".join(script.split()[:60]), "words": len(script.split())})
    return out


def fetch_stats(video_id: str) -> dict:
    """Public views/likes/comments/upload date of one video (yt-dlp, no API key)."""
    import yt_dlp

    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True}) as y:
        info = y.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False) or {}
    return {k: info.get(k) for k in ("view_count", "like_count", "comment_count", "upload_date", "duration", "title")}


def score_videos(videos: list[dict], today: Optional[datetime] = None) -> list[dict]:
    """Adds 'score': views per day divided by the channel's median views per day. Best first."""
    today = today or datetime.now()
    for v in videos:
        try:
            age = max(1, (today - datetime.strptime(str(v.get("upload_date")), "%Y%m%d")).days)
        except ValueError:
            age = 30
        v["per_day"] = (v.get("view_count") or 0) / age
    med = statistics.median([v["per_day"] for v in videos]) if videos else 0
    for v in videos:
        v["score"] = round(v["per_day"] / med, 2) if med else 0.0
    return sorted(videos, key=lambda v: v["score"], reverse=True)


def learn(channel: str, progress: ProgressCB = lambda m: None, writer=None, stats_fn=fetch_stats) -> dict:
    """Reads this channel's results and adds new lessons for the next scripts."""
    videos = own_videos(channel)
    if len(videos) < MIN_VIDEOS_TO_LEARN:
        return {"lessons": [], "note": f"Only {len(videos)} uploaded video(s) - learning starts at {MIN_VIDEOS_TO_LEARN}."}
    for v in videos:
        progress(f"Reading stats: {v['title'][:50]}")
        try:
            v.update({k: val for k, val in stats_fn(v["id"]).items() if val is not None and k != "title"})
        except Exception as exc:
            v["error"] = str(exc)[:120]
    videos = score_videos([v for v in videos if "view_count" in v])
    if len(videos) < MIN_VIDEOS_TO_LEARN:
        return {"lessons": [], "note": "Could not read enough video stats from YouTube."}
    rows = "\n".join(
        f"{i + 1}. score {v['score']} | {v.get('view_count')} views, {v.get('like_count') or 0} likes, "
        f"{v.get('comment_count') or 0} comments | {round((v.get('duration') or 0) / 60, 1)} min | TITLE: {v['title']} | "
        f"OPENING: {v['opening']}" for i, v in enumerate(videos))
    learned = load_learned(channel)
    known = [x["text"] if isinstance(x, dict) else x for x in learned.get("lessons", [])][-MAX_LESSONS:]
    if writer is None:
        from viral import _writer
        writer = _writer()
    raw = writer._call_model(LESSON_PROMPT.format(channel=channel, rows=rows[:9000], known=json.dumps(known)), 900)
    from json_utils import extract_json_items

    new = [str(x).strip() for x in (extract_json_items(raw) or []) if isinstance(x, (str, int, float)) and str(x).strip()][:5]
    stamp = datetime.now().isoformat(timespec="minutes")
    learned["lessons"] = (learned.get("lessons", []) + [{"text": t, "added": stamp} for t in new])[-40:]
    learned["history"] = (learned.get("history", []) + [{"when": stamp, "videos": len(videos),
                          "best": videos[0]["title"], "best_score": videos[0]["score"],
                          "worst": videos[-1]["title"], "worst_score": videos[-1]["score"]}])[-52:]
    learned["last_learned"] = stamp
    save_learned(channel, learned)
    progress(f"{channel}: {len(new)} new lesson(s)")
    return {"lessons": new, "videos": len(videos), "best": videos[0]["title"]}


def learning_due(channel: str, days: int = 7, now: Optional[datetime] = None) -> bool:
    last = load_learned(channel).get("last_learned")
    if not last:
        return True
    return ((now or datetime.now()) - datetime.fromisoformat(last)).days >= days


# ------------------------------------------------------------ background jobs for the web page

_status: dict = {"running": False, "message": "", "error": None, "result": None}
_lock = threading.Lock()


def status() -> dict:
    return dict(_status)


def start(kind: str, channel: str) -> bool:
    """kind: 'study' or 'learn'. Returns False if a job is already running."""
    with _lock:
        if _status["running"]:
            return False
        _status.update(running=True, message=f"Starting {kind} for {channel}...", error=None, result=None)

    def run():
        try:
            fn = study_references if kind == "study" else learn
            _status["result"] = fn(channel, progress=lambda m: _status.update(message=m))
            _status["message"] = "Done"
        except Exception as exc:
            _status["error"] = f"{type(exc).__name__}: {exc}"
            traceback.print_exc()
        finally:
            _status["running"] = False

    threading.Thread(target=run, daemon=True).start()
    return True


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3 or sys.argv[1] not in ("study", "learn", "show"):
        print('Usage: python playbook.py study|learn|show "How They Profit"')
        print("Channels:", ", ".join(all_channels()))
        raise SystemExit(1)
    cmd, chan = sys.argv[1], " ".join(sys.argv[2:])
    if cmd == "show":
        print(guide(chan) or f"No playbook for {chan}")
    elif cmd == "study":
        print(json.dumps(study_references(chan, progress=print), indent=2, ensure_ascii=False))
    else:
        print(json.dumps(learn(chan, progress=print), indent=2, ensure_ascii=False))
