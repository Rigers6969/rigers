"""Clip Factory - turns one long video into up to 100 vertical Shorts.

1. Whisper writes down every word (with its exact time).
2. Ollama rates every possible moment for how viral it could be.
3. The best moments are cut to 1080x1920 with word-by-word captions,
   best first - clip 1 can be downloaded while 2, 3, 4... are still being made.

Run it by double-clicking start.bat, or:
    python clip_app.py
then open http://localhost:5003
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import threading
import time
import zipfile
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory

import ai
import alerts
import campaign
import channel_stats
import whop
import learn
import downloader
import moments
import permissions
import policy
import post
import commentary
import style_copy
import style_library
import publisher
import renderer
import thumbnail
import transcriber
import translate
import tracker
import trends
import upload_text

APP_DIR = Path(__file__).resolve().parent
INPUT_DIR = APP_DIR / "input"
OUTPUT_DIR = APP_DIR / "output"
GAMEPLAY_DIR = APP_DIR / "gameplay"   # background gameplay videos for the "clip + gameplay" layout
MUSIC_DIR = APP_DIR / "music"         # no-copyright background music (e.g. from YouTube's Audio Library)
MUSIC_VOLUMES = {"low": 0.12, "medium": 0.2, "high": 0.3}
PORT = 5003
DEFAULT_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
if not DEFAULT_HOST.startswith("http"):
    DEFAULT_HOST = "http://" + DEFAULT_HOST
VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".flv", ".wmv", ".ts"}
RUN_ID_RE = re.compile(r"^(\d{8}-\d{6}-[a-z0-9-]{0,40}|[a-z0-9][a-z0-9-]{0,40})$")  # old runs: date-name; now: one folder per video
CLIP_FILE_RE = re.compile(r"^clip_\d{3}(_cover|_thumb)?\.(mp4|jpg)$")
MAX_CLIPS = 100

app = Flask(__name__)
runs: dict[str, dict] = {}  # runs started since the app opened (the rest are read from disk)
state_lock = threading.Lock()
active_run: dict = {"id": None}


# ---------- helpers ----------

def slugify(text: str, limit: int = 40) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:limit].strip("-") or "video"


def safe_filename(text: str, limit: int = 60) -> str:
    text = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "", text).strip(" .")
    return text[:limit].strip() or "clip"


def fmt_time(seconds: float) -> str:
    seconds = int(max(0, seconds))
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}" if seconds >= 3600 else f"{seconds // 60}:{seconds % 60:02d}"


def save_run(run: dict) -> None:
    path = OUTPUT_DIR / run["id"] / "run.json"
    tmp = path.with_suffix(".tmp")
    with state_lock:
        tmp.write_text(json.dumps(run, indent=2), encoding="utf-8")
        os.replace(tmp, path)


def load_run(run_id: str) -> dict | None:
    if not RUN_ID_RE.match(run_id or ""):
        return None
    if run_id in runs:
        return runs[run_id]
    path = OUTPUT_DIR / run_id / "run.json"
    if not path.exists():
        return None
    try:
        run = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    if run.get("status") == "running":  # the app was closed in the middle of it
        run["status"] = "stopped"
        run["message"] = f"Stopped when the app was closed - {len(run.get('clips', []))} clip(s) were finished."
    return run


def _make_thumbs(source: Path, start: float, end: float, title: str, run_dir: Path, name: str) -> dict:
    """{cover, thumb} file names - a thumbnail problem never stops the clip itself."""
    try:
        thumbnail.make(source, start, end, title, run_dir / f"{name}_cover.jpg", run_dir / f"{name}_thumb.jpg")
        return {"cover": f"{name}_cover.jpg", "thumb": f"{name}_thumb.jpg"}
    except Exception:
        return {}


def public(run: dict) -> dict:
    out = {k: v for k, v in list(run.items()) if k not in ("source", "cancel")}
    out["clips"] = [
        dict(c, url=f"/files/{run['id']}/{c['file']}", download=f"/files/{run['id']}/{c['file']}?dl=1",
             poster=f"/files/{run['id']}/{c['poster']}" if c.get("poster") else None,
             cover=f"/files/{run['id']}/{c['cover']}" if c.get("cover") else None,
             thumb=f"/files/{run['id']}/{c['thumb']}" if c.get("thumb") else None)
        for c in run.get("clips", [])
    ]
    return out


# ---------- the pipeline ----------

def _clip_policy(result: dict, bleeped: int) -> dict:
    """What the page shows on each clip: verdict + short notes."""
    verdict = result["verdict"]
    notes = []
    for f in result["findings"]:
        if f["rule"] == "profanity" and f["where"] != "title" and bleeped:
            continue  # handled by the bleep
        if f["severity"] in ("yellow", "red"):
            notes.append(f"{f['why']} ({f['where']})")
    if bleeped:
        notes.append(f"{bleeped} swear word{'s' if bleeped != 1 else ''} bleeped")
        if verdict == "yellow" and not any(f["severity"] == "yellow" and not (f["rule"] == "profanity" and f["where"] != "title")
                                           for f in result["findings"]):
            verdict = "green"  # the only problem was swearing, and it's bleeped now
    return {"verdict": verdict, "notes": notes[:4]}

def run_pipeline(run: dict) -> None:
    s = run["settings"]
    source = Path(run["source"])
    cancelled = lambda: run.get("cancel", False)  # noqa: E731
    run_dir = OUTPUT_DIR / run["id"]

    def update(stage=None, message=None, percent=None, save=False):
        if stage is not None:
            run["stage"] = stage
        if message is not None:
            run["message"] = message
        if percent is not None:
            run["percent"] = round(percent, 1)
        if save:
            save_run(run)

    try:
        renderer.require_ffmpeg()
        info = renderer.probe(source)
        run["video_duration"] = info["duration"]
        if info["duration"] and info["duration"] < s["min_len"]:
            raise renderer.RenderError(f"This video is only {info['duration']:.0f}s long - shorter than the minimum clip length.")

        # 1. transcript (0-35%)
        update("transcribe", "Getting ready to transcribe...", 0, save=True)
        keys = ai.load_keys()
        cloud = bool(ai.cloud_transcribers(keys))
        words = transcriber.cached_words(source, "cloud") or transcriber.cached_words(source, s["whisper"])
        if words:
            update(message="Using the saved transcript from last time.", percent=35)
            run["engines"]["transcribe"] = "saved transcript"
        elif cloud and info["duration"]:
            words, tstats = ai.cloud_transcribe(
                source, info["duration"], keys, run_dir / "audio",
                local_fallback=lambda piece: transcriber.local_words(piece, s["whisper"]),
                progress=lambda m, p: update(message=m, percent=p * 0.35), cancelled=cancelled,
            )
            if not words:
                raise transcriber.TranscriptionError("No speech was found in this video - clips are cut around what's said, so it needs talking.")
            transcriber.save_cache(source, "cloud", words)
            run["engines"]["transcribe"] = ", ".join(
                f"{who}" if n == tstats["pieces"] else f"{who} ({n} of {tstats['pieces']} pieces)" for who, n in tstats["by"].items())
            if tstats["local"]:
                part = "the audio" if tstats["local"] == tstats["pieces"] else "part of the audio"
                run["warning"] = f"The cloud couldn't do {part} ({tstats['problem']}), so this PC did it."
        else:
            words = transcriber.transcribe(
                source, s["whisper"], cancelled=cancelled,
                progress=lambda m, p: update(message=m, percent=p * 0.35),
            )
            run["engines"]["transcribe"] = f"Whisper {s['whisper']} (this PC)"
        try:
            (run_dir / "audio").rmdir()
        except OSError:
            pass

        # 2. moments (35-50%)
        update("moments", "Looking for the best moments...", 35, save=True)
        sentences = moments.split_sentences(words, s["max_len"])
        candidates = moments.make_candidates(sentences, s["min_len"], s["max_len"])
        if s.get("c_ban"):
            candidates = [c for c in candidates if not campaign.mentions(c["text"], s["c_ban"])]
        if not candidates:
            raise renderer.RenderError(
                f"Couldn't find any {s['min_len']}-{s['max_len']}s stretch of speech - try a wider clip length."
            )
        brain = ai.build_brain(s, keys, report=lambda m: update(message=m))
        size = brain.batch_size if brain else moments.BATCH_SIZE
        batches = max(1, -(-len(candidates) // size))
        done_batches = {"n": 0}

        def scoring_progress(msg):
            m = re.search(r"batch (\d+) of", msg)
            if m:
                done_batches["n"] = int(m.group(1)) - 1
            update(message=msg, percent=35 + 15 * done_batches["n"] / batches)

        stats = moments.score_candidates(candidates, brain, progress=scoring_progress, cancelled=cancelled, kind=s["kind"],
                                         learned=learn.hint_for(s["channel_name"]) + campaign.ai_hint((s.get("c_focus") or []) + (s.get("focus") or []), s.get("c_ban") or [])
                                         + (f"\nWrite every title in {translate.LANGS[s['lang']]}, for {translate.LANGS[s['lang']]} viewers."
                                            if s.get("lang") else ""))
        if cancelled():
            raise transcriber.Cancelled()
        if brain and stats["fallback"]:
            why = "; ".join(brain.problems) or stats["ai_error"] or "the AI answers didn't make sense"
            run["warning"] = " ".join(filter(None, [run["warning"], (
                f"{stats['fallback']} of {len(candidates)} moments were rated by the built-in scorer ({why}).")]))
        elif brain and brain.problems:
            run["warning"] = " ".join(filter(None, [run["warning"], "; ".join(brain.problems)]))
        run["engines"]["moments"] = ", ".join(f"{name} ({n})" for name, n in stats["by"].items()) or "built-in scorer"
        try:  # loud, lively, fast-talking parts are where the best moments usually are
            moments.add_energy(candidates, moments.audio_energy(source), words)
        except Exception:
            pass
        run["stats"] = dict(stats, candidates=len(candidates))
        # YouTube rules: check every moment; clips that would break the rules are never picked
        blocked = 0
        for c in candidates:
            clip_words = [w for w in words if c["start"] - 0.05 <= w["start"] < c["end"] + 0.4]
            c["title"] = policy.clean_title(c["title"])
            c["policy"] = policy.scan(c["title"], words=clip_words, duration=c["end"] - c["start"])
            if s["safe_mode"] and c["policy"]["verdict"] == "red":
                c["score"] = -1
                blocked += 1
        allowed = [c for c in candidates if c["score"] >= 0]
        if blocked:
            run["policy_note"] = (f"{blocked} moment{'s' if blocked != 1 else ''} broke YouTube's rules "
                                  f"(slurs, harassment or sexual content) and {'were' if blocked != 1 else 'was'} skipped.")
        done_spans = [(c["start"], c["end"]) for c in run["clips"]]  # moments clipped before from this video
        if done_spans:
            allowed = [c for c in allowed if not any(c["start"] < b and c["end"] > a for a, b in done_spans)]
        picks = [moments.tighten_start(c, sentences, s["min_len"]) for c in moments.pick_best(allowed, s["count"])]
        base = max((c["n"] for c in run["clips"]), default=0)  # new clips are numbered after the old ones
        for c in picks:  # campaign: every title names who it must, and never who it mustn't
            c["title"] = campaign.fix_title(c["title"], s.get("c_must") or [], s.get("c_ban") or [])
        run["planned"] = base + len(picks)  # clip numbers go up to this (old clips of this video included)
        if len(picks) < s["count"]:
            run["note"] = (f"This video only has room for {len(picks)} separate clips of {s['min_len']}-{s['max_len']}s "
                           f"(they never overlap), so you'll get {len(picks)} instead of {s['count']}.")
        update("render", f"Found {len(picks)} moments - cutting clip 1...", 50, save=True)
        games = _GameplayPicker(s.get("gameplay", "")) if s["layout"] == "gameplay" else None
        tunes = _MusicPicker("" if s.get("music") == "mix" else s.get("music", "")) if s.get("music") else None
        if tunes and not tunes.files:
            run["warning"] = " ".join(filter(None, [run["warning"], "Background music is on, but the music folder is empty - add a track under Captions."]))
            tunes = None
        # captions in another language: translate every clip's lines now, in big batches (one AI call per ~40 lines)
        caption_sets: dict[int, list[dict]] = {}
        if s.get("lang") and s["captions"] != "none":
            lang_name = translate.LANGS[s["lang"]]
            update(message=f"Translating the captions into {lang_name}...")
            per_clip = [translate.lines_for(words, c["start"] - 0.15, c["end"] + 0.4) for c in picks]
            flat = [ln["text"] for lines in per_clip for ln in lines]
            done = translate.translate(brain, flat, s["lang"], s["kind"])
            by_ai = sum(1 for x in done if x)
            gaps = [i for i, x in enumerate(done) if x is None]
            if gaps:  # no AI (or it missed lines): the free translator does the rest
                update(message=f"Translating {len(gaps)} caption lines with the free translator...")
                for i, t in zip(gaps, translate.translate_free([flat[i] for i in gaps], s["lang"])):
                    done[i] = t
            by_free = sum(1 for x in done if x) - by_ai
            k = 0
            for n, lines in enumerate(per_clip, start=base + 1):
                caption_sets[n] = translate.timed_words(lines, done[k:k + len(lines)])
                k += len(lines)
            missing = sum(1 for x in done if x is None)
            if missing:
                why = translate.free_state["error"] or "no translator answered"
                run["warning"] = " ".join(filter(None, [run["warning"], f"{missing} of {len(done)} caption lines couldn't be "
                                                        f"translated ({why}) and stay in English. Add a free Gemini key in AI engines "
                                                        "for the best translations."]))
            who = ", ".join(filter(None, [f"AI: {by_ai}" if by_ai else "", f"free translator: {by_free}" if by_free else ""]))
            run["engines"]["captions"] = f"{lang_name} - {len(done) - missing} of {len(done)} lines" + (f" ({who})" if who else "")
        if s.get("lang"):
            # titles the built-in scorer made are in the spoken language - translate them too
            plain = [c for c in picks if c.get("source") == "heuristic"]
            if plain:
                got = translate.translate(brain, [c["title"] for c in plain], s["lang"], s["kind"])
                miss = [i for i, t in enumerate(got) if not t]
                for i, t in zip(miss, translate.translate_free([plain[i]["title"] for i in miss], s["lang"]) if miss else []):
                    got[i] = t
                for c, t in zip(plain, got):
                    if t:
                        c["title"] = campaign.fix_title(policy.clean_title(t.replace("***", "").strip()), s.get("c_must") or [], s.get("c_ban") or [])
        if games and not games.files:
            raise renderer.RenderError("The 'clip + gameplay' layout needs at least one gameplay video - add one under Layout.")
        # in the gameplay layout the logo stays on the clip (top half), never on the gameplay
        wm_y = ({"upper": 0.2, "middle": 0.3, "lower": 0.4} if s["layout"] == "gameplay" else
                {"upper": 0.12, "middle": 0.19, "lower": 0.26} if s["layout"] == "post" else campaign.WM_POSITIONS)[s["wm_pos"]]

        # upload text (description + tags) for every clip: the built-in writer is instant; when an AI is
        # available it writes better ones alongside the rendering, and they replace the built-in ones
        src = upload_text.source_for(source)
        texts: dict[int, dict] = {}
        texts_lock = threading.Lock()
        items = [{"n": n, "title": c["title"], "text": c["text"]} for n, c in enumerate(picks, start=base + 1)]

        def write_texts():
            for k in range(0, len(items), 10):
                if cancelled():
                    return
                got = upload_text.ai_batch(brain, items[k:k + 10], src, s["kind"], s["channel_name"], s.get("lang", ""))
                got = {n: campaign.fix_upload(u, s.get("c_must") or [], s.get("c_ban") or [], s.get("c_tags")) for n, u in got.items()}
                with texts_lock:
                    texts.update(got)
                    for clip in run["clips"]:
                        if clip["n"] in got:
                            clip["upload"] = got[clip["n"]]
                if got:
                    save_run(run)

        if brain:
            threading.Thread(target=write_texts, daemon=True).start()

        # commentary intro: the AI writes one hook line per clip, the free voice reads it before the clip
        hook_lines: dict[int, str] = {}
        if s.get("voiceover"):
            update(message="Writing the narrator's lines...")
            hook_lines = commentary.write_lines(brain, [{"n": n, "title": c["title"], "text": c["text"]}
                                                        for n, c in enumerate(picks, start=base + 1)], s["kind"],
                                                translate.LANGS.get(s.get("lang", ""), ""))
        voice = commentary.LANG_VOICES.get(s.get("lang", ""), s.get("voice", commentary.DEFAULT_VOICE))

        # 3. render, best first (50-100%) - each clip is downloadable as soon as it's finished
        duration = info["duration"] or (words[-1]["end"] + 1)
        failures_in_a_row = 0
        for n, c in enumerate(picks, start=base + 1):
            if cancelled():
                raise transcriber.Cancelled()
            update(message=f"Cutting clip {n - base} of {len(picks)}...", percent=50 + 50 * (n - base - 1) / len(picks))
            start = max(0.0, c["start"] - 0.15)
            end = min(duration, c["end"] + 0.4)
            if end - start < 2:  # a moment past the end of the video (can't be cut) - skip it
                run["failed"].append({"n": n, "error": "This moment is past the end of the video."})
                continue
            name = f"clip_{n:03d}"
            began = time.time()
            intro, said = None, None
            if s.get("voiceover"):
                said = hook_lines.get(n) or commentary.fallback_line(c["title"])
                try:
                    intro = commentary.speak(said, run_dir / f"{name}_voice.mp3", voice)
                except commentary.VoiceError as exc:
                    said = None
                    if "voice" not in (run["warning"] or ""):
                        run["warning"] = " ".join(filter(None, [run["warning"], f"No narrator voice: {exc}"]))
            story = None
            if s["layout"] == "post":  # the story text under the video
                update(message=f"Writing the text for clip {n - base} of {len(picks)}...")
                paras = post.write(brain, c["text"], c["title"], s["kind"], s.get("lang", ""),
                                   campaign.ai_hint((s.get("c_focus") or []) + (s.get("focus") or []), s.get("c_ban") or []))
                story = {"paragraphs": paras or post.fallback("" if s.get("lang") else c["text"], c["title"]),
                         "ending": post.cta(s.get("post_cta", ""), s["channel_name"])}
                if s["bleep"]:  # no swear words in the text either
                    story["paragraphs"] = [" ".join(policy.censor(w) if policy.swear_strength(w) else w for w in p.split())
                                           for p in story["paragraphs"]]
            try:
                bleeped = renderer.render_clip(
                    source, start, end, words, c["title"] if s["show_title"] else "",
                    s["layout"], s["captions"], run_dir / f"{name}.mp4", run_dir / f"{name}.jpg",
                    has_audio=info["has_audio"], cancelled=cancelled, bleep=s["bleep"],
                    watermark={"path": campaign.watermark_path(s["wm"]), "size": s["wm_size"] / 100,
                               "opacity": s["wm_opacity"] / 100, "y": wm_y} if s.get("wm") else None,
                    gameplay=games.next(end - start) if games else None,
                    caption_pos=s.get("caption_pos", "middle"), emojis=s.get("emojis", False),
                    music=tunes.next(end - start, MUSIC_VOLUMES[s.get("music_vol", "low")]) if tunes else None,
                    caption_words=caption_sets.get(n), size=s.get("out_size", "1080"), post=story, cap_size=s.get("cap_size", "m"), zooms=s.get("zooms", False), intro=intro,
                )
            except renderer.Cancelled:
                raise transcriber.Cancelled()
            except renderer.RenderError as exc:
                (run_dir / f"{name}_voice.mp3").unlink(missing_ok=True)
                failures_in_a_row += 1
                run["failed"].append({"n": n, "error": str(exc)[:500]})
                if failures_in_a_row >= 3:
                    raise
                continue
            failures_in_a_row = 0
            (run_dir / f"{name}_voice.mp3").unlink(missing_ok=True)
            thumbs = _make_thumbs(source, start, end, c["title"], run_dir, name)
            run["clips"].append({
                "n": n, "file": f"{name}.mp4",
                "poster": f"{name}.jpg" if (run_dir / f"{name}.jpg").exists() else None,
                "title": c["title"], "score": round(c["score"], 1), "rated_by": c["source"],
                "start": round(start, 2), "end": round(end, 2), "length": round(end - start, 1),
                "at": f"{fmt_time(start)} - {fmt_time(end)}", "text": c["text"],
                "download_name": f"{n:03d} - {safe_filename(c['title'])}.mp4",
                "render_seconds": round(time.time() - began, 1), "narration": said,
                "policy": _clip_policy(c["policy"], bleeped),
                "upload": None, **thumbs,
            })
            with texts_lock:
                fb = upload_text.fallback({"title": c["title"], "text": c["text"]}, src, s["kind"], s["channel_name"])
                fb["description"] = translate.localize_description(fb["description"], s.get("lang", ""), s["channel_name"])
                if s.get("lang"):  # the built-in hook line is the spoken words - use the (translated) title instead
                    fb["description"] = "\n".join([c["title"]] + fb["description"].splitlines()[1:])
                run["clips"][-1]["upload"] = texts.get(n) or campaign.fix_upload(fb, s.get("c_must") or [], s.get("c_ban") or [], s.get("c_tags"))
            save_run(run)

        made = len(run["clips"]) - run.get("earlier", 0)
        run["status"] = "done"
        try:
            alerts.clips_done(run)
        except Exception:
            pass
        update("done", f"Done - {made} clip{'s' if made != 1 else ''} ready.", 100)
    except transcriber.Cancelled:
        run["status"] = "cancelled"
        update("done", f"Stopped - {len(run['clips']) - run.get('earlier', 0)} clip(s) were finished before that.")
    except (renderer.RenderError, transcriber.TranscriptionError) as exc:
        run["status"] = "error"
        run["error"] = str(exc)
        update(message="Something went wrong.")
    except Exception as exc:  # never leave a run stuck on "running"
        run["status"] = "error"
        run["error"] = f"Unexpected problem: {exc}"
        update(message="Something went wrong.")
    finally:
        run["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_run(run)
        with state_lock:
            if active_run["id"] == run["id"]:
                active_run["id"] = None


# ---------- routes ----------

@app.route("/")
def index():
    try:  # written by the updater: "abc1234 2026-10-03 12:00"
        ver = (APP_DIR / ".version").read_text(encoding="utf-8").strip()
    except OSError:
        ver = ""
    label = f"Version {ver.split()[0]} &middot; updated {' '.join(ver.split()[1:])}" if ver else ""
    resp = app.make_response(PAGE.replace("<!--VERSION-->", label))
    resp.headers["Cache-Control"] = "no-store"  # always the newest page after an update
    return resp


@app.route("/api/status")
def status():
    try:
        renderer.require_ffmpeg()
        ffmpeg_error = None
    except renderer.RenderError as exc:
        ffmpeg_error = str(exc)
    return jsonify({"ffmpeg_error": ffmpeg_error, "active": active_run["id"], "default_host": DEFAULT_HOST,
                    "input_folder": str(INPUT_DIR), "js_runtime": bool(downloader.js_runtimes())})


@app.route("/api/inputs")
def inputs():
    files = sorted(
        (p for p in INPUT_DIR.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS),
        key=lambda p: p.stat().st_mtime, reverse=True,
    ) if INPUT_DIR.exists() else []
    return jsonify({"files": [{"name": p.name, "size_mb": round(p.stat().st_size / 1e6)} for p in files]})


# ---------- saved page settings (in prefs.json, so they stay even if the browser forgets) ----------

PREFS_FILE = APP_DIR / "prefs.json"
PREF_KEY_RE = re.compile(r"^cf_[A-Za-z_]{1,40}$")
_prefs_lock = threading.Lock()


def _load_prefs() -> dict:
    try:
        data = json.loads(PREFS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


@app.route("/api/prefs", methods=["GET", "POST"])
def prefs():
    if request.method == "GET":
        return jsonify(_load_prefs())
    data = request.get_json(silent=True) or {}
    with _prefs_lock:
        cur = _load_prefs()
        for k, v in data.items():
            if PREF_KEY_RE.match(str(k)) and len(cur) < 200:
                cur[k] = str(v)[:500]
        tmp = PREFS_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cur, indent=1), encoding="utf-8")
        tmp.replace(PREFS_FILE)
    return jsonify({"ok": True})


# ---------- Phone alerts ----------

def _alerts_public() -> dict:
    cfg = alerts.load()
    return {"enabled": cfg["enabled"], "topic": cfg["topic"], "server": cfg["server"], "on": cfg["on"], "kinds": alerts.KINDS,
            "viral_gain": cfg["viral_gain"], "streamer_vph": cfg["streamer_vph"], "last_error": alerts.state["last_error"],
            "last_sent": alerts.state["last_sent"], "scanning": alerts.state["scanning"],
            "link": f"{cfg['server'].rstrip('/')}/{cfg['topic']}"}


@app.route("/api/alerts", methods=["GET", "POST"])
def alerts_settings():
    if request.method == "POST":
        alerts.update(request.get_json(silent=True) or {})
    return jsonify(_alerts_public())


@app.route("/api/alerts/test", methods=["POST"])
def alerts_test():
    try:
        alerts.send("Clip Factory is connected", "Your phone alerts work. You'll get a message like this when something happens.",
                    ["tada"], force=True)
    except Exception as exc:
        return jsonify({"error": f"Couldn't send it: {exc}"}), 502
    return jsonify({"ok": True})


@app.route("/api/alerts/scan", methods=["POST"])
def alerts_scan():
    threading.Thread(target=lambda: alerts.scan_streamers(force=True), daemon=True).start()
    return jsonify({"ok": True}), 202


# ---------- My videos (everything in one list) ----------

def _lib_roots() -> list[Path]:
    return [INPUT_DIR, OUTPUT_DIR] + list(publisher.CONTENT_DIRS)


def _lib_file(raw: str) -> Path | None:
    """Only files inside the app's video folders can be played or shown."""
    try:
        path = Path(raw).resolve()
    except (OSError, ValueError):
        return None
    if not path.is_file():
        return None
    for root in _lib_roots():
        try:
            path.relative_to(root.resolve())
            return path
        except ValueError:
            continue
    return None


@app.route("/api/library")
def library():
    queued = {i["file"] for i in publisher.load_queue()}
    downloaded = []
    if INPUT_DIR.exists():
        for f in sorted((x for x in INPUT_DIR.iterdir() if x.is_file() and x.suffix.lower() in VIDEO_EXTS),
                        key=lambda x: x.stat().st_mtime, reverse=True):
            src = upload_text.source_for(f)
            st = f.stat()
            downloaded.append({"name": f.name, "path": str(f), "size_mb": round(st.st_size / 1e6),
                               "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
                               "title": src.get("title") or f.stem, "channel": src.get("channel") or "",
                               "url": src.get("webpage_url") or src.get("url") or ""})
    clip_runs = []
    if OUTPUT_DIR.exists():
        for d in sorted(OUTPUT_DIR.iterdir(), reverse=True):
            run = load_run(d.name) if d.is_dir() else None
            if not run or not run.get("clips"):
                continue
            clips = []
            for c in run["clips"]:
                f = OUTPUT_DIR / run["id"] / c["file"]
                if f.exists():
                    clips.append({"n": c["n"], "title": (c.get("upload") or {}).get("title") or c["title"], "path": str(f),
                                  "poster": f"/files/{run['id']}/{c['poster']}" if c.get("poster") else None,
                                  "url": f"/files/{run['id']}/{c['file']}", "queued": str(f) in queued})
            if clips:
                clip_runs.append({"id": run["id"], "video": run["video"], "created": run.get("created"), "clips": clips})
    return jsonify({"downloaded": downloaded, "runs": clip_runs, "wayne": publisher.wayne_videos(),
                    "folders": {"downloaded": str(INPUT_DIR), "clips": str(OUTPUT_DIR)}})


@app.route("/api/library/file")
def library_file():
    path = _lib_file(request.args.get("p", ""))
    if not path:
        return jsonify({"error": "Not found."}), 404
    return send_file(path, conditional=True, as_attachment=bool(request.args.get("dl")), download_name=path.name)


@app.route("/api/library/reveal", methods=["POST"])
def library_reveal():
    path = _lib_file(str((request.get_json(silent=True) or {}).get("p") or ""))
    if not path:
        return jsonify({"error": "The file isn't there any more."}), 404
    try:
        if os.name == "nt":
            subprocess.Popen(["explorer", "/select,", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path.parent)])
    except Exception as exc:
        return jsonify({"error": str(exc), "path": str(path)}), 500
    return jsonify({"ok": True, "path": str(path)})


@app.route("/api/models")
def models():
    host = request.args.get("host") or DEFAULT_HOST
    names = moments.list_models(host)
    return jsonify({"reachable": bool(names) or _ollama_up(host), "models": names})


def _ollama_up(host: str) -> bool:
    try:
        moments.requests.get(f"{host.rstrip('/')}/api/tags", timeout=3).raise_for_status()
        return True
    except Exception:
        return False


@app.route("/api/campaigns", methods=["GET", "POST"])
def campaigns():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        try:
            c = whop.add(str(data.get("text") or ""), _brain_from(data) if data.get("use_ai", True) else None)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"added": dict(c, text=None), "campaigns": whop.ranked()})
    return jsonify({"campaigns": whop.ranked()})


@app.route("/api/campaigns/<cid>/remove", methods=["POST"])
def campaign_remove(cid):
    whop.remove(cid)
    return jsonify({"campaigns": whop.ranked()})


_style_lock = threading.Lock()


@app.route("/api/style/read", methods=["POST"])
def style_read():
    """Copy a style: the example video (a link, or an uploaded file) -> the settings that make clips like it."""
    with _style_lock:
        try:
            f = request.files.get("file")
            if f and f.filename:
                style_copy.WORK.mkdir(parents=True, exist_ok=True)
                path = style_copy.WORK / ("upload" + (Path(f.filename).suffix.lower() or ".mp4"))
                f.save(path)
            else:
                data = request.get_json(silent=True) or {}
                url = str(data.get("url") or "").strip()
                if not downloader.is_url(url):
                    return jsonify({"error": "Paste the link of the video you want to copy (YouTube, Instagram, TikTok...)."}), 400
                path = style_copy.fetch(url, str(data.get("cookies") or ""))
            return jsonify(style_copy.read(path))
        except style_copy.StyleError as exc:
            return jsonify({"error": str(exc)}), 400


@app.route("/api/style/presets", methods=["GET", "POST"])
def style_presets():
    """GET: your saved styles + the top channels per niche. POST {name, settings, source, summary} saves one,
    POST {delete: name} removes one."""
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        try:
            if data.get("delete"):
                style_copy.delete_preset(str(data["delete"]))
            else:
                style_copy.save_preset(str(data.get("name") or ""), data.get("settings") or {}, str(data.get("source") or ""),
                                       [str(x) for x in data.get("summary") or []])
        except style_copy.StyleError as exc:
            return jsonify({"error": str(exc)}), 400
    return jsonify({"presets": style_copy.load_presets(), "niches": style_library.NICHES, "learning": style_copy.learning})


@app.route("/api/style/learn", methods=["POST"])
def style_learn():
    """Learn the styles of the top channels of a niche (in the background) and save them as presets."""
    data = request.get_json(silent=True) or {}
    niche = str(data.get("niche") or "")
    if niche not in style_library.NICHES:
        return jsonify({"error": "Pick a niche."}), 400
    if style_copy.learning["busy"]:
        return jsonify({"error": "Already learning styles - wait for it to finish."}), 409

    def job():
        with _style_lock:
            style_copy.learn(niche, str(data.get("cookies") or ""))

    style_copy.learning.update(busy=True, niche=niche, done=0, total=len(style_library.NICHES[niche]["channels"]),
                               errors=[], message="Waiting to start...")
    threading.Thread(target=job, daemon=True).start()
    return jsonify({"learning": style_copy.learning}), 202


_preview_lock = threading.Lock()


@app.route("/api/caption-preview", methods=["POST"])
def caption_preview():
    """A picture of how the chosen captions and layout look (on the chosen video when there is one)."""
    data = request.get_json(silent=True) or {}
    style = data.get("captions") if data.get("captions") in renderer.CAPTION_STYLES else "hormozi"
    layout = data.get("layout") if data.get("layout") in renderer.LAYOUTS else "crop"
    pos = data.get("caption_pos") if data.get("caption_pos") in renderer.CAPTION_POSITIONS else "middle"
    name = str(data.get("input") or "")
    source = INPUT_DIR / name if name and "/" not in name and "\\" not in name and (INPUT_DIR / name).is_file() else None
    channel = re.sub(r"[\r\n]+", " ", str(data.get("channel_name") or "")).strip()[:60]
    story = dict(renderer.PREVIEW_POST, ending=post.cta(str(data.get("post_cta") or ""), channel or "your channel"))
    work = APP_DIR / "cache" / "preview"
    out = work / "preview.png"
    with _preview_lock:
        try:
            renderer.preview_image(style, layout, pos, out, work, source, story,
                                   data.get("cap_size") if data.get("cap_size") in ("s", "m", "l", "xl") else "m")
        except renderer.RenderError as exc:
            return jsonify({"error": f"Couldn't make the preview: {exc}"}), 500
        return send_file(out, mimetype="image/png", max_age=0)


@app.route("/api/music", methods=["GET", "POST"])
def music_library():
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            return jsonify({"error": "No file was sent."}), 400
        if Path(f.filename).suffix.lower() not in renderer.MUSIC_EXTS:
            return jsonify({"error": "Use a music file (MP3, M4A, WAV, OGG)."}), 400
        MUSIC_DIR.mkdir(exist_ok=True)
        name = safe_filename(Path(f.filename).stem, 60) + Path(f.filename).suffix.lower()
        f.save(MUSIC_DIR / name)
    return jsonify({"files": [{"name": p.name, "size_mb": round(p.stat().st_size / 1e6, 1)} for p in _music_files()]})


@app.route("/api/music/open-folder", methods=["POST"])
def music_folder():
    MUSIC_DIR.mkdir(exist_ok=True)
    try:
        if os.name == "nt":
            os.startfile(MUSIC_DIR)  # noqa: S606 - opens File Explorer on this PC
        else:
            subprocess.Popen(["xdg-open", str(MUSIC_DIR)])
    except Exception as exc:
        return jsonify({"error": str(exc), "path": str(MUSIC_DIR)}), 500
    return jsonify({"ok": True, "path": str(MUSIC_DIR)})


@app.route("/api/gameplay", methods=["GET", "POST"])
def gameplay_library():
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            return jsonify({"error": "No file was sent."}), 400
        if Path(f.filename).suffix.lower() not in renderer.GAME_EXTS:
            return jsonify({"error": "Use a video file (MP4, MOV, MKV or WEBM)."}), 400
        GAMEPLAY_DIR.mkdir(exist_ok=True)
        name = safe_filename(Path(f.filename).stem, 60) + Path(f.filename).suffix.lower()
        f.save(GAMEPLAY_DIR / name)
    return jsonify({"files": [{"name": p.name, "size_mb": round(p.stat().st_size / 1e6)} for p in _gameplay_files()],
                    "folder": str(GAMEPLAY_DIR)})


@app.route("/api/gameplay/open-folder", methods=["POST"])
def gameplay_folder():
    GAMEPLAY_DIR.mkdir(exist_ok=True)
    try:
        if os.name == "nt":
            os.startfile(GAMEPLAY_DIR)  # noqa: S606 - opens File Explorer on this PC
        else:
            subprocess.Popen(["xdg-open", str(GAMEPLAY_DIR)])
    except Exception as exc:
        return jsonify({"error": str(exc), "path": str(GAMEPLAY_DIR)}), 500
    return jsonify({"ok": True, "path": str(GAMEPLAY_DIR)})


@app.route("/api/watermarks", methods=["GET", "POST"])
def watermarks():
    """The campaign logos you've added (PNG/JPG/WEBP; stored as PNG so see-through parts stay see-through)."""
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            return jsonify({"error": "No file was sent."}), 400
        if Path(f.filename).suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            return jsonify({"error": "Use the logo as a PNG, JPG or WEBP picture."}), 400
        try:
            name = campaign.save_watermark(f.read(), f.filename)
        except Exception:
            return jsonify({"error": "That file isn't a picture Clip Factory can read."}), 400
        return jsonify({"name": name, "names": _wm_names()})
    return jsonify({"names": _wm_names()})


def _wm_names() -> list[str]:
    return sorted(p.name for p in campaign.WM_DIR.glob("*.png")) if campaign.WM_DIR.exists() else []


@app.route("/watermarks/<name>")
def watermark_file(name):
    p = campaign.watermark_path(name)
    if not p:
        return jsonify({"error": "Not found."}), 404
    return send_file(p, max_age=0)


@app.route("/api/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify({"error": "No file was sent."}), 400
    ext = Path(f.filename).suffix.lower()
    if ext not in VIDEO_EXTS:
        return jsonify({"error": f"That doesn't look like a video ({ext or 'no extension'})."}), 400
    INPUT_DIR.mkdir(exist_ok=True)
    name = f"{safe_filename(Path(f.filename).stem, 80)}{ext}"
    target = INPUT_DIR / name
    if target.exists():
        name = f"{Path(name).stem}-{time.strftime('%H%M%S')}{ext}"
        target = INPUT_DIR / name
    f.save(target)
    return jsonify({"name": name})


def _int(data, key, default, lo, hi):
    try:
        return max(lo, min(hi, int(float(data.get(key, default)))))
    except (TypeError, ValueError):
        return default


class StartError(Exception):
    def __init__(self, message: str, code: int = 400):
        super().__init__(message)
        self.code = code


def _gameplay_files() -> list[Path]:
    if not GAMEPLAY_DIR.exists():
        return []
    return sorted(p for p in GAMEPLAY_DIR.iterdir() if p.is_file() and p.suffix.lower() in renderer.GAME_EXTS)


def _gameplay_file(name: str) -> Path | None:
    return next((p for p in _gameplay_files() if p.name == name), None) if name else None


def _music_files() -> list[Path]:
    if not MUSIC_DIR.exists():
        return []
    return sorted(p for p in MUSIC_DIR.iterdir() if p.is_file() and p.suffix.lower() in renderer.MUSIC_EXTS)


class _MusicPicker:
    """A track for each clip (the chosen one, or all of them in a shuffled rotation), from a random point."""
    def __init__(self, chosen: str):
        import random
        self.rnd = random.Random()
        one = next((p for p in _music_files() if p.name == chosen), None)
        self.files = [one] if one else _music_files()
        self.rnd.shuffle(self.files)
        self.lengths: dict[Path, float] = {}
        self.i = 0

    def next(self, clip_len: float, volume: float) -> dict | None:
        if not self.files:
            return None
        f = self.files[self.i % len(self.files)]
        self.i += 1
        if f not in self.lengths:
            self.lengths[f] = renderer.media_duration(f)
        room = max(0.0, self.lengths[f] - clip_len - 2)
        return {"path": f, "offset": self.rnd.uniform(0, room) if room else 0.0, "volume": volume}


class _GameplayPicker:
    """Gives each clip a gameplay video (the chosen one, or the library in a shuffled rotation) and a random start."""
    def __init__(self, chosen: str):
        import random
        self.rnd = random.Random()
        one = _gameplay_file(chosen)
        self.files = [one] if one else _gameplay_files()
        self.rnd.shuffle(self.files)
        self.lengths: dict[Path, float] = {}
        self.i = 0

    def next(self, clip_len: float) -> dict | None:
        if not self.files:
            return None
        f = self.files[self.i % len(self.files)]
        self.i += 1
        if f not in self.lengths:
            try:
                self.lengths[f] = renderer.probe(f)["duration"]
            except renderer.RenderError:
                self.lengths[f] = 0
        room = max(0.0, self.lengths[f] - clip_len - 1)
        return {"path": f, "offset": self.rnd.uniform(0, room) if room else 0.0}


def parse_settings(data: dict) -> dict:
    min_len = _int(data, "min_len", 15, 5, 170)   # viral clips are usually 15-35 s
    max_len = _int(data, "max_len", 35, 10, 180)
    if max_len < min_len + 5:
        raise StartError("The longest clip length must be at least 5 seconds more than the shortest.")
    host = str(data.get("host") or DEFAULT_HOST).strip()
    if not host.startswith("http"):
        host = "http://" + host
    return {
        "count": _int(data, "count", 10, 1, MAX_CLIPS),
        "min_len": min_len, "max_len": max_len,
        "layout": data.get("layout") if data.get("layout") in renderer.LAYOUTS else "crop",
        "captions": {"pop": "hormozi"}.get(data.get("captions"), data.get("captions")) if data.get("captions") in renderer.CAPTION_STYLES else "hormozi",
        "show_title": bool(data.get("show_title", True)),
        "whisper": data.get("whisper") if data.get("whisper") in ("base", "small", "medium") else "base",
        "use_ai": bool(data.get("use_ai", True)),
        "safe_mode": bool(data.get("safe_mode", True)),
        "kind": data.get("kind") if data.get("kind") in ("podcast", "stream") else "",
        "channel_name": re.sub(r"[\r\n]+", " ", str(data.get("channel_name") or "")).strip()[:60],
        "bleep": bool(data.get("bleep", True)),
        # clipping campaign (e.g. Whop): words titles must / mustn't have, who it's about, the campaign's logo
        "c_must": campaign.words(str(data.get("c_must") or "")), "c_ban": campaign.words(str(data.get("c_ban") or "")),
        "c_focus": campaign.words(str(data.get("c_focus") or "")),
        "c_tags": [w.lstrip("#") for w in campaign.words(str(data.get("c_tags") or "").replace(" ", ","))],
        "wm": str(data.get("wm") or "") if campaign.watermark_path(str(data.get("wm") or "")) else "",
        "wm_pos": data.get("wm_pos") if data.get("wm_pos") in campaign.WM_POSITIONS else "lower",
        "wm_size": _int(data, "wm_size", 30, 10, 80), "wm_opacity": _int(data, "wm_opacity", 100, 60, 100),
        "lang": data.get("lang") if data.get("lang") in translate.LANGS else "",
        "caption_pos": data.get("caption_pos") if data.get("caption_pos") in renderer.CAPTION_POSITIONS else "middle",
        "emojis": bool(data.get("emojis", False)),
        "out_size": data.get("out_size") if data.get("out_size") in renderer.OUT_SIZES else "1080",
        "cap_size": data.get("cap_size") if data.get("cap_size") in ("s", "m", "l", "xl") else "m",
        "zooms": bool(data.get("zooms", False)),
        "voiceover": bool(data.get("voiceover", False)),
        "voice": data.get("voice") if data.get("voice") in commentary.VOICES else commentary.DEFAULT_VOICE,
        "focus": campaign.words(str(data.get("focus") or "")),
        "post_cta": re.sub(r"[\r\n]+", " ", str(data.get("post_cta") or "")).strip()[:140],
        "music": str(data.get("music") or "") if (data.get("music") == "mix" or any(p.name == data.get("music") for p in _music_files())) else "",
        "music_vol": data.get("music_vol") if data.get("music_vol") in MUSIC_VOLUMES else "low",
        "gameplay": str(data.get("gameplay") or "") if _gameplay_file(str(data.get("gameplay") or "")) else "",
        "host": host, "model": str(data.get("model") or "llama3").strip() or "llama3",
    }


def start_run(source: Path, settings: dict) -> str:
    if source.suffix.lower() not in VIDEO_EXTS:
        raise StartError(f"That doesn't look like a video file ({source.suffix or 'no extension'}).")
    with state_lock:
        if active_run["id"]:
            raise StartError("Another video is still being cut - wait for it to finish or press Stop.", 409)
        # one folder per video: making clips from the same video again adds them to its folder
        run_id = slugify(source.stem)
        (OUTPUT_DIR / run_id).mkdir(parents=True, exist_ok=True)
        runs.pop(run_id, None)
        earlier = load_run(run_id) or {}
        active_run["id"] = run_id
    old_clips = [c for c in earlier.get("clips") or [] if (OUTPUT_DIR / run_id / c.get("file", "")).exists()]
    run = {
        "id": run_id, "video": source.name, "source": str(source.resolve()), "settings": settings,
        "status": "running", "stage": "start", "message": "Starting...", "percent": 0,
        "clips": old_clips, "earlier": len(old_clips), "planned": None, "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        # every key exists from the start: the page reads this dict while the job thread fills it in
        "cancel": False, "warning": None, "note": None, "error": None, "failed": [], "stats": None,
        "video_duration": None, "finished_at": None, "engines": {}, "policy_note": None,
    }
    runs[run_id] = run
    save_run(run)
    threading.Thread(target=run_pipeline, args=(run,), daemon=True).start()
    return run_id


@app.route("/api/start", methods=["POST"])
def start():
    data = request.get_json(silent=True) or {}
    path_text = str(data.get("path") or "").strip().strip('"').strip("'").strip()
    if path_text:
        source = Path(os.path.expandvars(os.path.expanduser(path_text)))
        if not source.is_file():
            return jsonify({"error": f"Can't find that file: {path_text}"}), 400
    else:
        name = str(data.get("input") or "")
        source = INPUT_DIR / name
        if not name or "/" in name or "\\" in name or not source.is_file():
            return jsonify({"error": "Pick a video first."}), 400
    try:
        run_id = start_run(source, parse_settings(data))
    except StartError as exc:
        return jsonify({"error": str(exc)}), exc.code
    return jsonify({"id": run_id}), 202


# ---------- AI engines (keys) ----------

def _ai_public() -> dict:
    k = ai.load_keys()
    return {"cloud_on": k["cloud_on"], "omni_on": k["omni_on"], "omni_url": k["omni_url"], "omni_model": k["omni_model"],
            "omni_key": ai.key_hint(k.get("omniroute_key", "")), "omni_up": ai.omniroute_up(k["omni_url"]), "providers": [
        {"id": n, "label": ai.CLOUD[n][0], "free": ai.CLOUD[n][3], "set": bool(k[f"{n}_key"]), "hint": ai.key_hint(k[f"{n}_key"])}
        for n in ai.ORDER]}


@app.route("/api/ai", methods=["GET", "POST"])
def ai_settings():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        update = {"cloud_on": bool(data.get("cloud_on"))}
        if "omni_on" in data:
            update["omni_on"] = bool(data.get("omni_on"))
            url = str(data.get("omni_url") or "").strip().rstrip("/")
            if url:
                if not re.fullmatch(r"https?://[\w.\-]+(:\d{1,5})?(/[\w.\-/]*)?", url):
                    return jsonify({"error": "The OmniRoute address should look like http://localhost:20128/v1"}), 400
                update["omni_url"] = url if url.endswith("/v1") else url + "/v1"
            model = str(data.get("omni_model") or "").strip()
            if model:
                if not re.fullmatch(r"[\w.\-/:]{1,120}", model):
                    return jsonify({"error": "That OmniRoute model name doesn't look right."}), 400
                update["omni_model"] = model
            okey = str(data.get("omniroute_key") or "").strip()
            if data.get("clear_omniroute_key"):
                update["omniroute_key"] = ""
            elif okey:
                if not re.fullmatch(r"[A-Za-z0-9_\-.]{6,300}", okey):
                    return jsonify({"error": "That OmniRoute key doesn't look right - copy it again."}), 400
                update["omniroute_key"] = okey
        for name in ai.ORDER:
            field = f"{name}_key"
            value = str(data.get(field) or "").strip()
            if data.get(f"clear_{field}"):
                update[field] = ""
            elif value:
                if not re.fullmatch(r"[A-Za-z0-9_\-.]{10,300}", value):
                    return jsonify({"error": f"That {ai.CLOUD[name][0]} key doesn't look right - copy it again."}), 400
                update[field] = value
        ai.save_keys(update)
    return jsonify(_ai_public())


@app.route("/api/ai/test", methods=["POST"])
def ai_test():
    return jsonify(ai.test_keys(ai.load_keys()))


# ---------- YouTube rules ----------

def _policy_input() -> tuple[dict, str, str, str]:
    data = request.get_json(silent=True) or {}
    return data, str(data.get("title") or "")[:300], str(data.get("description") or "")[:5000], str(data.get("text") or "")[:60000]


def _brain_from(data: dict):
    host = str(data.get("host") or DEFAULT_HOST).strip()
    host = host if host.startswith("http") else "http://" + host
    return ai.build_brain({"use_ai": True, "host": host, "model": str(data.get("model") or "llama3")}, ai.load_keys())


@app.route("/api/rules")
def rules_book():
    return jsonify(policy.load_rules() | {"questions": policy.QUESTIONS})


@app.route("/api/policy/scan", methods=["POST"])
def policy_scan():
    _data, title, description, text = _policy_input()
    return jsonify(policy.scan(title, description, text))


@app.route("/api/policy/review", methods=["POST"])
def policy_review():
    data, title, description, text = _policy_input()
    if not (title or description or text):
        return jsonify({"error": "Paste a title, description or script first."}), 400
    quick = policy.scan(title, description, text)
    review = policy.ai_review(_brain_from(data), title, description, text, str(data.get("kind") or "video"))
    verdict = quick["verdict"]
    if review.get("ok") and policy.LEVELS[review["verdict"]] > policy.LEVELS[verdict]:
        verdict = review["verdict"]
    return jsonify({"verdict": verdict, "scan": quick, "ai": review})


@app.route("/api/policy/fix", methods=["POST"])
def policy_fix():
    data, title, description, text = _policy_input()
    if not (title or description or text):
        return jsonify({"error": "Paste a title, description or script first."}), 400
    issues = data.get("issues") if isinstance(data.get("issues"), list) else []
    issues = issues or policy.scan(title, description, text)["findings"]
    return jsonify(policy.ai_fix(_brain_from(data), title, description, text, issues, str(data.get("kind") or "video")))


@app.route("/api/policy/ypp", methods=["POST"])
def policy_ypp():
    data = request.get_json(silent=True) or {}
    return jsonify(policy.ypp_status(_int(data, "subs", 0, 0, 10**9), _int(data, "hours", 0, 0, 10**9),
                                     _int(data, "shorts", 0, 0, 10**12), _int(data, "uploads", 0, 0, 10**6)))


@app.route("/api/policy/channel", methods=["POST"])
def policy_channel():
    data = request.get_json(silent=True) or {}
    return jsonify({"risks": policy.channel_risks(data.get("answers") or {})})


@app.route("/api/policy/updates", methods=["POST"])
def policy_updates():
    data = request.get_json(silent=True) or {}
    return jsonify(policy.check_updates(_brain_from(data)))


# ---------- Find viral videos ----------

TRENDS_FILE = APP_DIR / "trends_last.json"
trend_state: dict = {"status": "idle", "message": "", "error": None, "result": None, "label": None,
                     "updated": None, "summary": None, "summary_status": "idle"}
trend_lock = threading.Lock()


def _load_last_trends() -> None:
    try:
        saved = json.loads(TRENDS_FILE.read_text(encoding="utf-8"))
        trend_state.update(result=saved.get("result"), label=saved.get("label"), updated=saved.get("updated"),
                           summary=saved.get("summary"), status="done")
    except (OSError, json.JSONDecodeError):
        pass


def _save_trends() -> None:
    data = {k: trend_state[k] for k in ("result", "label", "updated", "summary")}
    TRENDS_FILE.write_text(json.dumps(data), encoding="utf-8")


def _trend_job(label: str, fn) -> tuple[dict, int]:
    with trend_lock:
        if trend_state["status"] == "running" or trend_state["summary_status"] == "running":
            return {"error": "Already looking - give it a moment."}, 409
        trend_state.update(status="running", message="Starting...", error=None)

    def work():
        try:
            result = fn(lambda m: trend_state.update(message=m))
            trend_state.update(status="done", result=result, label=label, summary=None,
                               updated=time.strftime("%Y-%m-%d %H:%M"), message="")
            _save_trends()
        except trends.TrendError as exc:
            trend_state.update(status="error", error=str(exc))
        except Exception as exc:
            trend_state.update(status="error", error=f"Unexpected problem: {trends.clean_error(exc)}")

    threading.Thread(target=work, daemon=True).start()
    return {"ok": True}, 202


def _kind(value) -> str:
    return value if value in trends.LISTS else "streamers"


@app.route("/api/streamers", methods=["GET", "POST"])
def streamers():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        names = data.get("names") if isinstance(data.get("names"), list) else str(data.get("names") or "").splitlines()
        return jsonify({"names": trends.save_streamers([str(n) for n in names], _kind(data.get("kind")))})
    return jsonify({"names": trends.load_streamers(_kind(request.args.get("kind")))})


@app.route("/api/trends")
def trends_state():
    return jsonify(trend_state)


@app.route("/api/trends/scan", methods=["POST"])
def trends_scan():
    data = request.get_json(silent=True) or {}
    days = _int(data, "days", 7, 1, 60)
    include_streams = bool(data.get("include_streams", True))
    kind = _kind(data.get("kind"))
    names = trends.load_streamers(kind)
    if not names:
        return jsonify({"error": "Add at least one streamer first."}), 400
    body, code = _trend_job(
        f"{len(names)} {kind}, last {days} day{'s' if days != 1 else ''}",
        lambda progress: trends.scan_streamers(names, days, include_streams, progress, kind),
    )
    return jsonify(body), code


@app.route("/api/trends/search", methods=["POST"])
def trends_search():
    data = request.get_json(silent=True) or {}
    query = str(data.get("query") or "").strip()[:100]
    period = data.get("period") if data.get("period") in trends.SEARCH_PERIODS else "week"
    if not query:
        return jsonify({"error": "Type what to search for first."}), 400
    label = {"hour": "the last hour", "today": "today", "week": "this week", "month": "this month"}[period]
    episodes = bool(data.get("episodes_only"))
    body, code = _trend_job(f'"{query}", most viewed {label}' + (" (full episodes)" if episodes else ""),
                            lambda progress: trends.search(query, period, episodes))
    return jsonify(body), code


@app.route("/api/trends/summary", methods=["POST"])
def trends_summary():
    data = request.get_json(silent=True) or {}
    result = trend_state.get("result") or {}
    if not result.get("videos"):
        return jsonify({"error": "Scan or search first."}), 400
    with trend_lock:
        if trend_state["summary_status"] == "running" or trend_state["status"] == "running":
            return jsonify({"error": "Already working on it."}), 409
        trend_state["summary_status"] = "running"
    host = str(data.get("host") or DEFAULT_HOST).strip()
    host = host if host.startswith("http") else "http://" + host
    model = str(data.get("model") or "llama3")

    def work():
        try:
            brain = ai.build_brain({"use_ai": True, "host": host, "model": model}, ai.load_keys())
            trend_state["summary"] = trends.summarize(result["videos"], brain)
            _save_trends()
        finally:
            trend_state["summary_status"] = "idle"

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"ok": True}), 202


# ---------- Publish ----------

def _queue_public() -> list[dict]:
    names = {c["id"]: c["name"] for c in channel_stats.load_config()["channels"]}
    out = []
    for it in publisher.load_queue():
        out.append(dict(it, channel=names.get(it["cid"], "(pick a channel)"), file_name=Path(it["file"]).name,
                        missing=not Path(it["file"]).exists()))
    return sorted(out, key=lambda i: (i["when"] or "9999", i["added"]))


@app.route("/api/publish")
def publish_state():
    s = publisher.load_settings()
    secret = publisher.client_secret_path()
    return jsonify({
        "approved": s["approved"], "client_secret": str(secret) if secret else None,
        "channels": [dict({k: c.get(k) for k in ("id", "name", "ref", "connected", "token", "slots")},
                          plan=publisher.short_plan(c["slots"])) for c in publisher.channels()],
        "connecting": publisher.state["connecting"], "connect_error": publisher.state["connect_error"],
        "uploading": publisher.state["uploading"], "queue": _queue_public(), "quota": publisher.quota(),
        "weekdays": publisher.WEEKDAYS, "gap": s["gap"], "per_day": publisher.per_day(),
        "now": time.strftime("%Y-%m-%dT%H:%M:%S"),
    })


@app.route("/api/publish/sources")
def publish_sources():
    runs_out = []
    if OUTPUT_DIR.exists():
        for d in sorted(OUTPUT_DIR.iterdir(), reverse=True)[:30]:
            run = load_run(d.name) if d.is_dir() else None
            if run and run.get("clips"):
                runs_out.append({"id": run["id"], "video": run["video"], "clips": len(run["clips"]), "created": run.get("created")})
    return jsonify({"runs": runs_out, "wayne": publisher.wayne_videos()})


def _publish_body() -> dict:
    return request.get_json(silent=True) or {}


@app.route("/api/publish/connect", methods=["POST"])
def publish_connect():
    try:
        publisher.connect_async(str(_publish_body().get("cid") or ""))
    except publisher.PublishError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"ok": True}), 202


@app.route("/api/publish/disconnect", methods=["POST"])
def publish_disconnect():
    publisher.disconnect(str(_publish_body().get("cid") or ""))
    return publish_state()


@app.route("/api/publish/approved", methods=["POST"])
def publish_approved():
    s = publisher.load_settings()
    s["approved"] = bool(_publish_body().get("approved"))
    publisher.save_settings(s)
    return publish_state()


@app.route("/api/publish/add", methods=["POST"])
def publish_add():
    data = _publish_body()
    items = []
    if data.get("run_id"):
        run = load_run(str(data["run_id"]))
        if not run:
            return jsonify({"error": "That clip run doesn't exist."}), 404
        for c in run.get("clips", []):
            up = c.get("upload") or {}
            items.append({"file": str(OUTPUT_DIR / run["id"] / c["file"]), "kind": "short", "cid": str(data.get("cid") or ""),
                          "cover": str(OUTPUT_DIR / run["id"] / c["cover"]) if c.get("cover") else "",
                          "title": up.get("title") or c["title"], "description": up.get("description") or c["title"],
                          "tags": up.get("tags") or [], "source": f"Clip Factory: {run['video']} #{c['n']}"})
    for w in data.get("wayne") or []:
        if isinstance(w, dict):
            items.append(w)
    added = publisher.add_items(items)
    return jsonify({"added": added})


@app.route("/api/publish/fill", methods=["POST"])
def publish_fill():
    return jsonify({"filled": publisher.fill_schedule(replan=bool(_publish_body().get("replan")))})


@app.route("/api/publish/timing", methods=["POST"])
def publish_timing():
    data = _publish_body()
    try:
        if "gap" in data:
            s = publisher.load_settings()
            s["gap"] = max(0, min(360, int(data["gap"])))
            publisher.save_settings(s)
        if data.get("cid") and data.get("plan"):
            publisher.set_short_plan(str(data["cid"]), str(data["plan"]))
    except (ValueError, publisher.PublishError) as exc:
        return jsonify({"error": str(exc)}), 400
    return publish_state()


@app.route("/api/publish/item/<item_id>", methods=["POST"])
def publish_item(item_id):
    try:
        publisher.update_item(item_id, _publish_body())
    except publisher.PublishError as exc:
        return jsonify({"error": str(exc)}), 404
    return publish_state()


@app.route("/api/publish/item/<item_id>/remove", methods=["POST"])
def publish_remove(item_id):
    publisher.remove_item(item_id)
    return publish_state()


@app.route("/api/publish/item/<item_id>/upload", methods=["POST"])
def publish_upload(item_id):
    test = bool(_publish_body().get("test"))
    item = next((i for i in publisher.load_queue() if i["id"] == item_id), None)
    if not item:
        return jsonify({"error": "That item isn't in the queue any more."}), 404
    if publisher.state["uploading"]:
        return jsonify({"error": "Another upload is running - wait for it to finish."}), 409
    publisher.state["uploading"] = item_id

    def work():
        try:
            publisher._set(item_id, status="uploading", error="")
            res = publisher.upload_item(item, test=test, progress=lambda pct: publisher._set(item_id, progress=pct))
            if test:  # a private test copy - the item stays on the to-do list
                note = ("Test upload done (private) - open the link: if YouTube Studio shows 'Locked as private', Google "
                        "hasn't approved the app yet. Delete the test copy in YouTube Studio afterwards. " + res["note"]).strip()
                publisher._set(item_id, status="waiting", url=res["url"], error=note, progress=0, test=True)
            else:
                publisher._set(item_id, status="uploaded", video_id=res["video_id"], url=res["url"], error=res["note"],
                               progress=100, uploaded_at=time.strftime("%Y-%m-%d %H:%M"), test=False)
        except Exception as exc:
            publisher._set(item_id, status="failed", error=str(exc)[:300])
        finally:
            publisher.state["uploading"] = None

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"ok": True}), 202


@app.route("/api/publish/reveal", methods=["POST"])
def publish_reveal():
    item = next((i for i in publisher.load_queue() if i["id"] == str(_publish_body().get("id"))), None)
    if not item or not Path(item["file"]).exists():
        return jsonify({"error": "The file isn't there any more."}), 404
    try:
        if os.name == "nt":
            subprocess.Popen(["explorer", "/select,", str(Path(item["file"]))])
        else:
            subprocess.Popen(["xdg-open", str(Path(item["file"]).parent)])
    except Exception as exc:
        return jsonify({"error": str(exc), "path": item["file"]}), 500
    return jsonify({"ok": True, "path": item["file"]})


@app.route("/api/publish/week", methods=["POST"])
def publish_week():
    return jsonify({"channels": publisher.prepare_week()})


@app.route("/api/publish/open-folder", methods=["POST"])
def publish_open_folder():
    folder = (publisher.WEEK_DIR / publisher._file_name(str(_publish_body().get("name") or ""))).resolve()
    if publisher.WEEK_DIR.resolve() not in folder.parents or not folder.is_dir():
        return jsonify({"error": "That folder isn't there - click the button again."}), 404
    try:
        publisher.open_folder(folder)
    except Exception as exc:
        return jsonify({"error": str(exc), "path": str(folder)}), 500
    return jsonify({"ok": True, "path": str(folder)})


@app.route("/api/publish/mark", methods=["POST"])
def publish_mark():
    ids = [str(i) for i in _publish_body().get("ids") or []]
    publisher.mark(ids, "scheduled")
    return publish_state()


@app.route("/api/publish/audit")
def publish_audit():
    return jsonify({"text": publisher.audit_text()})


# ---------- My channels (analyzer) ----------

@app.route("/api/stats")
def stats_report():
    return jsonify(channel_stats.analyze() | {"refreshing": channel_stats.refresh_running(),
                                              "last_error": channel_stats._refresh_state["last_error"]})


@app.route("/api/stats/config", methods=["POST"])
def stats_config():
    channel_stats.save_config(request.get_json(silent=True) or {})
    return stats_report()


@app.route("/api/calendar")
def calendar():
    return jsonify(tracker.report())


@app.route("/api/calendar/goal", methods=["POST"])
def calendar_goal():
    tracker.update(request.get_json(silent=True) or {})
    return jsonify(tracker.report())


@app.route("/api/calendar/adjust", methods=["POST"])
def calendar_adjust():
    data = request.get_json(silent=True) or {}
    try:
        tracker.adjust(str(data.get("date") or ""), str(data.get("cid") or ""), int(data.get("delta") or 0))
    except (ValueError, TypeError):
        return jsonify({"error": "Bad date or number."}), 400
    return jsonify(tracker.report())


@app.route("/api/stats/refresh", methods=["POST"])
def stats_refresh():
    if not any(c["ref"] for c in channel_stats.load_config()["channels"]):
        return jsonify({"error": "Add at least one channel's @handle first."}), 400
    channel_stats.refresh_async()
    return jsonify({"ok": True}), 202


@app.route("/api/learn", methods=["POST"])
def learn_report():
    data = request.get_json(silent=True) or {}
    report = learn.analyze(str(data.get("cid") or ""))
    if data.get("ai") and report.get("enough"):
        report["ai"] = learn.explain(report, _brain_from(data))
    return jsonify(report)


@app.route("/api/stats/coach", methods=["POST"])
def stats_coach():
    data = request.get_json(silent=True) or {}
    return jsonify(channel_stats.coach(channel_stats.analyze(), _brain_from(data) if data.get("use_ai", True) else None))


# ---------- Clipping permission ----------

perm_state: dict = {"status": "idle", "message": "", "error": None}


@app.route("/api/permissions")
def permissions_state():
    return jsonify(dict(perm_state, results=permissions.all_cached()))


@app.route("/api/permissions/check", methods=["POST"])
def permissions_check():
    data = request.get_json(silent=True) or {}
    names = [str(n).strip() for n in (data.get("names") or []) if str(n).strip()][:40]
    if not names:
        return jsonify({"error": "No channels to check."}), 400
    with trend_lock:
        if perm_state["status"] == "running":
            return jsonify({"error": "Already checking - give it a moment."}), 409
        perm_state.update(status="running", message="Starting...", error=None)
    brain = _brain_from(data)
    force = bool(data.get("force"))

    def work():
        try:
            permissions.check_many(names, brain, force, progress=lambda m: perm_state.update(message=m))
            perm_state.update(status="done", message="")
        except Exception as exc:
            perm_state.update(status="error", error=f"Unexpected problem: {trends.clean_error(exc)}")

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"ok": True}), 202


# ---------- Downloads ----------

def _public_download(d: dict) -> dict:
    return {k: v for k, v in d.items() if k not in ("then_clip", "cancel")} | {"auto_clip": bool(d.get("then_clip"))}


@app.route("/api/downloads", methods=["GET", "POST"])
def downloads_route():
    if request.method == "GET":
        items = sorted(downloader.downloads.values(), key=lambda d: d["created"], reverse=True)[:30]
        return jsonify({"downloads": [_public_download(d) for d in items]})
    data = request.get_json(silent=True) or {}
    url = str(data.get("url") or "").strip()
    if not downloader.is_url(url):
        return jsonify({"error": "Paste a full link (starting with https://)."}), 400
    then_clip = None
    if data.get("then_clip"):
        try:
            then_clip = parse_settings(data.get("settings") or {})
        except StartError as exc:
            return jsonify({"error": str(exc)}), 400
    d = downloader.add(url, str(data.get("quality") or "1080"), str(data.get("title") or ""), then_clip,
                       cookies=str(data.get("cookies") or ""))
    return jsonify(_public_download(d)), 202


@app.route("/api/downloads/<did>/cancel", methods=["POST"])
def cancel_download(did):
    return jsonify({"ok": downloader.cancel(did)})


def _auto_clip(d: dict) -> None:
    """After a "Download + make clips": start cutting as soon as no other video is being cut."""
    if d["status"] != "done" or not d.get("then_clip") or not d.get("file"):
        return

    def wait_and_start():
        d["message"] = "Downloaded - waiting for the current clips to finish, then this one starts."
        while True:
            try:
                d["clip_run"] = start_run(INPUT_DIR / d["file"], d["then_clip"])
                d["message"] = "Downloaded - clips are being made now."
                return
            except StartError as exc:
                if exc.code != 409:
                    d.update(message=f"Downloaded, but the clips couldn't start: {exc}")
                    return
            time.sleep(5)

    threading.Thread(target=wait_and_start, daemon=True).start()


downloader.on_finished.append(_auto_clip)


@app.route("/api/runs")
def list_runs():
    items = []
    if OUTPUT_DIR.exists():
        for d in sorted(OUTPUT_DIR.iterdir(), reverse=True):
            run = load_run(d.name) if d.is_dir() else None
            if run:
                items.append({k: run.get(k) for k in ("id", "video", "status", "created", "planned")}
                             | {"made": len(run.get("clips", []))})
    return jsonify({"runs": items[:50]})


@app.route("/api/runs/<run_id>")
def get_run(run_id):
    run = load_run(run_id)
    if not run:
        return jsonify({"error": "Not found."}), 404
    return jsonify(public(run))


@app.route("/api/runs/<run_id>/cancel", methods=["POST"])
def cancel(run_id):
    run = runs.get(run_id)
    if not run or run.get("status") != "running":
        return jsonify({"error": "That isn't running."}), 400
    run["cancel"] = True
    run["message"] = "Stopping..."
    return jsonify({"ok": True})


@app.route("/api/runs/<run_id>/zip")
def zip_run(run_id):
    run = load_run(run_id)
    if not run or not run.get("clips"):
        return jsonify({"error": "No finished clips yet."}), 404
    run_dir = OUTPUT_DIR / run_id
    zip_path = run_dir / "all_clips.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as zf:  # mp4 is already compressed
        for c in run["clips"]:
            if (run_dir / c["file"]).exists():
                zf.write(run_dir / c["file"], c.get("download_name") or c["file"])
        for c in run["clips"]:
            base = Path(c.get("download_name") or c["file"]).stem
            for key, label in (("cover", "cover 9x16"), ("thumb", "thumbnail 16x9")):
                if c.get(key) and (run_dir / c[key]).exists():
                    zf.write(run_dir / c[key], f"{base} - {label}.jpg")
        zf.writestr("titles.txt", "\n".join(f"{c['n']:03d}  {c['title']}" for c in run["clips"]))
        for c in run["clips"]:  # title + description + tags for each clip, ready to paste
            if c.get("upload"):
                zf.writestr(f"{c['n']:03d} - upload text.txt", upload_text.as_text(c["upload"]))
    return send_file(zip_path, as_attachment=True, download_name=f"{safe_filename(Path(run['video']).stem)} - clips.zip")


@app.route("/api/runs/<run_id>/thumbs", methods=["POST"])
def run_thumbs(run_id):
    """Makes the cover + thumbnail for clips made before thumbnails existed (or redoes them all with ?all=1)."""
    run = load_run(run_id)
    if not run or not run.get("clips"):
        return jsonify({"error": "No finished clips yet."}), 404
    if run.get("status") == "running":
        return jsonify({"error": "Wait until the clips are finished."}), 409
    run_dir = OUTPUT_DIR / run_id
    redo = bool((request.get_json(silent=True) or {}).get("all"))
    made = 0
    for c in run["clips"]:
        if c.get("cover") and not redo and (run_dir / c["cover"]).exists():
            continue
        name = Path(c["file"]).stem
        clip_file = run_dir / c["file"]
        if not clip_file.exists():
            continue
        # from the finished clip itself, so it works even if the original video was moved
        dur = c.get("length") or (c.get("end", 0) - c.get("start", 0)) or 30
        title = (c.get("upload") or {}).get("title") or c["title"]
        got = _make_thumbs(clip_file, 0, float(dur), title, run_dir, name)
        if got:
            c.update(got)
            made += 1
    save_run(run)
    return jsonify({"made": made, "run": public(run)})


@app.route("/api/runs/<run_id>/open-folder", methods=["POST"])
def open_folder(run_id):
    run_dir = OUTPUT_DIR / run_id
    if not RUN_ID_RE.match(run_id) or not run_dir.is_dir():
        return jsonify({"error": "Not found."}), 404
    try:
        if os.name == "nt":
            os.startfile(run_dir)  # noqa: S606 - opens File Explorer on this PC
        else:
            subprocess.Popen(["xdg-open", str(run_dir)])
    except Exception as exc:
        return jsonify({"error": str(exc), "path": str(run_dir)}), 500
    return jsonify({"ok": True, "path": str(run_dir)})


@app.route("/files/<run_id>/<name>")
def run_file(run_id, name):
    if not RUN_ID_RE.match(run_id) or not CLIP_FILE_RE.match(name):
        return jsonify({"error": "Not found."}), 404
    run_dir = OUTPUT_DIR / run_id
    if not (run_dir / name).exists():
        return jsonify({"error": "Not found."}), 404
    if request.args.get("dl"):
        run = load_run(run_id) or {}
        clip = next((c for c in run.get("clips", []) if c["file"] == name), {})
        return send_from_directory(run_dir, name, as_attachment=True, download_name=clip.get("download_name") or name)
    return send_from_directory(run_dir, name, max_age=0 if name.endswith(".jpg") else None)


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Clip Factory</title>
<style>
  :root { --bg:#111318; --panel:#1b1e26; --line:#2c303b; --text:#ececf1; --dim:#9a9fad; --accent:#ffd400; --ok:#5fd38d; --err:#ff7a6b; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font-family: system-ui, "Segoe UI", sans-serif; }
  .wrap { max-width: 1100px; margin: 0 auto; padding: 26px 16px 70px; }
  h1 { margin: 0 0 4px; font-size: 30px; }
  h1 span { color: var(--accent); }
  h2 { font-size: 17px; margin: 0 0 12px; }
  .sub { color: var(--dim); margin: 0 0 22px; }
  .panel { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 18px; margin-bottom: 18px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; }
  label { display: block; font-size: 13px; color: var(--dim); margin-bottom: 5px; }
  input[type=text], input[type=number], input[type=search], select { width: 100%; background:#0d0f13; color: var(--text); border:1px solid var(--line); border-radius: 8px; padding: 10px; font-size: 14px; }
  .check { display: flex; align-items: center; gap: 8px; color: var(--text); font-size: 14px; margin-top: 8px; }
  .row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  .or { color: var(--dim); font-size: 13px; margin: 12px 0 8px; }
  button, .btn { background: var(--accent); color: #111; border: 0; border-radius: 8px; padding: 10px 18px; font-weight: 700; font-size: 14px; cursor: pointer; text-decoration: none; display: inline-block; }
  button.big { font-size: 17px; padding: 13px 30px; }
  button.ghost, .btn.ghost { background: transparent; color: var(--text); border: 1px solid var(--line); font-weight: 600; }
  button:disabled { opacity: .45; cursor: not-allowed; }
  .bar { height: 10px; background: #0d0f13; border-radius: 6px; overflow: hidden; margin: 12px 0 8px; }
  .bar div { height: 100%; width: 0; background: var(--accent); transition: width .4s; }
  .msg { color: var(--dim); min-height: 20px; }
  .error { color: var(--err); white-space: pre-wrap; }
  .warn { color: #ffb84d; margin-top: 8px; }
  .note { color: var(--dim); margin-top: 8px; }
  .clips { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 14px; }
  .card { background: #14161c; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }
  .card .media { position: relative; aspect-ratio: 9/16; background: #000; cursor: pointer; }
  .card .media img, .card .media video { width: 100%; height: 100%; object-fit: cover; display: block; }
  .card .num { position: absolute; top: 8px; left: 8px; background: var(--accent); color: #111; font-weight: 800; border-radius: 6px; padding: 2px 8px; }
  .card .play { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 44px; color: #fff; text-shadow: 0 2px 10px #000; }
  .card .body { padding: 10px; display: flex; flex-direction: column; gap: 6px; flex: 1; }
  .card .t { font-weight: 700; font-size: 14px; line-height: 1.3; }
  .card .meta { color: var(--dim); font-size: 12px; }
  .card .actions { display: flex; gap: 6px; margin-top: auto; }
  .card .actions .btn, .card .actions button { flex: 1; text-align: center; padding: 8px; font-size: 13px; }
  .verdict { border-radius: 8px; padding: 6px 9px; font-size: 12px; line-height: 1.4; }
  .verdict.green { background: #12301f; color: var(--ok); }
  .verdict.yellow { background: #3a2f0a; color: #ffcf4d; }
  .verdict.red { background: #3a1512; color: var(--err); }
  .verdict b { display: block; font-size: 13px; }
  .issue { border-left: 3px solid var(--line); padding: 6px 10px; margin: 8px 0; background: #14161c; border-radius: 0 8px 8px 0; }
  .issue.yellow { border-color: #ffcf4d; } .issue.red { border-color: var(--err); } .issue.info { border-color: var(--line); }
  .rule { border-top: 1px solid var(--line); padding: 12px 0; }
  .rule:first-child { border-top: 0; }
  .rule h3 { margin: 0 0 4px; font-size: 15px; }
  .rule .area { color: var(--dim); font-size: 12px; }
  .rule ul { margin: 6px 0; padding-left: 20px; }
  .pending { border-style: dashed; align-items: center; justify-content: center; color: var(--dim); aspect-ratio: 9/16; font-size: 14px; text-align: center; padding: 10px; }
  .runs { list-style: none; padding: 0; margin: 0; }
  .runs li { display: flex; gap: 10px; align-items: center; padding: 9px 0; border-top: 1px solid var(--line); flex-wrap: wrap; cursor: pointer; }
  .runs li:first-child { border-top: 0; }
  .runs li:hover .v { color: var(--accent); }
  .runs .v { flex: 1 1 260px; font-weight: 600; word-break: break-all; }
  .runs .d { color: var(--dim); font-size: 13px; }
  .pill { font-size: 12px; border-radius: 99px; padding: 2px 9px; border: 1px solid var(--line); }
  .pill.done { color: var(--ok); } .pill.error { color: var(--err); } .pill.running { color: var(--accent); }
  details summary { cursor: pointer; color: var(--dim); font-size: 13px; margin-top: 14px; }
  code { background:#0d0f13; padding: 1px 5px; border-radius: 4px; }
  .hide { display: none !important; }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; }
  .kpi { background: #14161c; border: 1px solid var(--line); border-radius: 10px; padding: 14px; display: grid; gap: 4px; align-content: start; }
  .kpi .lbl { font-size: 12px; color: var(--dim); text-transform: uppercase; letter-spacing: .06em; }
  .kpi .big { font-size: 28px; font-weight: 800; font-variant-numeric: tabular-nums; }
  .kpi .sub { font-size: 13px; color: var(--dim); }
  .up { color: var(--ok); } .down { color: var(--err); }
  .goalbar { height: 10px; background: #0d0f13; border-radius: 4px; overflow: hidden; margin-top: 6px; }
  .goalbar div { height: 100%; background: var(--accent); border-radius: 4px; }
  .legend { display: flex; gap: 14px; flex-wrap: wrap; font-size: 13px; color: var(--dim); margin-bottom: 6px; }
  .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }
  .chartwrap { position: relative; }
  .chartwrap svg { width: 100%; height: auto; display: block; }
  .tip { position: absolute; pointer-events: none; background: #0d0f13; border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; font-size: 12px; line-height: 1.5; min-width: 150px; }
  .tbl { width: 100%; border-collapse: collapse; font-size: 14px; font-variant-numeric: tabular-nums; }
  .tbl th, .tbl td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
  .tbl th { font-size: 12px; color: var(--dim); text-transform: uppercase; letter-spacing: .06em; font-weight: 600; }
  .tbl td.r, .tbl th.r { text-align: right; }
  .tblwrap { overflow-x: auto; }
  .step { display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: 12px; padding: 14px 0; border-top: 1px solid var(--line); }
  .step:first-of-type { border-top: 0; }
  .step .n { width: 30px; height: 30px; border-radius: 50%; background: #23262f; display: flex; align-items: center; justify-content: center; font-weight: 800; }
  .step .n.ok { background: var(--ok); color: #111; }
  .conn { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; padding: 6px 0; }
  .conn b { min-width: 140px; }
  .qday { margin-top: 14px; font-weight: 700; color: var(--dim); text-transform: uppercase; font-size: 12px; letter-spacing: .06em; }
  .qitem { display: grid; grid-template-columns: 70px minmax(0, 1fr); gap: 12px; padding: 10px; border: 1px solid var(--line); border-radius: 10px; margin-top: 8px; background: #14161c; }
  .qitem .time { font-weight: 800; font-variant-numeric: tabular-nums; }
  .qitem .acts { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }
  .qitem .acts button, .qitem .acts a { padding: 5px 10px; font-size: 12px; }
  .tracker { display: grid; gap: 10px; margin-top: 10px; }
  .tracker .next { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; padding: 12px 14px; border-radius: 10px; background: #14161c; border: 1px solid var(--line); }
  .tracker .count { font-size: 28px; font-weight: 800; font-variant-numeric: tabular-nums; color: var(--accent); }
  .tracker .late { padding: 10px 14px; border-radius: 10px; background: #3a1414; color: #ff8a8a; font-size: 14px; }
  .tracker .today { display: flex; gap: 6px; flex-wrap: wrap; }
  .tracker .today span { padding: 4px 8px; border-radius: 6px; font-size: 12px; font-variant-numeric: tabular-nums; background: #1c1f27; border-left: 4px solid #555; }
  .tracker .today span.done { opacity: .55; text-decoration: line-through; }
  .libgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 10px; margin-top: 10px; }
  .libcard { border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: #14161c; display: flex; flex-direction: column; }
  .libcard .thumb { aspect-ratio: 9 / 16; background: #000 center / cover no-repeat; cursor: pointer; max-height: 240px; }
  .libcard .body { padding: 8px; display: flex; flex-direction: column; gap: 6px; flex: 1; }
  .libcard .t { font-size: 13px; font-weight: 700; line-height: 1.3; overflow-wrap: anywhere; }
  .libcard .acts { display: flex; gap: 4px; flex-wrap: wrap; margin-top: auto; }
  .libcard .acts button, .libcard .acts a { padding: 4px 8px; font-size: 12px; }
  .librow { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; padding: 10px 0; border-top: 1px solid var(--line); }
  .librow .info { flex: 1 1 260px; min-width: 0; }
  #libPlayer.hide { display: none !important; }
  .card .thumbs { display: grid; grid-template-columns: 9fr 16fr; gap: 6px; align-items: start; }
  .card .thumbs img { width: 100%; display: block; border-radius: 6px; }
  .calrow { display: grid; grid-template-columns: minmax(110px, 160px) minmax(0, 1fr) auto; gap: 10px; align-items: center; padding: 8px 0; border-top: 1px solid var(--line); }
  .calrow.done { opacity: .6; }
  .calbar { height: 14px; border-radius: 7px; background: #23262f; overflow: hidden; }
  .calbar > div { height: 100%; border-radius: 7px; }
  .calgrid { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; }
  .calgrid .h { font-size: 11px; color: var(--dim); text-align: center; padding: 2px 0; }
  .calcell { border: 1px solid var(--line); border-radius: 8px; padding: 4px; min-height: 64px; background: #14161c; cursor: pointer; font-size: 11px; overflow: hidden; }
  .calcell .d { font-weight: 800; font-size: 12px; display: flex; justify-content: space-between; }
  .calcell.today { border-color: var(--accent); }
  .calcell.closed { border-color: var(--ok); background: #102419; }
  .calcell.missed { border-color: #6b2a2a; }
  .calcell.future { opacity: .7; }
  .calcell .c { display: flex; align-items: center; gap: 3px; white-space: nowrap; line-height: 1.5; }
  .calcell .c i { width: 7px; height: 7px; border-radius: 50%; display: inline-block; flex: none; }
  .calcell .c b { font-weight: 700; }
  @media (max-width: 600px) { .calcell { padding: 3px; min-height: 0; } .calcell .ini, .calcell .tg { display: none; } .calgrid { gap: 3px; } }
  .banner { border-radius: 10px; padding: 12px 14px; font-size: 14px; margin-bottom: 10px; }
  .banner.manual { background: #3a2f0a; color: #ffcf4d; }
  .banner.auto { background: #12301f; color: var(--ok); }
  .chrow { display: grid; grid-template-columns: 1.2fr 2fr; gap: 10px; align-items: center; margin-bottom: 8px; }
  .tabs { display: flex; gap: 8px; margin: 0 0 18px; flex-wrap: wrap; }
  .tabs button { background: var(--panel); color: var(--dim); border: 1px solid var(--line); font-size: 15px; padding: 11px 20px; }
  .tabs button.on { background: var(--accent); color: #111; border-color: var(--accent); }
  textarea { width: 100%; min-height: 120px; resize: vertical; background:#0d0f13; color: var(--text); border:1px solid var(--line); border-radius: 8px; padding: 10px; font-size: 14px; line-height: 1.5; }
  .vids { display: flex; flex-direction: column; gap: 10px; }
  .vid { display: flex; gap: 12px; background: #14161c; border: 1px solid var(--line); border-radius: 10px; padding: 10px; align-items: flex-start; }
  .vid img { width: 176px; aspect-ratio: 16/9; object-fit: cover; border-radius: 6px; background: #000; flex: none; }
  .vid .info { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px; }
  .vid .t { font-weight: 700; font-size: 15px; line-height: 1.3; }
  .vid .meta { color: var(--dim); font-size: 13px; }
  .vid .stats { display: flex; gap: 6px; flex-wrap: wrap; }
  .tag { font-size: 12px; border-radius: 6px; padding: 3px 8px; background: #23262f; }
  .tag.hot { background: #3a2a00; color: var(--accent); font-weight: 700; }
  .tag.big { background: #12301f; color: var(--ok); font-weight: 700; }
  .tag.no { background: #3a1512; color: var(--err); font-weight: 700; }
  .tag.maybe { background: #3a2f0a; color: #ffcf4d; }
  .perm { border-top: 1px solid var(--line); padding: 10px 0; }
  .perm:first-child { border-top: 0; }
  .perm q { display: block; color: var(--dim); font-size: 13px; margin: 4px 0 0 10px; }
  .vid .actions { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 4px; }
  .vid .actions .btn, .vid .actions button { padding: 7px 12px; font-size: 13px; }
  .rank { font-size: 20px; font-weight: 800; color: var(--accent); width: 34px; text-align: center; flex: none; padding-top: 4px; }
  .dl { border-top: 1px solid var(--line); padding: 10px 0; }
  .dl:first-child { border-top: 0; }
  .dl .bar { margin: 6px 0; height: 7px; }
  .summary { background: #14161c; border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; margin-bottom: 14px; }
  .summary ul { margin: 6px 0 0; padding-left: 20px; }
  .summary li { margin: 3px 0; }
  @media (max-width: 640px) { .vid { flex-wrap: wrap; } .vid img { width: 100%; } .rank { display: none; } }
</style>
</head>
<body>
<div class="wrap">
  <h1>Clip <span>Factory</span> <small class="msg" style="font-size:12px;font-weight:400"><!--VERSION--></small></h1>
  <p class="sub">Find what's going viral &rarr; download it &rarr; get vertical Shorts with captions. AI picks the best moments; clip 1 is ready to download while the rest are still being made.</p>
  <div id="sysError" class="panel error hide"></div>
  <div class="tabs">
    <button id="tabBtnFind" data-tab="find">Find viral videos</button>
    <button id="tabBtnClips" data-tab="clips">Make clips</button>
    <button id="tabBtnRules" data-tab="rules">YouTube rules</button>
    <button id="tabBtnStats" data-tab="stats">My channels</button>
    <button id="tabBtnPub" data-tab="pub">Publish</button>
    <button id="tabBtnLib" data-tab="lib">My videos</button>
    <button id="tabBtnCamp" data-tab="camp">Campaigns ($)</button>
    <button id="tabBtnCal" data-tab="cal">Calendar</button>
    <button id="aiToggle" class="ghost" style="margin-left:auto">AI engines: ...</button>
  </div>

  <div class="panel hide" id="aiPanel">
    <h2>AI engines</h2>
    <label class="check" style="font-size:15px"><input type="checkbox" id="cloudOn"> <b>Use cloud AI - much faster.</b>&nbsp;Your PC only cuts the clips.</label>
    <div class="msg" style="margin:8px 0 14px">
      Add a key for any AI you want - only those get used. <b>Free</b> ones are always tried first; <b>paid</b> ones only when the free ones are busy or used up.<br>
      Writing down the speech: Groq &rarr; ChatGPT (OpenAI) &rarr; this PC.
      Picking the viral moments: OmniRoute (if on) &rarr; Gemini &rarr; Groq &rarr; OpenRouter &rarr; Claude &rarr; ChatGPT &rarr; Grok &rarr; Ollama on this PC &rarr; built-in scorer.
    </div>
    <div style="margin-bottom:14px;padding:12px;border:1px solid var(--line);border-radius:10px">
      <label class="check" style="margin:0"><input type="checkbox" id="omniOn"> <b>Use OmniRoute when it's running</b> - your own free AI router on this PC, tried first
        (<a href="https://omniroute.online/" target="_blank" rel="noopener" style="color:var(--accent)">what is it?</a>)</label>
      <div class="grid" style="margin-top:8px">
        <div><label for="omniUrl">Address</label><input type="text" id="omniUrl" placeholder="http://localhost:20128/v1"></div>
        <div><label for="omniModel">Model</label><input type="text" id="omniModel" placeholder="auto/best-free"></div>
        <div><label for="omniKey">Key (only if you made one in OmniRoute)</label><input type="text" id="omniKey" autocomplete="off" spellcheck="false" placeholder="optional"><div class="msg" id="omniKeyState"></div></div>
      </div>
      <div class="msg" style="margin-top:6px"><b>start.bat installs and starts OmniRoute by itself</b> (a small "OmniRoute" window - leave it open). Its dashboard, where you can add more free AIs, is <a href="http://localhost:20128" target="_blank" rel="noopener" style="color:var(--accent)">localhost:20128</a>. If it isn't running, Clip Factory simply uses the next AI. <span id="omniState"></span></div>
    </div>
    <div class="grid" id="aiKeys"></div>
    <div class="row" style="margin-top:14px">
      <button id="aiSave">Save</button>
      <button class="ghost" id="aiTest">Test the keys</button>
      <span class="msg" id="aiMsg"></span>
    </div>
    <div class="note">Keys are saved only on this PC (in <code>ai_keys.json</code>). With cloud AI on, the video's audio and text are sent to those companies to be processed.
      A ChatGPT Plus or Claude Pro subscription is not an API key - paid keys are pay-per-use from the links above.</div>
  </div>

  <div id="tabFind">
    <div class="panel">
      <h2>Download a video from a link</h2>
      <div class="row">
        <input type="text" id="linkInput" style="flex:1 1 320px" placeholder="Paste a YouTube, Twitch or Kick link...">
        <select id="quality" style="width:auto"><option value="2160">4K (sharpest crops, big + slow)</option><option value="1440">1440p (sharper crops)</option><option value="1080" selected>1080p</option><option value="720">720p (smaller, faster)</option></select>
        <button id="linkDl" class="ghost">Download</button>
        <button id="linkDlClip">Download + make clips</button>
      </div>
      <div class="row" style="margin-top:8px"><label for="dlCookies" style="margin:0">If a site blocks the download, use my browser login:</label>
        <select id="dlCookies" style="width:auto"><option value="">Off</option><option value="firefox">Firefox (works best)</option><option value="edge">Edge (often can't be read)</option><option value="chrome">Chrome (often can't be read)</option><option value="brave">Brave (often can't be read)</option><option value="opera">Opera (often can't be read)</option></select>
        <span class="msg" style="font-size:12px">Only used when a site refuses. Log in to YouTube/Kick in that browser first. Your login never leaves this PC.</span></div>
      <div class="msg" id="linkMsg"></div>
      <div id="downloads" style="margin-top:8px"></div>
    </div>

    <div class="panel">
      <h2>What's viral right now</h2>
      <div class="grid">
        <div>
          <div class="row" style="margin-bottom:8px">
            <label class="check" style="margin:0"><input type="radio" name="listKind" value="streamers" checked> Streamers</label>
            <label class="check" style="margin:0"><input type="radio" name="listKind" value="podcasts"> Podcasts</label>
          </div>
          <label id="listLabel">Your streamers - one per line (their YouTube @name or channel link)</label>
          <textarea id="streamers" spellcheck="false"></textarea>
          <div class="note hide" id="podcastNote">Only full episodes (20+ minutes) are shown. Big podcasts often claim copyright on clips, but many welcome clippers - click <b>Can I clip them?</b> and the AI reads each show's rules for you.</div>
          <div class="row" style="margin-top:10px">
            <select id="days" style="width:auto">
              <option value="1">Last 24 hours</option><option value="3">Last 3 days</option>
              <option value="7" selected>Last 7 days</option><option value="14">Last 14 days</option><option value="30">Last 30 days</option>
            </select>
            <label class="check" style="margin:0"><input type="checkbox" id="incStreams" checked> Include past live streams</label>
          </div>
          <div class="row" style="margin-top:10px"><button id="scanBtn">Scan my streamers</button>
            <button class="ghost" id="permBtn">Can I clip them?</button></div>
        </div>
        <div>
          <label>Or search all of YouTube</label>
          <input type="text" id="searchInput" placeholder="e.g. kai cenat stream, minecraft, podcast...">
          <div class="row" style="margin-top:10px">
            <select id="period" style="width:auto">
              <option value="today">Most viewed today</option><option value="week" selected>Most viewed this week</option><option value="month">Most viewed this month</option>
            </select>
            <button id="searchBtn">Search</button>
          </div>
          <label class="check"><input type="checkbox" id="episodesOnly"> Full episodes only (20+ min) - best for podcasts</label>
        </div>
      </div>
      <div class="msg" id="trendMsg" style="margin-top:12px"></div>
    </div>

    <div class="panel hide" id="permPanel">
      <div class="row" style="justify-content:space-between">
        <h2 style="margin:0">Clipping permission</h2>
        <span class="msg" id="permMsg"></span>
      </div>
      <div class="msg" style="margin:6px 0 8px">The AI reads each channel's description and its latest video descriptions. Quotes are copied word for word from the channel. <b>Allowed</b> = the show invites clippers. <b>Unclear</b> = it doesn't say - ask the show first. This is a helper, not legal advice.</div>
      <div id="permList"></div>
    </div>

    <div class="panel hide" id="resultsPanel">
      <div class="row" style="justify-content:space-between;margin-bottom:12px">
        <h2 style="margin:0" id="resultsTitle"></h2>
        <div class="row">
          <select id="sortBy" style="width:auto">
            <option value="heat">Hottest right now</option><option value="vs_normal">Biggest jump vs. their normal</option>
            <option value="views">Most views</option><option value="newest">Newest</option>
          </select>
          <button class="ghost" id="askAi">Ask AI what's hot</button>
        </div>
      </div>
      <div id="summary"></div>
      <div class="warn hide" id="failedMsg"></div>
      <div class="vids" id="vids"></div>
    </div>
  </div>

  <div id="tabCal" class="hide">
    <div class="panel">
      <div class="row" style="justify-content:space-between">
        <div class="row"><b>Goal:</b><input type="number" id="calTarget" min="1" max="500" style="width:80px"><span>videos per channel</span>
          <select id="calPeriod" style="width:auto"><option value="day">every day</option><option value="week">every week</option><option value="total">in total (one-time goal)</option></select></div>
        <div class="row"><span class="tag" id="calStreak"></span><button class="ghost" id="calRefresh">Refresh counts</button></div>
      </div>
      <div class="msg" style="margin-top:6px">Counted automatically from YouTube for channels with an @handle in <b>My channels</b> (checked every 3 hours, or click Refresh). Other channels count the posts you mark <b>Done - I scheduled them</b> in Publish. Use +1 / -1 for anything else (e.g. TikTok).</div>
      <div id="calMsg" class="msg"></div>
    </div>
    <div class="panel"><div class="row" style="justify-content:space-between"><h2 style="margin:0" id="calLabel"></h2><span id="calAllDone"></span></div><div id="calNow" style="margin-top:8px"></div></div>
    <div class="panel"><h2>Calendar</h2><div id="calGrid"></div><div id="calDay" style="margin-top:12px"></div></div>
    <div class="panel hide" id="calFinishedBox"><h2>Finished goals</h2><div id="calFinished"></div></div>
  </div>

  <div id="tabCamp" class="hide">
    <div class="panel">
      <h2>Clipping campaigns (Whop)</h2>
      <ol class="msg" style="margin:6px 0 0;padding-left:20px;line-height:1.8">
        <li>On <a href="https://whop.com/discover/" target="_blank" rel="noopener" style="color:var(--accent)">whop.com</a> open <b>Content Rewards</b> and click a campaign.</li>
        <li>Press <b>Ctrl+A</b>, then <b>Ctrl+C</b> (copies the whole page).</li>
        <li>Click in the box below and press <b>Ctrl+V</b>, then <b>Read it</b>.</li>
      </ol>
      <textarea id="campText" placeholder="Paste the whole campaign page here..." style="min-height:120px;margin-top:10px"></textarea>
      <div class="row" style="margin-top:8px"><button id="campRead">Read it</button><label class="check" style="margin:0"><input type="checkbox" id="campAi" checked> Let the AI read the rules too</label><span class="msg" id="campMsg"></span></div>
      <div class="msg" style="margin-top:6px">Clip Factory reads the pay, budget, links and every rule, and tells you if it's worth it. Paste as many campaigns as you like - the best ones go to the top.</div>
    </div>
    <div id="campList"></div>
  </div>

  <div id="tabLib" class="hide">
    <div class="panel">
      <div class="row" style="justify-content:space-between">
        <h2 style="margin:0">My videos</h2>
        <div class="row"><input id="libSearch" type="search" placeholder="Search..." style="width:200px"><button class="ghost" id="libRefresh">Refresh</button></div>
      </div>
      <div class="msg" style="margin-top:6px">Everything is kept on this PC and stays here every time you open Clip Factory. Nothing is deleted unless you delete it yourself.</div>
      <div class="row" style="margin-top:10px" id="libFilter">
        <label class="check" style="margin:0"><input type="radio" name="libKind" value="all" checked> All</label>
        <label class="check" style="margin:0"><input type="radio" name="libKind" value="clips"> Clips I made</label>
        <label class="check" style="margin:0"><input type="radio" name="libKind" value="downloaded"> Downloaded videos</label>
        <label class="check" style="margin:0"><input type="radio" name="libKind" value="wayne"> Wayne Factory videos</label>
      </div>
    </div>
    <div id="libList"></div>
    <div id="libPlayer" class="hide" style="position:fixed;inset:0;background:rgba(0,0,0,.85);z-index:50;display:flex;align-items:center;justify-content:center;padding:16px">
      <div style="max-width:min(92vw,900px);width:100%">
        <div class="row" style="justify-content:space-between;margin-bottom:8px"><b id="libPlayerTitle" style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"></b><button class="ghost" id="libPlayerClose">Close</button></div>
        <video id="libVideo" controls playsinline style="width:100%;max-height:80vh;background:#000;border-radius:10px"></video>
      </div>
    </div>
  </div>

  <div id="tabPub" class="hide">
    <div class="panel">
      <h2>Set up the publisher (once)</h2>
      <div class="step"><div class="n" id="st1n">1</div><div>
        <b>Google project file (client_secret.json)</b>
        <div class="msg" id="st1msg"></div>
        <details style="margin-top:6px"><summary class="msg" style="cursor:pointer">How to get it (10 minutes, free)</summary>
          <ol class="msg" style="margin:8px 0 0;padding-left:20px;line-height:1.7">
            <li>Open <a href="https://console.cloud.google.com/" target="_blank" rel="noopener" style="color:var(--accent)">console.cloud.google.com</a> and create a project (top bar &rarr; New project), or use the one your API key is in.</li>
            <li>APIs &amp; Services &rarr; Library &rarr; search <b>YouTube Data API v3</b> &rarr; Enable. Do the same for <b>YouTube Analytics API</b> (for the Channel Report).</li>
            <li>Open <a href="https://console.cloud.google.com/auth/overview" target="_blank" rel="noopener" style="color:var(--accent)">Google Auth Platform</a> (same project). If you see <b>Get started</b>: app name <b>Clip Factory</b>, your email, Audience <b>External</b>, your email again, tick I agree &rarr; <b>Create</b>.</li>
            <li>Left menu &rarr; <b>Audience</b> &rarr; under Publishing status click <b>Publish app</b> &rarr; Confirm (otherwise logins expire every 7 days).</li>
            <li>Left menu &rarr; <b>Clients</b> &rarr; <b>+ Create client</b> &rarr; Application type <b>Desktop app</b> &rarr; Create &rarr; click the download button.</li>
            <li>When you connect, Google says "Google hasn't verified this app" - that's normal for your own app: click <b>Advanced</b> &rarr; <b>Go to Clip Factory</b> &rarr; Continue.</li>
            <li>Rename the file to <code>client_secret.json</code> and put it in the <code>clip-factory</code> folder. Then reload this page.</li>
          </ol></details>
      </div></div>
      <div class="step"><div class="n" id="st2n">2</div><div>
        <b>Connect each channel</b>
        <div class="msg">Google's login opens in your browser. When it asks which account or channel to use, pick <b>that</b> channel. The channels come from the My channels tab.</div>
        <div id="connList" style="margin-top:6px"></div>
        <div class="error hide" id="connErr"></div>
      </div></div>
      <div class="step"><div class="n" id="st3n">3</div><div>
        <b>Google's approval for automatic uploads</b>
        <div class="msg">Until Google approves your app (free, usually 1-4 weeks), YouTube locks every video it uploads as private. Until then the schedule below is a checklist you post from yourself.</div>
        <div class="row" style="margin-top:8px">
          <button class="ghost" id="auditBtn">Prepare the approval request</button>
          <label class="check" style="margin:0"><input type="checkbox" id="approvedChk"> Google approved my app - upload automatically</label>
        </div>
        <div class="hide" id="auditBox" style="margin-top:10px">
          <div class="msg">Open <a href="https://support.google.com/youtube/contact/yt_api_form" target="_blank" rel="noopener" style="color:var(--accent)">Google's form</a> and copy these answers into it:</div>
          <textarea id="auditText" readonly style="min-height:260px;margin-top:6px;font-size:12px"></textarea>
          <button class="ghost" id="auditCopy" style="margin-top:6px">Copy all</button>
        </div>
      </div></div>
    </div>

    <div class="panel">
      <h2>Add videos to the schedule</h2>
      <div class="grid" style="align-items:end">
        <div><label for="addRun">Clips from Clip Factory</label><select id="addRun"></select></div>
        <div><label for="addRunCh">Post them on</label><select id="addRunCh"></select></div>
        <div><button id="addRunBtn">Add these clips</button></div>
      </div>
      <div style="margin-top:16px"><div class="row" style="justify-content:space-between"><label style="margin:0">Finished videos from Wayne Factory</label><button class="ghost" id="addAllWayne">Add all</button></div>
        <div id="wayneList" class="msg" style="margin-top:6px">Looking for videos...</div></div>
      <div class="msg" id="addMsg" style="margin-top:8px"></div>
    </div>

    <div class="panel">
      <div class="row" style="justify-content:space-between">
        <h2 style="margin:0">Schedule</h2>
        <div class="row"><span class="msg" id="quotaMsg"></span><button id="fillBtn">Fill the schedule</button><button class="ghost" id="weekBtn">Get this week ready for YouTube Studio</button></div>
      </div>
      <div class="tracker" id="tracker"></div>
      <details style="margin:10px 0"><summary class="msg" style="cursor:pointer">Posting times</summary>
        <div style="margin-top:10px">
          <div class="row"><label for="gapSel" style="margin:0">Time between any two posts (all channels)</label>
            <select id="gapSel" style="width:auto"><option value="30">30 minutes</option><option value="60">1 hour</option><option value="120">2 hours</option><option value="180">3 hours</option></select></div>
          <div id="planList" style="margin-top:8px"></div>
          <div class="row" style="margin-top:8px"><button class="ghost" id="replanBtn">Re-plan all to-do posts</button>
            <span class="msg">Gives every post that isn't scheduled yet a new time with these settings.</span></div>
        </div></details>
      <div class="msg" style="margin:6px 0 10px" id="slotsMsg"></div>
      <div id="weekBox" class="hide" style="margin-bottom:12px"></div>
      <div id="modeBanner"></div>
      <div id="queueList"></div>
    </div>
  </div>

  <div id="tabStats" class="hide">
    <div class="panel" id="alertsPanel">
      <div class="row" style="justify-content:space-between">
        <h2 style="margin:0">Phone alerts</h2>
        <label class="check" style="margin:0"><input type="checkbox" id="alOn"> <b>On</b></label>
      </div>
      <div class="msg" style="margin-top:6px">Get a message on your phone when clips are ready, when one of your videos goes viral, or when a streamer is blowing up. Free, no account.</div>
      <ol class="msg" style="margin:10px 0 0;padding-left:20px;line-height:1.8">
        <li>On your phone, install <b>ntfy</b> (<a href="https://play.google.com/store/apps/details?id=io.heckel.ntfy" target="_blank" rel="noopener" style="color:var(--accent)">Android</a> / <a href="https://apps.apple.com/app/ntfy/id1625396347" target="_blank" rel="noopener" style="color:var(--accent)">iPhone</a>).</li>
        <li>Open it, tap <b>+</b>, and type this name exactly: <code id="alTopic" style="font-size:15px;color:var(--text)"></code> <button class="ghost" id="alCopy" style="padding:3px 10px;font-size:12px">Copy</button> Then tap <b>Subscribe</b>.</li>
        <li>Tick <b>On</b> above, then <button class="ghost" id="alTest" style="padding:3px 10px;font-size:12px">Send a test</button> - it should appear on your phone in a few seconds.</li>
      </ol>
      <div class="msg" style="margin-top:4px">Keep the name private: anyone who knows it could read your alerts. <button class="ghost" id="alNew" style="padding:3px 10px;font-size:12px">Make a new name</button></div>
      <div id="alKinds" style="margin-top:10px"></div>
      <div class="grid" style="margin-top:6px">
        <div><label for="alViral">"Going viral" = views gained in ~3 hours</label><input type="number" id="alViral" min="100" step="1000"></div>
        <div><label for="alVph">"Blowing up" = a streamer video's views per hour</label><input type="number" id="alVph" min="100" step="1000"></div>
      </div>
      <div class="row" style="margin-top:8px"><button class="ghost" id="alScan">Check streamers now</button><span class="msg" id="alMsg"></span></div>
    </div>
    <div class="panel">
      <div class="row" style="justify-content:space-between">
        <h2 style="margin:0">All my channels</h2>
        <div class="row">
          <span class="msg" id="statsMsg"></span>
          <button class="ghost" id="statsSetupBtn">Channels &amp; goal</button>
          <button id="statsRefresh">Refresh now</button>
        </div>
      </div>
      <div class="msg" id="statsSource" style="margin-top:6px"></div>
    </div>

    <div class="panel hide" id="statsSetup">
      <h2>Channels &amp; goal</h2>
      <div class="msg" style="margin-bottom:10px">Type each channel's YouTube @handle (or paste its link). Numbers are checked every 3 hours while Clip Factory is open.</div>
      <div id="chanRows"></div>
      <div class="grid" style="margin-top:12px">
        <div><label for="goalViews">Goal: total views across all channels</label><input type="number" id="goalViews" min="1000" step="1000"></div>
        <div><label for="goalStart">Counting from</label><input type="text" id="goalStart" placeholder="2026-10-03"></div>
        <div><label for="goalEnd">Deadline</label><input type="text" id="goalEnd" placeholder="2026-12-01"></div>
        <div><label for="ytKey">YouTube API key (optional - exact numbers)</label><input type="text" id="ytKey" autocomplete="off" spellcheck="false" placeholder="AIza..."><div class="msg" id="ytKeyState"></div></div>
      </div>
      <div class="row" style="margin-top:12px"><button id="statsSave">Save and check now</button><span class="msg" id="statsSaveMsg"></span></div>
    </div>

    <div class="kpis" id="kpis" style="margin-bottom:18px"></div>

    <div class="panel">
      <div class="row" style="justify-content:space-between;margin-bottom:8px">
        <h2 style="margin:0">Views per day</h2>
        <button class="ghost" id="chartAsTable">Show as table</button>
      </div>
      <div class="legend" id="chartLegend"></div>
      <div class="chartwrap" id="chartWrap"><svg id="chart" viewBox="0 0 720 250" role="img" aria-label="Views per day, last 14 days"></svg><div class="tip hide" id="chartTip"></div></div>
      <div class="tblwrap hide" id="chartTable"></div>
    </div>

    <div class="panel">
      <h2>This week, channel by channel</h2>
      <div class="tblwrap"><table class="tbl" id="chanTable"></table></div>
    </div>

    <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr));align-items:start">
      <div class="panel">
        <h2 id="topTitle">Top videos this week</h2>
        <div id="topVids"></div>
      </div>
      <div class="panel">
        <div class="row" style="justify-content:space-between;margin-bottom:8px"><h2 style="margin:0">What to do next week</h2><button class="ghost" id="coachBtn">Ask the AI coach</button></div>
        <div id="coach"></div>
      </div>
    </div>
  </div>

  <div id="tabRules" class="hide">
    <div class="panel">
      <h2>Check a video before you upload</h2>
      <div class="msg" style="margin-bottom:10px">Paste the title, description and script (or spoken words). The instant check runs on this PC; <b>AI review</b> reads it against all of YouTube's rules.</div>
      <label>Title</label><input type="text" id="pTitle" placeholder="Your video title">
      <label style="margin-top:10px">Description</label><textarea id="pDesc" style="min-height:70px" placeholder="Optional"></textarea>
      <label style="margin-top:10px">Script / what's said in the video</label><textarea id="pText" style="min-height:160px" placeholder="Paste the script or transcript"></textarea>
      <div class="row" style="margin-top:12px">
        <button class="ghost" id="pScan">Instant check</button>
        <button id="pReview">AI review</button>
        <button class="ghost" id="pFix">Fix it for me</button>
        <span class="msg" id="pMsg"></span>
      </div>
      <div id="pResult" style="margin-top:12px"></div>
    </div>

    <div class="panel">
      <h2>Can my channel get monetized?</h2>
      <div class="grid">
        <div><label>Subscribers</label><input type="number" id="ySubs" min="0" value="0"></div>
        <div><label>Watch hours (last 12 months)</label><input type="number" id="yHours" min="0" value="0"></div>
        <div><label>Shorts views (last 90 days)</label><input type="number" id="yShorts" min="0" value="0"></div>
        <div><label>Public uploads (last 90 days)</label><input type="number" id="yUploads" min="0" value="0"></div>
      </div>
      <div class="row" style="margin-top:12px"><button id="yCheck">Check</button></div>
      <div id="yResult" style="margin-top:12px"></div>
    </div>

    <div class="panel">
      <h2>Is my channel at risk?</h2>
      <div class="msg" style="margin-bottom:8px">These are the rules that remove whole channels from monetization - tick what's true for you.</div>
      <div id="qList"></div>
      <div class="row" style="margin-top:12px"><button id="qCheck">Check my channel</button></div>
      <div id="qResult" style="margin-top:12px"></div>
    </div>

    <div class="panel">
      <div class="row" style="justify-content:space-between">
        <h2 style="margin:0">YouTube's rules, in plain English</h2>
        <button class="ghost" id="updBtn">Check for rule updates</button>
      </div>
      <div class="msg" id="rulesAsOf" style="margin:6px 0 10px"></div>
      <div id="updResult"></div>
      <div id="rulesList"></div>
    </div>
  </div>

  <div id="tabClips">
  <div class="panel">
    <h2>1. Your video</h2>
    <label>Videos in the <code>input</code> folder</label>
    <div class="row">
      <select id="inputSel" style="flex:1 1 300px"></select>
      <button class="ghost" id="refreshInputs">Refresh</button>
    </div>
    <div class="or">&mdash; or upload one from your PC &mdash;</div>
    <div class="row">
      <input type="file" id="uploadFile" accept="video/*,.mkv,.flv,.ts">
      <span class="msg" id="uploadMsg"></span>
    </div>
    <div class="or">&mdash; or paste where it is on your PC (right-click the file &rarr; Copy as path) &mdash;</div>
    <input type="text" id="pathInput" placeholder='e.g. "C:\Users\you\Videos\podcast.mp4"'>
  </div>

  <div class="panel">
    <h2>2. Settings</h2>
    <div id="styleBox" style="margin:0 0 14px;padding:12px;border:1px solid var(--accent);border-radius:10px">
      <b>&#10024; Make clips like a video you like</b>
      <div class="msg" style="margin:4px 0 8px">Paste the link of an edited clip you like (YouTube Shorts, Instagram Reel, TikTok). The app reads its style - captions, layout, length, zooms - and sets everything below to match. Then pick your video above and click Make clips.</div>
      <div class="row">
        <input id="styleUrl" placeholder="https://www.instagram.com/reel/...  or  https://youtube.com/shorts/..." style="flex:1 1 320px">
        <button id="styleBtn" type="button">Copy this style</button>
      </div>
      <div class="row" style="margin-top:6px">
        <label for="styleFile" style="margin:0">or upload the example video:</label><input type="file" id="styleFile" accept="video/*">
      </div>
      <div class="row" style="margin-top:6px">
        <label for="focusWho" style="margin:0">Who should the clips be about? (optional)</label>
        <input id="focusWho" placeholder="e.g. IShowSpeed" style="flex:0 1 260px">
      </div>
      <div id="styleOut" style="margin-top:8px"></div>
      <div class="row" style="margin-top:10px">
        <label for="presetSel" style="margin:0"><b>My style presets:</b></label>
        <select id="presetSel" style="flex:0 1 340px"><option value="">(none saved yet)</option></select>
        <button class="ghost" id="presetUse" type="button">Use this preset</button>
        <button class="ghost" id="presetDel" type="button" style="padding:4px 10px;font-size:12px">Delete</button>
      </div>
      <details id="learnBox" style="margin-top:10px">
        <summary><b>Learn the styles of the biggest channels</b> (5 per niche, by real YouTube views)</summary>
        <div class="row" style="margin-top:8px">
          <select id="learnNiche" style="flex:0 1 360px"></select>
          <button id="learnBtn" type="button">Learn these 5 styles</button>
        </div>
        <div id="learnList" class="msg" style="margin-top:6px"></div>
        <div id="learnMsg" class="msg" style="margin-top:6px"></div>
      </details>
    </div>
    <div class="row" style="margin-bottom:12px">
      <label style="margin:0">Type of video:</label>
      <select id="kind" style="width:auto">
        <option value="stream">Streamer (Twitch, Kick, YouTube live)</option>
        <option value="podcast">Podcast / interview</option>
        <option value="">Other (gaming, vlog...)</option>
      </select>
      <span class="msg" id="kindNote"></span>
    </div>
    <div class="grid">
      <div><label>How many clips (1-100)</label><input type="number" id="count" min="1" max="100" value="10"></div>
      <div><label>Shortest clip (seconds)</label><input type="number" id="minLen" min="5" max="170" value="15"></div>
      <div><label>Longest clip (seconds)</label><input type="number" id="maxLen" min="10" max="180" value="35"></div>
      <div><label>Layout</label>
        <select id="layout">
          <option value="crop">Fill screen (one person talking)</option>
          <option value="fit">Whole picture + blurred background</option>
          <option value="podcast">Podcast - two people, split screen</option>
          <option value="gameplay">Clip on top + gameplay below (Minecraft, GTA...)</option>
          <option value="post">Text post - video on top, story text below (news look)</option>
        </select></div>
      <div><label>Captions <button class="ghost" id="capPreviewBtn" type="button" style="padding:2px 10px;font-size:12px;margin-left:6px">&#128065; Preview</button></label>
        <select id="captions">
          <option value="hormozi" selected>Hormozi - bold caps, key word yellow (most viral)</option>
          <option value="beast">MrBeast - comic font, huge words that pop</option>
          <option value="highlight">Karaoke - the word being said turns green</option>
          <option value="box">Box - the word being said in a purple box</option>
          <option value="iman">Clean - calm lowercase, words turn bold (Iman Gadzhi)</option>
          <option value="story">Story - huge slanted key words, underlined (podcast)</option>
          <option value="simple">Simple white</option>
          <option value="none">No captions</option>
        </select></div>
      <div><label for="lang">Captions and titles in</label>
        <select id="lang">
          <option value="">The language they speak</option>
          <option value="sq">Albanian (Shqip) - translated</option>
          <option value="es">Spanish - translated</option>
          <option value="pt">Portuguese (Brazil) - translated</option>
          <option value="fr">French - translated</option>
          <option value="de">German - translated</option>
          <option value="it">Italian - translated</option>
          <option value="tr">Turkish - translated</option>
        </select><div class="msg hide" id="langNote" style="font-size:12px;margin-top:4px">Translated by your AI engine (a free Gemini key is best). Without one, a free translator is used (about 10-15 clips a day).</div></div>
      <div><label>Ollama model</label><select id="model"></select></div>
    </div>
    <div class="row" style="margin:6px 0">
      <label for="capPos" style="margin:0">Captions on the screen:</label>
      <select id="capPos" style="width:auto"><option value="middle">In the middle</option><option value="low">Lower third</option></select>
      <label class="check" style="margin:0"><input type="checkbox" id="zooms"> Zoom punch-ins on big moments</label>
      <label for="capSize" style="margin:0">Size:</label>
      <select id="capSize" style="width:auto"><option value="s">Small</option><option value="m" selected>Normal</option><option value="l">Big</option><option value="xl">Huge</option></select>
      <label class="check" style="margin:0"><input type="checkbox" id="emojis" checked> Emoji pops (&#128514; &#128293; &#128176; when those words are said)</label>
    </div>
    <div class="row" style="margin:6px 0">
      <label class="check" style="margin:0"><input type="checkbox" id="voiceover"> &#127897; Narrator intro: a free AI voice says a hook line before the clip ("This man put Jack in his place.")</label>
      <select id="voice" style="width:auto"><option value="en-US-AndrewNeural">Andrew (US, male - calm narrator)</option><option value="en-US-BrianNeural">Brian (US, male - casual)</option><option value="en-US-ChristopherNeural">Christopher (US, male - deep)</option><option value="en-US-AvaNeural">Ava (US, female)</option><option value="en-US-EmmaNeural">Emma (US, female - friendly)</option><option value="en-GB-RyanNeural">Ryan (British, male)</option></select>
    </div>
    <div class="row" style="margin:6px 0">
      <label for="outSize" style="margin:0">Clip quality:</label>
      <select id="outSize" style="width:auto"><option value="2160" selected>4K (2160x3840) - sharpest on YouTube, about 3x slower</option><option value="1440">1440p (1440x2560) - sharper, about 2x slower</option><option value="1080">1080p (1080x1920) - fastest</option></select>
      <span class="msg" style="font-size:12px">Download in 4K too (Find viral videos) for real 4K detail.</span>
    </div>
    <div style="margin:8px 0;padding:12px;border:1px solid var(--line);border-radius:10px">
      <div class="grid" style="align-items:end">
        <div><label for="music">Background music (no copyright)</label><select id="music"><option value="">No music</option><option value="mix">Mix all my tracks</option></select></div>
        <div><label for="musicVol">Music volume</label><select id="musicVol"><option value="low">Low (under the voices)</option><option value="medium">Medium</option><option value="high">High</option></select></div>
        <div><label for="musicFile">Add a track</label><input type="file" id="musicFile" accept=".mp3,.m4a,.wav,.ogg,.aac,.flac"></div>
      </div>
      <div class="msg" id="musicMsg" style="margin-top:6px"></div>
      <div class="msg" style="margin-top:6px">The music gets quieter by itself whenever someone talks. Use only <b>no-copyright music</b>: the safest is
        <a href="https://studio.youtube.com/channel/UC/music" target="_blank" rel="noopener" style="color:var(--accent)">YouTube Studio &rarr; Audio Library</a> (filter "Attribution not required"), or tracks marked free for commercial use. Music from songs on Spotify/TikTok gets your clips claimed. <button class="ghost" id="musicFolder" style="padding:3px 10px;font-size:12px">Open the music folder</button></div>
    </div>
    <div id="capPreview" class="hide" style="margin:8px 0;padding:12px;border:1px solid var(--line);border-radius:10px;text-align:center">
      <div class="msg" id="capPreviewMsg" style="margin-bottom:8px">Making the preview...</div>
      <img id="capPreviewImg" alt="How the captions will look" style="max-width:270px;width:100%;border-radius:8px;display:none">
      <div><button class="ghost" id="capPreviewClose" type="button" style="margin-top:8px;padding:3px 12px;font-size:12px">Close preview</button></div>
    </div>
    <div id="postBox" class="hide" style="margin:8px 0;padding:12px;border:1px solid var(--line);border-radius:10px">
      <label for="postCta">Last line under the text (optional)</label>
      <input id="postCta" maxlength="140" placeholder='e.g. Follow **Paper Trail** for more  (words in **stars** are bold)'>
      <div class="msg" style="margin-top:6px">The video goes on top, and under it a short story about the clip with the key words in <b style="color:#4d9fff">bold blue</b>. The AI writes the story (without an AI, the title and the best sentence of the clip are used). No captions in this layout. Leave the last line empty for "Follow <i>your channel</i> for more clips like this."</div>
    </div>
    <div id="gpBox" class="hide" style="margin:8px 0;padding:12px;border:1px solid var(--line);border-radius:10px">
      <div class="grid" style="align-items:end">
        <div><label for="gpSel">Gameplay under the clip</label><select id="gpSel"><option value="">Mix all my gameplay videos</option></select></div>
        <div><label for="gpFile">Add a gameplay video</label><input type="file" id="gpFile" accept=".mp4,.mov,.mkv,.webm,.m4v"></div>
        <div><button class="ghost" id="gpFolder">Open the gameplay folder</button></div>
      </div>
      <div class="msg" id="gpMsg" style="margin-top:6px"></div>
      <div class="msg" style="margin-top:6px">Each clip gets a random part of the gameplay, with no sound. <b>Use gameplay you recorded yourself</b> (e.g. Minecraft parkour or GTA driving, recorded with OBS) - gameplay downloaded from other YouTubers can get your clips claimed.</div>
    </div>
    <label class="check"><input type="checkbox" id="useAi" checked> Let AI pick the viral moments (otherwise a built-in scorer does)</label>
    <div style="max-width:420px;margin:4px 0 6px"><label for="channelName">Your channel name (used at the end of each description)</label><input type="text" id="channelName" placeholder="e.g. Hot Mic Moments"></div>
    <label class="check"><input type="checkbox" id="showTitle" checked> Put a hook title at the top of each clip</label>
    <label class="check"><input type="checkbox" id="safeMode" checked> Skip moments that break YouTube's rules (slurs, harassment, sexual content)</label>
    <label class="check"><input type="checkbox" id="bleep" checked> Bleep swear words (and show them as F*** in the captions)</label>
    <details id="campBox" style="margin-top:6px">
      <summary>Clipping campaign (Whop): logo and caption rules</summary>
      <label class="check" style="margin-top:10px"><input type="checkbox" id="campOn"> <b>Use these campaign rules for the next clips</b></label>
      <div class="grid" style="margin-top:8px">
        <div><label for="cMust">Every title must mention</label><input type="text" id="cMust" placeholder="e.g. Preme"></div>
        <div><label for="cBan">Never mention (and skip moments about)</label><input type="text" id="cBan" placeholder="e.g. Drake"></div>
        <div><label for="cFocus">Clips must be about</label><input type="text" id="cFocus" placeholder="e.g. Preme"></div>
        <div><label for="cTags">Required hashtags</label><input type="text" id="cTags" placeholder="e.g. #preme #kick"></div>
      </div>
      <div class="msg" id="campFrom"></div>
      <div class="grid" style="margin-top:8px;align-items:end">
        <div><label for="wm">Campaign logo (watermark)</label><select id="wm"><option value="">No logo</option></select></div>
        <div><label for="wmFile">Add a logo (PNG from the campaign)</label><input type="file" id="wmFile" accept=".png,.jpg,.jpeg,.webp"></div>
        <div style="text-align:center"><img id="wmPrev" alt="" style="max-height:70px;max-width:100%;background:repeating-conic-gradient(#333 0 25%,#222 0 50%) 0 0/16px 16px;border-radius:6px" class="hide"></div>
      </div>
      <div class="grid" style="margin-top:8px">
        <div><label for="wmPos">Logo position</label><select id="wmPos"><option value="upper">Upper middle</option><option value="middle">Middle</option><option value="lower" selected>Lower middle (above the captions)</option></select></div>
        <div><label for="wmSize">Logo size (% of the width)</label><input type="number" id="wmSize" min="10" max="80" value="30"></div>
        <div><label for="wmOpacity">Logo opacity (%)</label><input type="number" id="wmOpacity" min="60" max="100" value="100"></div>
      </div>
      <div class="msg" style="margin-top:6px">The logo always sits in the middle of the width, never at an edge or corner, so campaigns count it as visible. Untick the box above for your normal clips.</div>
      <div class="msg" id="wmMsg"></div>
    </details>
    <details>
      <summary>Advanced</summary>
      <div class="grid" style="margin-top:12px">
        <div><label>Transcription accuracy</label>
          <select id="whisper">
            <option value="base">Normal (fast)</option>
            <option value="small">Better (about 2-3x slower)</option>
          </select></div>
        <div><label>Ollama address</label><input type="text" id="host"></div>
      </div>
    </details>
    <div style="margin-top:18px" class="row">
      <button class="big" id="startBtn">Make clips</button>
      <span class="msg" id="startMsg"></span>
    </div>
  </div>

  <div class="panel hide" id="runPanel">
    <div class="row" style="justify-content:space-between">
      <h2 id="runTitle" style="margin:0"></h2>
      <div class="row">
        <button class="ghost hide" id="cancelBtn">Stop</button>
        <button class="ghost hide" id="thumbsBtn">Make thumbnails</button>
        <button class="ghost" id="folderBtn">Open folder</button>
        <a class="btn hide" id="zipBtn">Download all (zip)</a>
      </div>
    </div>
    <div class="bar" id="barWrap"><div id="bar"></div></div>
    <div class="msg" id="runMsg"></div>
    <div class="note hide" id="runEngines"></div>
    <div class="warn hide" id="runWarn"></div>
    <div class="note hide" id="runNote"></div>
    <div class="note hide" id="runPolicy"></div>
    <div class="error hide" id="runError"></div>
    <div class="clips" id="clips" style="margin-top:16px"></div>
  </div>

  <div class="panel">
    <h2>Past runs</h2>
    <ul class="runs" id="runs"></ul>
  </div>
  </div>
</div>
<script>
const $ = (id) => document.getElementById(id);
function esc(s) { const d = document.createElement("div"); d.innerText = s == null ? "" : String(s); return d.innerHTML; }
// page settings are saved in the Clip Factory folder (prefs.json), so they stay even if the browser forgets
const store = {
  cache: {}, pending: {}, timer: null,
  get(k) { if (k in this.cache) return this.cache[k]; try { return localStorage.getItem(k); } catch (e) { return null; } },
  set(k, v) {
    v = String(v); this.cache[k] = v; this.pending[k] = v;
    try { localStorage.setItem(k, v); } catch (e) {}
    clearTimeout(this.timer);
    this.timer = setTimeout(() => {
      const body = JSON.stringify(this.pending); this.pending = {};
      fetch("/api/prefs", { method: "POST", headers: { "Content-Type": "application/json" }, body }).catch(() => {});
    }, 300);
  },
  async load() { try { const r = await fetch("/api/prefs"); if (r.ok) this.cache = await r.json(); } catch (e) {} },
};
const SETTINGS = ["channelName", "kind", "count", "minLen", "maxLen", "layout", "captions", "whisper", "host", "useAi", "showTitle", "safeMode", "bleep",
  "campOn", "cMust", "cBan", "cFocus", "cTags", "wmPos", "wmSize", "wmOpacity", "gpSel", "quality", "lang", "dlCookies", "capPos", "emojis", "music", "musicVol", "outSize", "postCta", "capSize", "zooms", "focusWho", "styleUrl", "voiceover", "voice"];

let currentRun = null, pollTimer = null, shown = new Set();

async function api(url, opts) {
  const resp = await fetch(url, opts);
  let data = {};
  try { data = await resp.json(); } catch (e) {}
  if (!resp.ok) throw new Error(data.error || `Request failed (${resp.status})`);
  return data;
}

function loadSettings() {
  for (const id of SETTINGS) {
    const v = store.get("cf_" + id);
    if (v == null) continue;
    if ($(id).type === "checkbox") $(id).checked = v === "1"; else $(id).value = v;
    if ($(id).tagName === "SELECT" && $(id).selectedIndex < 0) $(id).selectedIndex = 0;  // a choice that no longer exists
  }
  if (store.get("cf_capv") !== "2") { $("captions").value = "hormozi"; store.set("cf_captions", "hormozi"); store.set("cf_capv", "2"); }  // the new captions, once
  if (store.get("cf_lenv") !== "2") {  // the new 15-35 s default, once (only if the old 20-60 s default was still set)
    if (+$("minLen").value === 20 && +$("maxLen").value === 60) { $("minLen").value = 15; $("maxLen").value = 35; store.set("cf_minLen", "15"); store.set("cf_maxLen", "35"); }
    store.set("cf_lenv", "2");
  }
}
function saveSettings() {
  for (const id of SETTINGS) store.set("cf_" + id, $(id).type === "checkbox" ? ($(id).checked ? "1" : "0") : $(id).value);
  store.set("cf_model", $("model").value);
}

async function loadStatus() {
  const st = await api("/api/status");
  if (!$("host").value) $("host").value = st.default_host;
  if (st.ffmpeg_error) { $("sysError").innerText = st.ffmpeg_error; $("sysError").classList.remove("hide"); }
  if (st.active) openRun(st.active);
}

async function loadInputs(select) {
  const data = await api("/api/inputs");
  const prev = select || $("inputSel").value;
  $("inputSel").innerHTML = data.files.length
    ? data.files.map((f) => `<option value="${esc(f.name)}">${esc(f.name)} (${f.size_mb} MB)</option>`).join("")
    : '<option value="">(empty - upload a video, or put one in the input folder and press Refresh)</option>';
  if (prev && data.files.some((f) => f.name === prev)) $("inputSel").value = prev;
}

async function loadModels() {
  const data = await api("/api/models?host=" + encodeURIComponent($("host").value));
  const wanted = store.get("cf_model") || "llama3";
  if (!data.models.length) {
    $("model").innerHTML = `<option value="${esc(wanted)}">${esc(wanted)}${data.reachable ? " (not installed!)" : " (Ollama isn't running)"}</option>`;
    return;
  }
  $("model").innerHTML = data.models.map((m) => `<option value="${esc(m)}">${esc(m)}</option>`).join("");
  const match = data.models.find((m) => m === wanted) || data.models.find((m) => m.split(":")[0] === wanted.split(":")[0]);
  if (match) $("model").value = match;
}

$("refreshInputs").onclick = () => loadInputs();
$("host").onchange = () => { saveSettings(); loadModels(); };

$("uploadFile").onchange = () => {
  const file = $("uploadFile").files[0];
  if (!file) return;
  const form = new FormData();
  form.append("file", file);
  const xhr = new XMLHttpRequest();
  xhr.open("POST", "/api/upload");
  $("startBtn").disabled = true;
  xhr.upload.onprogress = (e) => { if (e.lengthComputable) $("uploadMsg").innerText = `Uploading... ${Math.round(e.loaded / e.total * 100)}%`; };
  xhr.onload = async () => {
    $("startBtn").disabled = false;
    let data = {};
    try { data = JSON.parse(xhr.responseText); } catch (e) {}
    if (xhr.status !== 200) { $("uploadMsg").innerHTML = `<span class="error">${esc(data.error || "Upload failed.")}</span>`; return; }
    $("uploadMsg").innerText = "Uploaded - it's selected above.";
    $("pathInput").value = "";
    await loadInputs(data.name);
  };
  xhr.onerror = () => { $("startBtn").disabled = false; $("uploadMsg").innerHTML = '<span class="error">Upload failed - is the app still running?</span>'; };
  xhr.send(form);
};

$("startBtn").onclick = async () => {
  saveSettings();
  $("startMsg").innerText = "";
  const body = { input: $("inputSel").value, path: $("pathInput").value, ...clipSettings() };
  $("startBtn").disabled = true;
  try {
    const data = await api("/api/start", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    openRun(data.id);
    loadRuns();
  } catch (e) {
    $("startMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`;
    $("startBtn").disabled = false;
  }
};

function clipSettings() {
  return {
    count: +$("count").value, min_len: +$("minLen").value, max_len: +$("maxLen").value,
    layout: $("layout").value, captions: $("captions").value, show_title: $("showTitle").checked,
    whisper: $("whisper").value, use_ai: $("useAi").checked, host: $("host").value, model: $("model").value,
    safe_mode: $("safeMode").checked, bleep: $("bleep").checked, kind: $("kind").value, channel_name: $("channelName").value,
    gameplay: $("gpSel").value, lang: $("lang").value,
    caption_pos: $("capPos").value, emojis: $("emojis").checked, music: $("music").value, music_vol: $("musicVol").value, out_size: $("outSize").value, post_cta: $("postCta").value, cap_size: $("capSize").value,
    zooms: $("zooms").checked, focus: $("focusWho").value, voiceover: $("voiceover").checked, voice: $("voice").value,
    ...($("campOn").checked ? { c_must: $("cMust").value, c_ban: $("cBan").value, c_focus: $("cFocus").value, c_tags: $("cTags").value,
      wm: $("wm").value, wm_pos: $("wmPos").value, wm_size: +$("wmSize").value, wm_opacity: +$("wmOpacity").value } : {}),
  };
}

// ---------- background music ----------
async function loadMusic() {
  let d; try { d = await api("/api/music"); } catch (e) { return; }
  const want = $("music").value || store.get("cf_music") || "";
  $("music").innerHTML = '<option value="">No music</option><option value="mix">Mix all my tracks</option>' + d.files.map((f) => `<option value="${esc(f.name)}">${esc(f.name)}</option>`).join("");
  if (want === "mix" || d.files.some((f) => f.name === want)) $("music").value = want;
  $("musicMsg").innerHTML = d.files.length ? `${d.files.length} track${d.files.length > 1 ? "s" : ""} in your music folder.` : "No tracks yet - add an MP3 from YouTube's Audio Library.";
}
$("musicFile").onchange = async () => {
  const f = $("musicFile").files[0]; if (!f) return;
  const fd = new FormData(); fd.append("file", f);
  $("musicMsg").innerText = `Adding ${f.name}...`;
  try { await api("/api/music", { method: "POST", body: fd }); if (!$("music").value) { $("music").value = "mix"; } await loadMusic(); if ($("music").value === "") $("music").value = "mix"; saveSettings(); }
  catch (e) { $("musicMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  $("musicFile").value = "";
};
$("musicFolder").onclick = async () => { try { const r = await postJson("/api/music/open-folder"); $("musicMsg").innerText = "Opened: " + r.path; } catch (e) { $("musicMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; } };

// ---------- gameplay videos (clip + gameplay layout) ----------
async function loadGameplay() {
  let d; try { d = await api("/api/gameplay"); } catch (e) { return; }
  const want = $("gpSel").value || store.get("cf_gpSel") || "";
  $("gpSel").innerHTML = '<option value="">Mix all my gameplay videos</option>' + d.files.map((f) => `<option value="${esc(f.name)}">${esc(f.name)} (${f.size_mb} MB)</option>`).join("");
  if (d.files.some((f) => f.name === want)) $("gpSel").value = want;
  $("gpMsg").innerHTML = d.files.length ? `${d.files.length} gameplay video${d.files.length > 1 ? "s" : ""} ready.`
    : '<span class="error">No gameplay videos yet - add one (a few minutes of gameplay is enough).</span>';
}
// ---------- copy the style of an example video ----------
async function copyStyle(file) {
  const out = $("styleOut");
  out.innerHTML = '<span class="msg">Reading the video: downloading it, looking at its captions, layout and cuts (about a minute)...</span>';
  $("styleBtn").disabled = true;
  try {
    let r;
    if (file) { const fd = new FormData(); fd.append("file", file); r = await fetch("/api/style/read", { method: "POST", body: fd }); }
    else r = await fetch("/api/style/read", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: $("styleUrl").value, cookies: $("dlCookies").value }) });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "Couldn't read that video.");
    applySettings(d.settings);
    lastStyle = { settings: d.settings, summary: d.summary, source: file ? file.name : $("styleUrl").value };
    out.innerHTML = `<div class="row" style="gap:6px;margin-bottom:6px">${d.frames.map((f) => `<img src="${f}" alt="" style="width:72px;border-radius:6px">`).join("")}</div>
      <div><b style="color:var(--ok)">&#10003; Settings changed to match this video:</b></div>
      <ul style="margin:4px 0 4px 18px;padding:0">${d.summary.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
      <div class="msg">Read by: ${esc(d.engine)}. Now pick your video above (e.g. an IShowSpeed stream), set How many clips, and click Make clips. <button class="ghost" type="button" id="stylePrev" style="padding:2px 10px;font-size:12px">&#128065; See how it looks</button></div>`;
    out.innerHTML += `<div class="row" style="margin-top:6px"><input id="presetName" placeholder="Name this style, e.g. History - my favourite" style="flex:0 1 320px"><button class="ghost" type="button" id="presetSave">Save as preset</button><span class="msg" id="presetSaved"></span></div>`;
    $("presetSave").onclick = savePreset;
    $("stylePrev").onclick = capPreview;
  } catch (e) { out.innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  $("styleBtn").disabled = false;
}
$("styleBtn").onclick = () => copyStyle(null);
$("styleFile").onchange = () => { const f = $("styleFile").files[0]; if (f) copyStyle(f); $("styleFile").value = ""; };

// ---------- style presets ----------
let lastStyle = null, styleData = { presets: {}, niches: {} };
function applySettings(settings) {
  for (const [id, v] of Object.entries(settings)) {
    if (!$(id)) continue;
    if ($(id).type === "checkbox") $(id).checked = !!v; else $(id).value = v;
  }
  saveSettings(); showGameplayBox();
}
function fmtM(n) { return n >= 1e9 ? (n / 1e9).toFixed(1) + "B" : n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e3 ? Math.round(n / 1e3) + "K" : String(n); }
function renderLearnList() {
  const g = styleData.niches[$("learnNiche").value];
  if (!g) return;
  $("learnList").innerHTML = `For <b>${esc(g.for)}</b>. Each channel's most-viewed Short of the last year is read on your PC and saved as a preset (only the editing style - never their video):<ul style="margin:4px 0 0 18px;padding:0">` +
    g.channels.map((c) => `<li><b>${esc(c.name.trim())}</b> (${esc(c.handle)}) - ${fmtM(c.subs)} subscribers, ${fmtM(c.short_views_1y)} Shorts views - <a href="${esc(c.url)}" target="_blank" rel="noopener" style="color:var(--accent)">their top Short (${fmtM(c.views)} views)</a></li>`).join("") + "</ul>";
}
function renderPresets() {
  const names = Object.keys(styleData.presets).sort();
  const keep = $("presetSel").value;
  $("presetSel").innerHTML = names.length ? names.map((n) => `<option value="${esc(n)}">${esc(n)}</option>`).join("") : '<option value="">(none saved yet)</option>';
  if (names.includes(keep)) $("presetSel").value = keep;
}
let learnTimer = null;
function showLearning(l) {
  if (!l) return;
  const err = l.errors && l.errors.length ? `<div class="error" style="margin-top:4px">${l.errors.map(esc).join("<br>")}</div>` : "";
  $("learnMsg").innerHTML = l.message ? esc(l.message) + (l.busy ? ` (${l.done} of ${l.total})` : "") + err : "";
  $("learnBtn").disabled = !!l.busy;
  clearTimeout(learnTimer);
  if (l.busy) learnTimer = setTimeout(loadPresets, 3000);
}
async function loadPresets() {
  try { styleData = await api("/api/style/presets"); } catch (e) { return; }
  renderPresets();
  if (!$("learnNiche").options.length) {
    $("learnNiche").innerHTML = Object.entries(styleData.niches).map(([k, g]) => `<option value="${k}">${esc(g.label)} - for ${esc(g.for)}</option>`).join("");
  }
  renderLearnList(); showLearning(styleData.learning);
}
$("learnNiche").onchange = renderLearnList;
$("learnBtn").onclick = async () => {
  try { const r = await postJson("/api/style/learn", { niche: $("learnNiche").value, cookies: $("dlCookies").value }); showLearning(r.learning); setTimeout(loadPresets, 2000); }
  catch (e) { $("learnMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
};
$("presetUse").onclick = () => {
  const p = styleData.presets[$("presetSel").value];
  if (!p) return;
  applySettings(p.settings);
  $("styleOut").innerHTML = `<div><b style="color:var(--ok)">&#10003; Using the preset "${esc($("presetSel").value)}":</b></div><ul style="margin:4px 0 4px 18px;padding:0">${(p.summary || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`;
};
$("presetDel").onclick = async () => {
  const n = $("presetSel").value; if (!n) return;
  try { styleData = await postJson("/api/style/presets", { delete: n }); renderPresets(); } catch (e) {}
};
async function savePreset() {
  if (!lastStyle) return;
  const name = $("presetName").value.trim();
  try {
    styleData = await postJson("/api/style/presets", { name, settings: lastStyle.settings, source: lastStyle.source, summary: lastStyle.summary });
    renderPresets(); $("presetSel").value = name; $("presetSaved").innerText = "Saved.";
  } catch (e) { $("presetSaved").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
}

// ---------- caption preview: a picture of the chosen style ----------
let previewBusy = false;
async function capPreview() {
  if (previewBusy) return;
  previewBusy = true;
  $("capPreview").classList.remove("hide");
  $("capPreviewMsg").innerText = "Making the preview (a few seconds)...";
  try {
    const r = await fetch("/api/caption-preview", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ captions: $("captions").value, layout: $("layout").value, caption_pos: $("capPos").value,
        input: $("inputSel").value, post_cta: $("postCta").value, cap_size: $("capSize").value, channel_name: $("channelName").value }) });
    if (!r.ok) { let m = "Couldn't make the preview."; try { m = (await r.json()).error || m; } catch (e) {} throw new Error(m); }
    const url = URL.createObjectURL(await r.blob());
    $("capPreviewImg").src = url; $("capPreviewImg").style.display = "inline-block";
    const opt = $("captions").selectedOptions[0];
    $("capPreviewMsg").innerText = $("layout").value === "post" ? "Text post layout" : (opt ? opt.textContent : "");
  } catch (e) { $("capPreviewMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  previewBusy = false;
}
$("capPreviewBtn").onclick = capPreview;
$("capPreviewClose").onclick = () => $("capPreview").classList.add("hide");
for (const id of ["captions", "layout", "capPos", "capSize"]) $(id).addEventListener("change", () => { if (!$("capPreview").classList.contains("hide")) capPreview(); });

function showGameplayBox() {
  const on = $("layout").value === "gameplay"; $("gpBox").classList.toggle("hide", !on); if (on) loadGameplay();
  $("postBox").classList.toggle("hide", $("layout").value !== "post");
}
$("layout").addEventListener("change", showGameplayBox);
const showLangNote = () => $("langNote").classList.toggle("hide", !$("lang").value);
$("lang").addEventListener("change", showLangNote);
$("gpFile").onchange = async () => {
  const f = $("gpFile").files[0]; if (!f) return;
  const fd = new FormData(); fd.append("file", f);
  $("gpMsg").innerText = `Adding ${f.name} (${Math.round(f.size / 1e6)} MB)...`;
  try { await api("/api/gameplay", { method: "POST", body: fd }); await loadGameplay(); }
  catch (e) { $("gpMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  $("gpFile").value = "";
};
$("gpFolder").onclick = async () => { try { const r = await postJson("/api/gameplay/open-folder"); $("gpMsg").innerText = "Opened: " + r.path + " - put gameplay videos there, then change the layout again to refresh."; } catch (e) { $("gpMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; } };

// ---------- campaign logo ----------
function showWm() {
  const n = $("wm").value;
  $("wmPrev").classList.toggle("hide", !n);
  if (n) $("wmPrev").src = "/watermarks/" + encodeURIComponent(n) + "?t=" + Date.now();
}
async function loadWatermarks(select) {
  let d; try { d = await api("/api/watermarks"); } catch (e) { return; }
  const want = select || store.get("cf_wm") || "";
  $("wm").innerHTML = '<option value="">No logo</option>' + d.names.map((n) => `<option value="${esc(n)}">${esc(n.replace(/\.png$/, ""))}</option>`).join("");
  if (d.names.includes(want)) $("wm").value = want;
  showWm();
}
$("wm").onchange = () => { store.set("cf_wm", $("wm").value); showWm(); };
$("wmFile").onchange = async () => {
  const f = $("wmFile").files[0]; if (!f) return;
  const fd = new FormData(); fd.append("file", f);
  $("wmMsg").innerText = "Adding the logo...";
  try {
    const r = await api("/api/watermarks", { method: "POST", body: fd });
    store.set("cf_wm", r.name); await loadWatermarks(r.name);
    $("wmMsg").innerHTML = '<span style="color:var(--ok)">Logo added. It will be on every clip while the campaign box is ticked.</span>';
    if (!$("campOn").checked) { $("campOn").checked = true; saveSettings(); }
  } catch (e) { $("wmMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  $("wmFile").value = "";
};
if (store.get("cf_campOn") === "1") $("campBox").open = true;

function openRun(id) {
  showTab("clips");
  currentRun = id;
  shown = new Set();
  $("clips").innerHTML = "";
  $("runPanel").classList.remove("hide");
  clearInterval(pollTimer);
  poll();
  pollTimer = setInterval(poll, 1500);
  $("runPanel").scrollIntoView({ behavior: "smooth", block: "start" });
}

function clipCard(c) {
  const el = document.createElement("div");
  el.className = "card";
  el.dataset.n = c.n;
  el.innerHTML = `
    <div class="media">${c.poster ? `<img src="${c.poster}" alt="">` : ""}<span class="num">#${c.n}</span><span class="play">&#9654;</span></div>
    <div class="body">
      <div class="t">${esc(c.title)}</div>
      <div class="meta">${c.length}s &middot; from ${esc(c.at)} &middot; score ${c.score}${c.rated_by === "heuristic" ? " (built-in)" : " &middot; " + esc(c.rated_by)}</div>
      ${policyBadge(c.policy)}
      <div class="actions">
        <a class="btn" href="${c.download}" download>Download</a>
        <button class="ghost copy">Copy title</button>
      </div>
      <div class="actions">
        <button class="ghost copydesc">Copy description</button>
        <button class="ghost copytags">Copy tags</button>
      </div>
      <div class="actions">
        <button class="ghost copyhash">Copy hashtags</button>
      </div>
      ${c.cover ? `<div class="thumbs"><a href="${c.cover}" target="_blank" rel="noopener" title="Cover 9:16"><img src="${c.cover}" alt="Cover"></a><a href="${c.thumb}" target="_blank" rel="noopener" title="Thumbnail 16:9"><img src="${c.thumb}" alt="Thumbnail"></a></div>
        <div class="actions"><a class="btn ghost" href="${c.cover}" download="${esc(c.n + " - cover.jpg")}">Cover 9:16</a><a class="btn ghost" href="${c.thumb}" download="${esc(c.n + " - thumbnail.jpg")}">Thumbnail 16:9</a></div>` : ""}
      <details class="uptext"><summary class="msg" style="cursor:pointer">Upload text</summary><div class="uptext-body"></div></details>
      <button class="ghost rulescheck" style="padding:6px;font-size:12px">Full rules check</button>
    </div>`;
  el.querySelector(".media").onclick = () => {
    const media = el.querySelector(".media");
    if (media.querySelector("video")) return;
    media.innerHTML = `<video src="${c.url}" controls autoplay playsinline></video><span class="num">#${c.n}</span>`;
  };
  el.querySelector(".rulescheck").onclick = () => {
    $("pTitle").value = c.title; $("pDesc").value = ""; $("pText").value = c.text || "";
    showTab("rules"); $("pTitle").scrollIntoView({ behavior: "smooth", block: "center" }); runPolicyCheck(true);
  };
  const copy = async (btn, text, label) => {
    try { await navigator.clipboard.writeText(text); btn.innerText = "Copied"; } catch (err) { btn.innerText = "Can't copy"; }
    setTimeout(() => (btn.innerText = label), 1500);
  };
  el.querySelector(".copy").onclick = (e) => copy(e.target, c.title, "Copy title");
  el.querySelector(".copydesc").onclick = (e) => copy(e.target, el._upload ? el._upload.description : c.title, "Copy description");
  el.querySelector(".copytags").onclick = (e) => copy(e.target, el._upload ? el._upload.tags.join(", ") : "", "Copy tags");
  el.querySelector(".copyhash").onclick = (e) => copy(e.target, el._upload ? (el._upload.hashtags || []).map((h) => "#" + h).join(" ") : "", "Copy hashtags");
  setUpload(el, c.upload);
  return el;
}

function setUpload(el, up) {
  el._upload = up || null;
  const body = el.querySelector(".uptext-body");
  if (!up) { body.innerHTML = '<div class="msg">Writing the description...</div>'; return; }
  body.innerHTML = `<div class="msg" style="margin-top:6px">Description${up.by && up.by !== "built-in" ? " (written by " + esc(up.by) + ")" : ""}</div>
    <textarea readonly style="min-height:120px;font-size:12px">${esc(up.description)}</textarea>
    <div class="msg" style="margin-top:6px">Tags</div>
    <textarea readonly style="min-height:60px;font-size:12px">${esc(up.tags.join(", "))}</textarea>
    <div class="msg" style="margin-top:6px">Hashtags</div>
    <textarea readonly style="min-height:36px;font-size:12px">${esc((up.hashtags || []).map((h) => "#" + h).join(" "))}</textarea>`;
}

function pendingCard(n, active) {
  const el = document.createElement("div");
  el.className = "card pending";
  el.dataset.pending = n;
  el.innerText = active ? `Clip ${n} is being cut...` : `Clip ${n} - waiting`;
  return el;
}

async function poll() {
  if (!currentRun) return;
  let run;
  try { run = await api(`/api/runs/${currentRun}`); } catch (e) { $("runMsg").innerText = "Can't reach the app - is it still running?"; return; }
  const running = run.status === "running";
  $("runTitle").innerText = run.video;
  $("bar").style.width = (running ? run.percent || 0 : 100) + "%";
  $("barWrap").classList.toggle("hide", !running);
  $("runMsg").innerText = run.message || "";
  $("runWarn").innerText = run.warning || ""; $("runWarn").classList.toggle("hide", !run.warning);
  $("runNote").innerText = run.note || ""; $("runNote").classList.toggle("hide", !run.note);
  $("runPolicy").innerText = run.policy_note ? "YouTube rules: " + run.policy_note : ""; $("runPolicy").classList.toggle("hide", !run.policy_note);
  const eng = run.engines || {};
  const engText = [eng.transcribe && "Speech: " + eng.transcribe, eng.moments && "Moments picked by: " + eng.moments].filter(Boolean).join("  \u00b7  ");
  $("runEngines").innerText = engText; $("runEngines").classList.toggle("hide", !engText);
  let err = run.error || "";
  if (run.failed && run.failed.length) err += (err ? "\n" : "") + `Clip(s) ${run.failed.map((f) => f.n).join(", ")} couldn't be made: ${run.failed[run.failed.length - 1].error}`;
  $("runError").innerText = err; $("runError").classList.toggle("hide", !err);
  $("cancelBtn").classList.toggle("hide", !running);
  $("zipBtn").classList.toggle("hide", !run.clips.length);
  $("thumbsBtn").classList.toggle("hide", running || !run.clips.some((c) => !c.cover));
  $("zipBtn").href = `/api/runs/${run.id}/zip`;
  $("zipBtn").innerText = running ? `Download finished (${run.clips.length}) as zip` : "Download all (zip)";

  // finished clips appear one by one, in place, without touching ones already shown (so playing videos keep playing)
  for (const c of run.clips) {
    if (shown.has(c.n)) {
      // the AI's description can arrive after the clip - refresh just that card's upload text
      const card = $("clips").querySelector(`.card[data-n="${c.n}"]`);
      if (card && c.upload && (!card._upload || card._upload.by !== c.upload.by)) setUpload(card, c.upload);
      continue;
    }
    shown.add(c.n);
    const card = clipCard(c);
    const placeholder = $("clips").querySelector(`[data-pending="${c.n}"]`);
    if (placeholder) placeholder.replaceWith(card); else $("clips").appendChild(card);
  }
  $("clips").querySelectorAll("[data-pending]").forEach((el) => el.remove());
  if (running && run.planned) {
    const failed = new Set((run.failed || []).map((f) => f.n));
    const next = Math.max(0, ...run.clips.map((c) => c.n), ...failed) + 1;
    for (let n = next; n <= Math.min(run.planned, next + 3); n++) $("clips").appendChild(pendingCard(n, n === next));
  }
  if (!running) {
    clearInterval(pollTimer);
    $("startBtn").disabled = false;
    loadRuns();
  } else {
    $("startBtn").disabled = true;
  }
}

$("cancelBtn").onclick = async () => { if (currentRun && confirm("Stop making clips? The finished ones are kept.")) { try { await api(`/api/runs/${currentRun}/cancel`, { method: "POST" }); } catch (e) {} } };
$("thumbsBtn").onclick = async () => {
  if (!currentRun) return;
  $("thumbsBtn").disabled = true; $("thumbsBtn").innerText = "Making thumbnails...";
  try { await api(`/api/runs/${currentRun}/thumbs`, { method: "POST" }); openRun(currentRun); }
  catch (e) { alert(e.message); }
  finally { $("thumbsBtn").disabled = false; $("thumbsBtn").innerText = "Make thumbnails"; }
};
$("folderBtn").onclick = async () => { if (!currentRun) return; try { await api(`/api/runs/${currentRun}/open-folder`, { method: "POST" }); } catch (e) { alert(e.message); } };

async function loadRuns() {
  const data = await api("/api/runs");
  $("runs").innerHTML = data.runs.length
    ? data.runs.map((r) => `<li data-id="${esc(r.id)}"><span class="v">${esc(r.video)}</span><span class="d">${esc(r.created)}</span>
        <span class="d">${r.made}${r.planned ? " / " + r.planned : ""} clips</span><span class="pill ${esc(r.status)}">${esc(r.status)}</span></li>`).join("")
    : '<li style="cursor:default"><span class="d">Nothing yet.</span></li>';
  $("runs").querySelectorAll("li[data-id]").forEach((li) => (li.onclick = () => openRun(li.dataset.id)));
}

// ---------- Find viral videos ----------
function showTab(name) {
  for (const [tab, btn, id] of [["tabFind", "tabBtnFind", "find"], ["tabClips", "tabBtnClips", "clips"], ["tabRules", "tabBtnRules", "rules"], ["tabStats", "tabBtnStats", "stats"], ["tabPub", "tabBtnPub", "pub"], ["tabLib", "tabBtnLib", "lib"], ["tabCamp", "tabBtnCamp", "camp"], ["tabCal", "tabBtnCal", "cal"]]) {
    $(tab).classList.toggle("hide", name !== id);
    $(btn).classList.toggle("on", name === id);
  }
  store.set("cf_tab", name);
}
document.querySelectorAll(".tabs button[data-tab]").forEach((b) => (b.onclick = () => showTab(b.dataset.tab)));

function fmtCount(n) {
  if (n == null) return "?";
  for (const [size, suf] of [[1e9, "B"], [1e6, "M"], [1e3, "K"]]) if (n >= size) return (n / size).toFixed(1).replace(/\.0$/, "") + suf;
  return String(Math.round(n));
}
function fmtAge(h) {
  if (h == null) return "";
  if (h < 1) return "just now";
  if (h < 24) return `${Math.round(h)} hour${Math.round(h) === 1 ? "" : "s"} ago`;
  const d = Math.round(h / 24);
  return `${d} day${d === 1 ? "" : "s"} ago`;
}
function fmtDur(s) {
  if (!s) return "";
  s = Math.round(s);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")}` : `${m}:${String(sec).padStart(2, "0")}`;
}

let trendData = null, trendTimer = null, dlTimer = null, knownDone = new Set();

function listKind() { return document.querySelector("input[name=listKind]:checked").value; }
async function loadStreamers() {
  const kind = listKind();
  const data = await api("/api/streamers?kind=" + kind);
  $("streamers").value = data.names.join("\n");
  const pod = kind === "podcasts";
  $("listLabel").innerText = pod ? "Your podcasts - one per line (their YouTube @name or channel link)" : "Your streamers - one per line (their YouTube @name or channel link)";
  $("scanBtn").innerText = pod ? "Scan my podcasts" : "Scan my streamers";
  $("podcastNote").classList.toggle("hide", !pod);
  $("incStreams").parentElement.classList.toggle("hide", pod);
  $("episodesOnly").checked = pod;
  // clips made from here use podcast settings when podcasts are picked
  if (pod && $("kind").value !== "podcast") { $("kind").value = "podcast"; applyKind(); }
  if (!pod && $("kind").value === "podcast") { $("kind").value = "stream"; applyKind(); }
}
document.querySelectorAll("input[name=listKind]").forEach((r) => (r.onchange = () => { store.set("cf_listKind", listKind()); loadStreamers(); }));
function applyKind() {
  if ($("kind").value === "podcast") {
    $("layout").value = "podcast"; $("minLen").value = 30; $("maxLen").value = 90;
    $("kindNote").innerText = "Podcast settings: split screen, 30-90 s clips, AI looks for hot takes, stories and debates.";
  } else if ($("kind").value === "stream") {
    if ($("layout").value === "podcast") $("layout").value = "crop";
    $("minLen").value = 15; $("maxLen").value = 45;
    $("kindNote").innerText = "Streamer settings: 15-45 s clips, AI looks for big reactions, rage, fails, chat moments and collabs.";
  } else {
    if ($("layout").value === "podcast") $("layout").value = "crop";
    $("minLen").value = 20; $("maxLen").value = 60;
    $("kindNote").innerText = "";
  }
  saveSettings();
}
$("kind").onchange = applyKind;

function renderTrends() {
  const st = trendData;
  if (!st) return;
  const busy = st.status === "running";
  $("scanBtn").disabled = busy; $("searchBtn").disabled = busy;
  $("trendMsg").innerHTML = busy ? esc(st.message || "Looking...") : st.status === "error" ? `<span class="error">${esc(st.error)}</span>` : "";
  const result = st.result;
  if (!result) { $("resultsPanel").classList.add("hide"); return; }
  $("resultsPanel").classList.remove("hide");
  $("resultsTitle").innerText = `${result.videos.length} videos - ${st.label || ""}${st.updated ? " (" + st.updated + ")" : ""}`;
  const failed = result.failed || [];
  $("failedMsg").innerText = failed.length ? "Couldn't load: " + failed.map((f) => `${f.name} (${f.error})`).join("; ") + " - check those names." : "";
  $("failedMsg").classList.toggle("hide", !failed.length);

  const sum = st.summary;
  $("askAi").disabled = st.summary_status === "running" || busy || !result.videos.length;
  $("askAi").innerText = st.summary_status === "running" ? "AI is thinking..." : "Ask AI what's hot";
  if (sum && (sum.trends.length || sum.picks.length)) {
    $("summary").innerHTML = `<div class="summary">
      ${sum.trends.length ? `<b>What's blowing up right now</b><ul>${sum.trends.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : ""}
      <b style="display:block;margin-top:8px">Best to clip</b><ul>${sum.picks.map((p) => `<li><b>#${p.n} ${esc(p.title)}</b> - ${esc(p.why)}</li>`).join("")}</ul>
      ${sum.source === "numbers" && sum.error ? `<div class="warn">No AI could answer (${esc(sum.error)}) - these picks are by the numbers.</div>` : `<div class="note">Answered by ${esc(sum.source)}</div>`}
    </div>`;
  } else { $("summary").innerHTML = ""; }

  const key = $("sortBy").value;
  const vids = result.videos.map((v, i) => ({ ...v, n: i + 1 }));
  if (key === "vs_normal") vids.sort((a, b) => (b.vs_normal || 0) - (a.vs_normal || 0));
  else if (key === "views") vids.sort((a, b) => (b.views || 0) - (a.views || 0));
  else if (key === "newest") vids.sort((a, b) => (a.age_hours ?? 1e9) - (b.age_hours ?? 1e9));
  $("vids").innerHTML = vids.length ? vids.map((v) => `
    <div class="vid">
      <div class="rank">#${v.n}</div>
      <a href="${esc(v.url)}" target="_blank" rel="noopener"><img src="${esc(v.thumb)}" alt="" loading="lazy"></a>
      <div class="info">
        <div class="t">${esc(v.title)}</div>
        <div class="meta">${esc(v.channel)}${v.was_live ? " &middot; past live stream" : ""}${v.duration ? " &middot; " + fmtDur(v.duration) : ""}${v.age_hours != null ? " &middot; " + fmtAge(v.age_hours) : ""}</div>
        <div class="stats">
          ${v.views_per_hour != null ? `<span class="tag hot">${fmtCount(v.views_per_hour)} views/hour</span>` : ""}
          ${v.vs_normal ? `<span class="tag ${v.vs_normal >= 2 ? "big" : ""}">${v.vs_normal}x their normal</span>` : ""}
          <span class="tag">${fmtCount(v.views)} views</span>
          ${permTag(v)}
        </div>
        <div class="actions">
          <a class="btn ghost" href="${esc(v.url)}" target="_blank" rel="noopener">Watch</a>
          <button class="ghost" data-dl="${esc(v.id)}">Download</button>
          <button data-dlclip="${esc(v.id)}">Download + make clips</button>
        </div>
      </div>
    </div>`).join("") : '<div class="msg">Nothing found in that time - try more days or other streamers.</div>';
  const byId = Object.fromEntries(result.videos.map((v) => [v.id, v]));
  $("vids").querySelectorAll("[data-dl]").forEach((b) => (b.onclick = () => startDownload(byId[b.dataset.dl].url, byId[b.dataset.dl].title, false, b)));
  $("vids").querySelectorAll("[data-dlclip]").forEach((b) => (b.onclick = () => {
    const v = byId[b.dataset.dlclip], pr = perms[v.perm_key];
    if (pr && pr.verdict === "not_allowed" && !confirm(`${v.channel} says not to reupload its videos:\n"${(pr.evidence || [])[0] || pr.summary}"\n\nClipping it can get your channel copyright strikes. Download and clip anyway?`)) return;
    startDownload(v.url, v.title, true, b);
  }));
  $("vids").querySelectorAll("[data-perm]").forEach((b) => (b.onclick = () => { b.disabled = true; b.innerText = "Checking..."; checkPerms([b.dataset.perm]); }));
}

async function pollTrends() {
  try { trendData = await api("/api/trends"); } catch (e) { return; }
  renderTrends();
  const busy = trendData.status === "running" || trendData.summary_status === "running";
  clearTimeout(trendTimer);
  if (busy) trendTimer = setTimeout(pollTrends, 1200);
}

async function trendAction(url, body) {
  try {
    await api(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  } catch (e) { $("trendMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; return; }
  pollTrends();
}

$("scanBtn").onclick = async () => {
  try {
    await api("/api/streamers", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ names: $("streamers").value, kind: listKind() }) });
  } catch (e) {}
  trendAction("/api/trends/scan", { days: +$("days").value, include_streams: $("incStreams").checked, kind: listKind() });
};
$("searchBtn").onclick = () => trendAction("/api/trends/search", { query: $("searchInput").value, period: $("period").value, episodes_only: $("episodesOnly").checked });
$("searchInput").onkeydown = (e) => { if (e.key === "Enter") $("searchBtn").click(); };
$("sortBy").onchange = renderTrends;
$("askAi").onclick = () => trendAction("/api/trends/summary", { host: $("host").value, model: $("model").value });

async function startDownload(url, title, thenClip, button) {
  saveSettings();
  try {
    await api("/api/downloads", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, title, quality: $("quality").value, then_clip: thenClip, settings: clipSettings(), cookies: $("dlCookies").value }) });
    if (button) { button.innerText = thenClip ? "Added - see downloads above" : "Added to downloads"; button.disabled = true; }
    $("linkMsg").innerText = "";
  } catch (e) {
    if (button) alert(e.message); else $("linkMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`;
  }
  pollDownloads();
  if (button) $("downloads").scrollIntoView({ behavior: "smooth", block: "center" });
}
$("linkDl").onclick = () => startDownload($("linkInput").value, "", false);
$("linkDlClip").onclick = () => startDownload($("linkInput").value, "", true);

async function pollDownloads() {
  let data;
  try { data = await api("/api/downloads"); } catch (e) { return; }
  $("downloads").innerHTML = data.downloads.map((d) => {
    const active = d.status === "queued" || d.status === "downloading";
    return `<div class="dl">
      <div class="row" style="justify-content:space-between">
        <b style="word-break:break-all">${esc(d.title)}</b>
        <span class="row">
          ${active ? `<button class="ghost" data-cancel="${d.id}" style="padding:5px 10px">Cancel</button>` : ""}
          ${d.status === "done" && d.clip_run ? `<button data-openrun="${esc(d.clip_run)}" style="padding:5px 10px">See the clips</button>` : ""}
          ${d.status === "done" && !d.auto_clip ? `<button data-useit="${esc(d.file)}" style="padding:5px 10px">Make clips from it</button>` : ""}
        </span>
      </div>
      ${active ? `<div class="bar"><div style="width:${d.percent}%"></div></div>` : ""}
      <div class="msg">${d.status === "error" ? `<span class="error">${esc(d.error)}</span>` : esc(d.message)}</div>
    </div>`;
  }).join("");
  $("downloads").querySelectorAll("[data-cancel]").forEach((b) => (b.onclick = () => api(`/api/downloads/${b.dataset.cancel}/cancel`, { method: "POST" }).then(pollDownloads)));
  $("downloads").querySelectorAll("[data-openrun]").forEach((b) => (b.onclick = () => openRun(b.dataset.openrun)));
  $("downloads").querySelectorAll("[data-useit]").forEach((b) => (b.onclick = async () => {
    await loadInputs(b.dataset.useit); $("pathInput").value = ""; showTab("clips"); window.scrollTo({ top: 0, behavior: "smooth" });
  }));
  let newFile = false;
  for (const d of data.downloads) if (d.status === "done" && !knownDone.has(d.id)) { knownDone.add(d.id); newFile = true; }
  if (newFile) { loadInputs(); loadRuns(); }
  clearTimeout(dlTimer);
  const waiting = data.downloads.some((d) => d.status === "queued" || d.status === "downloading" || (d.auto_clip && d.status === "done" && !d.clip_run && !/couldn't start/.test(d.message)));
  if (waiting) dlTimer = setTimeout(pollDownloads, 1500);
}

// ---------- Clipping permission ----------
let perms = {}, permTimer = null;
const PERM_LABEL = { allowed: ["big", "Clipping allowed"], not_allowed: ["no", "Says no reuploads"], unclear: ["maybe", "Clipping: unclear"], error: ["maybe", "Couldn't check"] };
function permTag(v) {
  const p = perms[v.perm_key];
  if (p) return `<span class="tag ${PERM_LABEL[p.verdict][0]}" title="${esc(p.summary)}">${PERM_LABEL[p.verdict][1]}</span>`;
  return v.channel_ref ? `<button class="ghost" data-perm="${esc(v.channel_ref)}" style="padding:2px 8px;font-size:12px">Can I clip this?</button>` : "";
}
function renderPerms(st) {
  perms = st.results || {};
  const busy = st.status === "running";
  $("permBtn").disabled = busy;
  $("permMsg").innerHTML = busy ? esc(st.message) : st.status === "error" ? `<span class="error">${esc(st.error)}</span>` : "";
  const items = Object.values(perms).sort((a, b) => (a.channel || a.name).localeCompare(b.channel || b.name));
  $("permPanel").classList.toggle("hide", !items.length && !busy);
  $("permList").innerHTML = items.map((p) => `<div class="perm">
      <span class="tag ${PERM_LABEL[p.verdict][0]}">${PERM_LABEL[p.verdict][1]}</span>
      <b style="margin-left:6px">${esc(p.channel || p.name)}</b> <span class="msg">&middot; ${esc(p.checked_on || "")}${p.by ? " &middot; " + esc(p.by) : ""}</span>
      <div style="margin-top:4px">${esc(p.summary)}</div>
      ${(p.evidence || []).map((q) => `<q>${esc(q)}</q>`).join("")}
      ${(p.conditions || []).length ? `<div class="msg">Their rules: ${p.conditions.map(esc).join("; ")}</div>` : ""}
      ${p.join_link ? `<div><a href="${esc(p.join_link)}" target="_blank" rel="noopener" style="color:var(--accent)">Join their clipping program &rarr;</a></div>` : ""}
    </div>`).join("");
  if (trendData) renderTrends();
}
async function pollPerms() {
  let st;
  try { st = await api("/api/permissions"); } catch (e) { return; }
  renderPerms(st);
  clearTimeout(permTimer);
  if (st.status === "running") permTimer = setTimeout(pollPerms, 1500);
}
async function checkPerms(names, force) {
  try {
    await api("/api/permissions/check", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ names, force: !!force, host: $("host").value, model: $("model").value }) });
  } catch (e) { $("permMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  $("permPanel").classList.remove("hide");
  pollPerms();
}
$("permBtn").onclick = async () => {
  const names = $("streamers").value.split("\n").map((x) => x.trim()).filter(Boolean);
  if (!names.length) return;
  try { await api("/api/streamers", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ names: $("streamers").value, kind: listKind() }) }); } catch (e) {}
  checkPerms(names);
  $("permPanel").scrollIntoView({ behavior: "smooth", block: "start" });
};

// ---------- YouTube rules ----------
const VERDICT_TEXT = { green: "Looks ad-friendly", yellow: "Risk of limited ads", red: "Risk of no ads, removal or a strike" };
function policyBadge(p) {
  if (!p) return "";
  return `<div class="verdict ${p.verdict}"><b>${VERDICT_TEXT[p.verdict]}</b>${(p.notes || []).map((n) => esc(n)).join("<br>")}</div>`;
}
function issueHtml(i) {
  return `<div class="issue ${esc(i.severity)}"><b>${esc(i.rule)}</b>${i.where ? " &middot; " + esc(i.where) : ""}${i.quote ? ` &middot; "<i>${esc(i.quote)}</i>"` : ""}
    <div>${esc(i.why)}</div>${i.fix ? `<div class="msg">Fix: ${esc(i.fix)}</div>` : ""}</div>`;
}
function policyBody() { return { title: $("pTitle").value, description: $("pDesc").value, text: $("pText").value, host: $("host").value, model: $("model").value }; }
let lastIssues = [];
async function runPolicyCheck(quickOnly) {
  $("pMsg").innerText = quickOnly ? "" : "The AI is reading it...";
  try {
    if (quickOnly) {
      const r = await api("/api/policy/scan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(policyBody()) });
      lastIssues = r.findings;
      $("pResult").innerHTML = `<div class="verdict ${r.verdict}"><b>${VERDICT_TEXT[r.verdict]} (instant check)</b></div>` +
        (r.findings.length ? r.findings.map(issueHtml).join("") : '<div class="msg">Nothing found by the instant check. For a full check, click AI review.</div>');
      return;
    }
    const r = await api("/api/policy/review", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(policyBody()) });
    const aiPart = r.ai.ok
      ? `<div class="msg" style="margin:8px 0">${esc(r.ai.summary)} <i>(checked by ${esc(r.ai.by)})</i></div>` + r.ai.issues.map(issueHtml).join("")
      : `<div class="warn">No AI could review it (${esc(r.ai.error)}) - only the instant check below.</div>`;
    lastIssues = [...r.scan.findings, ...(r.ai.ok ? r.ai.issues : [])];
    $("pResult").innerHTML = `<div class="verdict ${r.verdict}"><b>${VERDICT_TEXT[r.verdict]}</b></div>` + aiPart +
      (r.scan.findings.length ? `<div class="msg" style="margin-top:10px">Instant check:</div>` + r.scan.findings.map(issueHtml).join("") : "");
    $("pMsg").innerText = "";
  } catch (e) { $("pMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
}
$("pScan").onclick = () => runPolicyCheck(true);
$("pReview").onclick = () => runPolicyCheck(false);
$("pFix").onclick = async () => {
  $("pMsg").innerText = "The AI is rewriting it...";
  try {
    const r = await api("/api/policy/fix", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...policyBody(), issues: lastIssues }) });
    if (!r.ok) { $("pMsg").innerHTML = `<span class="error">No AI could rewrite it (${esc(r.error)}).</span>`; return; }
    if (r.title) $("pTitle").value = r.title;
    if (r.description) $("pDesc").value = r.description;
    if (r.script) $("pText").value = r.script;
    $("pMsg").innerText = "";
    $("pResult").innerHTML = `<div class="verdict ${r.check.verdict}"><b>Rewritten by ${esc(r.by)} - now: ${VERDICT_TEXT[r.check.verdict]}</b>${r.changes.map((c) => "&bull; " + esc(c)).join("<br>")}</div>
      ${r.check.findings.map(issueHtml).join("")}<div class="msg">The boxes above now hold the safe version - click AI review to double-check.</div>`;
  } catch (e) { $("pMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
};
$("yCheck").onclick = async () => {
  const r = await api("/api/policy/ypp", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subs: +$("ySubs").value, hours: +$("yHours").value, shorts: +$("yShorts").value, uploads: +$("yUploads").value }) });
  $("yResult").innerHTML = r.tiers.map((t) => `<div class="verdict ${t.met ? "green" : "yellow"}" style="margin-bottom:8px">
      <b>${t.met ? "&#10003;" : "&#10007;"} ${esc(t.name)}</b>${esc(t.unlocks)}<br><span style="opacity:.8">Needs: ${esc(t.needs)}</span>
      ${t.missing.length ? "<br>Still missing: " + t.missing.map(esc).join("; ") : "<br>You qualify - apply in YouTube Studio &rarr; Earn."}</div>`).join("") +
    `<div class="warn">${esc(r.note_2027)}</div><div class="msg" style="margin-top:6px">Also required: ${r.general.map(esc).join(" &middot; ")}</div>`;
};
let rulesBook = null;
async function loadRules() {
  rulesBook = await api("/api/rules");
  $("rulesAsOf").innerText = `Summary as of ${rulesBook.as_of}. ${rulesBook.note}`;
  $("qList").innerHTML = rulesBook.questions.map(([id, q]) => `<label class="check"><input type="checkbox" data-q="${esc(id)}"> ${esc(q)}</label>`).join("");
  $("rulesList").innerHTML = rulesBook.rules.map((r) => `<div class="rule">
      <h3>${esc(r.title)}</h3><div class="area">${esc(r.area)}</div>
      <div>${esc(r.summary)}</div>
      <div class="msg" style="margin-top:4px"><b>What happens:</b> ${esc(r.consequence)}</div>
      <ul>${r.safe.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
      <div class="msg">Sources: ${r.sources.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener" style="color:var(--dim)">${esc(u.replace(/^https?:\/\/(www\.)?/, "").slice(0, 45))}</a>`).join(" &middot; ")}</div>
    </div>`).join("");
}
$("qCheck").onclick = async () => {
  const answers = {};
  document.querySelectorAll("[data-q]").forEach((c) => (answers[c.dataset.q] = c.checked));
  const r = await api("/api/policy/channel", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ answers }) });
  $("qResult").innerHTML = r.risks.map((x) => `<div class="verdict ${x.level}" style="margin-bottom:8px"><b>${esc(x.rule)}</b>${esc(x.text)}</div>`).join("");
};
$("updBtn").onclick = async () => {
  $("updResult").innerHTML = '<div class="msg">Reading YouTube\'s official policy pages...</div>';
  try {
    const r = await api("/api/policy/updates", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ host: $("host").value, model: $("model").value }) });
    const icon = { same: "&#10003; no change", changed: "&#9888; CHANGED", saved: "saved", error: "&#10007; couldn't load" };
    $("updResult").innerHTML = (r.summary ? `<div class="verdict yellow" style="margin-bottom:10px"><b>What changed (explained by ${esc(r.summary.by)})</b>${r.summary.points.map((x) => "&bull; " + esc(x)).join("<br>")}</div>` : "") +
      r.pages.map((pg) => `<div class="issue ${pg.status === "changed" ? "yellow" : pg.status === "error" ? "red" : "info"}">
        <b>${icon[pg.status]}</b> &middot; <a href="${esc(pg.url)}" target="_blank" rel="noopener" style="color:var(--accent)">${esc(pg.name)}</a>
        <div class="msg" style="white-space:pre-wrap">${esc(pg.detail).slice(0, 1500)}</div></div>`).join("");
  } catch (e) { $("updResult").innerHTML = `<div class="error">${esc(e.message)}</div>`; }
};

// ---------- Phone alerts ----------
let alData = null;
async function loadAlerts() { try { alData = await api("/api/alerts"); renderAlerts(); } catch (e) {} }
function renderAlerts() {
  const d = alData; if (!d) return;
  $("alOn").checked = d.enabled; $("alTopic").innerText = d.topic;
  $("alKinds").innerHTML = Object.entries(d.kinds).map(([k, label]) => `<label class="check" style="margin:2px 0"><input type="checkbox" data-alk="${k}" ${d.on[k] ? "checked" : ""}> ${esc(label)}</label>`).join("");
  $("alKinds").querySelectorAll("[data-alk]").forEach((c) => (c.onchange = () => saveAlerts({ on: { [c.dataset.alk]: c.checked } })));
  if (document.activeElement !== $("alViral")) $("alViral").value = d.viral_gain;
  if (document.activeElement !== $("alVph")) $("alVph").value = d.streamer_vph;
  $("alMsg").innerHTML = d.last_error ? `<span class="error">Last alert failed: ${esc(d.last_error)}</span>` : d.scanning ? "Checking streamers..." : d.last_sent ? `Last alert sent ${esc(d.last_sent)}` : "";
}
async function saveAlerts(body) { try { alData = await postJson("/api/alerts", body); renderAlerts(); } catch (e) { $("alMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; } }
$("alOn").onchange = () => saveAlerts({ enabled: $("alOn").checked });
$("alViral").onchange = () => saveAlerts({ viral_gain: +$("alViral").value });
$("alVph").onchange = () => saveAlerts({ streamer_vph: +$("alVph").value });
$("alCopy").onclick = async () => { try { await navigator.clipboard.writeText(alData.topic); $("alCopy").innerText = "Copied"; } catch (e) { $("alCopy").innerText = "Can't copy"; } setTimeout(() => ($("alCopy").innerText = "Copy"), 1500); };
$("alNew").onclick = () => { if (confirm("Make a new name? You'll have to subscribe to the new one on your phone.")) saveAlerts({ new_topic: true }); };
$("alTest").onclick = async () => {
  $("alTest").disabled = true;
  try { await postJson("/api/alerts/test"); $("alMsg").innerHTML = '<span style="color:var(--ok)">Sent - check your phone.</span>'; }
  catch (e) { $("alMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  finally { $("alTest").disabled = false; }
};
$("alScan").onclick = async () => { await postJson("/api/alerts/scan"); $("alMsg").innerText = "Checking your streamers - any that are blowing up will be sent to your phone."; setTimeout(loadAlerts, 15000); };

// ---------- Campaigns ----------
let campData = [];
async function loadCampaigns() { try { campData = (await api("/api/campaigns")).campaigns; renderCampaigns(); } catch (e) {} }
const VERDICT_CLS = { Good: "big", OK: "maybe", Skip: "no" };
function renderCampaigns() {
  if (!campData.length) { $("campList").innerHTML = '<div class="panel msg">No campaigns yet - paste one above.</div>'; return; }
  $("campList").innerHTML = campData.map((c, i) => `<div class="panel">
    <div class="row" style="justify-content:space-between"><h2 style="margin:0">${esc(c.name)}</h2><span class="tag ${VERDICT_CLS[c.verdict] || ""}" style="font-size:14px">${esc(c.verdict)}</span></div>
    <div class="row" style="margin-top:6px">${Object.entries(c.cpm).map(([p, v]) => `<span class="tag">${esc(p)}: $${v.toFixed(2)} / 1K</span>`).join("")}
      ${c.budget_left != null ? `<span class="tag">$${Math.round(c.budget_left).toLocaleString()} left</span>` : ""}${c.min_payout != null ? `<span class="tag">min payout $${c.min_payout}</span>` : ""}</div>
    <ul class="msg" style="margin:8px 0 0;padding-left:20px;line-height:1.6">${c.reasons.map((r) => `<li>${esc(r)}</li>`).join("")}${c.example ? `<li>${esc(c.example)}</li>` : ""}</ul>
    <div class="grid" style="margin-top:10px">
      <div><div class="msg">Clips must mention</div><b>${esc(c.must.join(", ") || "-")}</b></div>
      <div><div class="msg">Never mention</div><b>${esc(c.ban.join(", ") || "-")}</b></div>
      <div><div class="msg">Clips must be about</div><b>${esc(c.focus.join(", ") || "-")}</b></div>
      <div><div class="msg">Hashtags / tags</div><b>${esc([...c.hashtags.map((h) => "#" + h), ...c.tag_accounts.map((a) => "@" + a)].join(" ") || "-")}</b></div>
    </div>
    ${c.sources.length ? `<div style="margin-top:8px"><span class="msg">Video to clip:</span> ${c.sources.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener" style="color:var(--accent)">${esc(u)}</a>`).join(" · ")}</div>` : ""}
    ${c.files.length ? `<div style="margin-top:4px"><span class="msg">${c.watermark ? "Logo / files to download:" : "Files:"}</span> ${c.files.map((u) => `<a href="${esc(u)}" target="_blank" rel="noopener" style="color:var(--accent)">open</a>`).join(" · ")}</div>` : ""}
    ${c.watch_out.length ? `<div class="error" style="margin-top:8px">${c.watch_out.map(esc).join("<br>")}</div>` : ""}
    <details style="margin-top:8px"><summary class="msg" style="cursor:pointer">All the rules (${c.checklist.length}) - read before posting</summary>
      <ul style="margin:6px 0 0;padding-left:20px;line-height:1.7;font-size:14px">${c.checklist.map((r) => `<li>${esc(r)}</li>`).join("")}</ul></details>
    <div class="row" style="margin-top:10px"><button data-cuse="${i}">Use for my next clips</button><button class="ghost" data-crem="${esc(c.id)}">Remove</button>
      <span class="msg">Read by ${esc(c.read_by)} · added ${esc(c.added)}</span></div>
  </div>`).join("");
  $("campList").querySelectorAll("[data-cuse]").forEach((b) => (b.onclick = () => useCampaign(campData[+b.dataset.cuse])));
  $("campList").querySelectorAll("[data-crem]").forEach((b) => (b.onclick = async () => { campData = (await postJson(`/api/campaigns/${b.dataset.crem}/remove`)).campaigns; renderCampaigns(); }));
}
function useCampaign(c) {
  if (c.kind && $("kind").value !== c.kind) { $("kind").value = c.kind; applyKind(); }
  $("campOn").checked = true; $("cMust").value = c.must.join(", "); $("cBan").value = c.ban.join(", ");
  $("cFocus").value = c.focus.join(", "); $("cTags").value = c.hashtags.map((h) => "#" + h).join(" ");
  // a channel page (kick.com/preme) isn't one video - only a real video link goes into the downloader
  const isVideo = (u) => /kick\.com\/[^/]+\/videos\/|twitch\.tv\/videos\/|youtube\.com\/(watch|live\/)|youtu\.be\//i.test(u);
  const video = c.sources.find(isVideo), channel = c.sources.find((u) => !isVideo(u));
  if (video) $("linkInput").value = video;
  saveSettings();
  $("campFrom").innerHTML = `Rules from <b>${esc(c.name)}</b>.` + (c.watermark ? ` <span class="error">This campaign needs its logo:</span> ${c.files.length ? `<a href="${esc(c.files[0])}" target="_blank" rel="noopener" style="color:var(--accent)">open the file</a>, download it, then` : ""} add it with <b>Add a logo</b> below.` : "")
    + (video ? ` The video link is already in <b>Find viral videos</b> → <b>Download a video from a link</b>.`
      : channel ? ` Open <a href="${esc(channel)}" target="_blank" rel="noopener" style="color:var(--accent)">${esc(channel)}</a>, click the stream under <b>Videos</b>, copy its link and paste it in <b>Find viral videos</b> → <b>Download a video from a link</b>.` : "");
  showTab("clips"); $("campBox").open = true; $("campBox").scrollIntoView({ behavior: "smooth", block: "center" });
}
$("campRead").onclick = async () => {
  const text = $("campText").value.trim();
  if (!text) { $("campMsg").innerHTML = '<span class="error">Paste the campaign page first.</span>'; return; }
  $("campRead").disabled = true; $("campMsg").innerText = $("campAi").checked ? "Reading (the AI takes a few seconds)..." : "Reading...";
  try {
    const r = await postJson("/api/campaigns", { text, use_ai: $("campAi").checked, host: $("host").value, model: $("model").value });
    campData = r.campaigns; renderCampaigns(); $("campText").value = "";
    $("campMsg").innerHTML = `<span style="color:var(--ok)">Read: ${esc(r.added.name)} - ${esc(r.added.verdict)}</span>`;
  } catch (e) { $("campMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  finally { $("campRead").disabled = false; }
};
$("tabBtnCamp").addEventListener("click", () => loadCampaigns());

// ---------- Calendar / goals ----------
let calData = null, calSel = null;
const initials = (name) => name.split(/\s+/).map((w) => w[0]).join("").slice(0, 3).toUpperCase();
async function loadCal() { try { calData = await api("/api/calendar"); renderCal(); } catch (e) {} }
function renderCal() {
  const d = calData; if (!d) return;
  if (document.activeElement !== $("calTarget")) $("calTarget").value = d.goal.target;
  $("calPeriod").value = d.goal.period;
  $("calStreak").innerText = d.goal.period === "day" ? `Streak: ${d.streak} day${d.streak === 1 ? "" : "s"}` : "";
  $("calStreak").classList.toggle("hide", d.goal.period !== "day");
  $("calLabel").innerText = d.label;
  $("calAllDone").innerHTML = d.all_done ? '<span class="tag big" style="font-size:14px">All done - closed &#10003;</span>' : "";
  $("calNow").innerHTML = d.current.map((c) => {
    const pct = Math.min(100, Math.round(100 * c.posted / c.target));
    return `<div class="calrow ${c.done ? "done" : ""}"><div><b>${esc(c.name)}</b><div class="msg" style="font-size:11px">${c.auto ? "counted from YouTube" : "counted from Publish + your +1"}</div></div>
      <div><div class="calbar"><div style="width:${pct}%;background:${c.done ? "var(--ok)" : chColor(c.id)}"></div></div>
        <div class="msg" style="font-size:12px;margin-top:3px">${c.posted} of ${c.target}${c.done ? " - goal reached, closed &#10003;" : ` - ${c.target - c.posted} to go`}${c.planned ? ` · ${c.planned} more scheduled` : ""}</div></div>
      <div class="row" style="gap:4px">${d.goal.period === "day" ? `<button class="ghost" data-cadj="-1" data-cid="${esc(c.id)}" style="padding:4px 10px">-1</button><button class="ghost" data-cadj="1" data-cid="${esc(c.id)}" style="padding:4px 10px">+1</button>` : ""}</div></div>`;
  }).join("") || '<div class="msg">Add your channels in My channels first.</div>';
  $("calNow").querySelectorAll("[data-cadj]").forEach((b) => (b.onclick = () => calAdjust(d.days.find((x) => x.today).date, b.dataset.cid, +b.dataset.cadj)));
  const target = (cid) => d.goal.per_channel[cid] || d.goal.target;
  const names = Object.fromEntries(d.channels.map((c) => [c.id, c.name]));
  $("calGrid").innerHTML = '<div class="calgrid">' + ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((w) => `<div class="h">${w}</div>`).join("") +
    d.days.map((day) => {
      const cls = ["calcell", day.today ? "today" : "", day.closed ? "closed" : "", day.missed ? "missed" : "", day.future || day.before ? "future" : ""].join(" ");
      const lines = d.channels.map((c) => {
        const x = day.channels[c.id]; const met = x.posted >= target(c.id);
        const col = met ? "var(--ok)" : day.future || day.before ? "var(--dim)" : day.today ? "var(--text)" : "#ff8a8a";
        return `<div class="c" title="${esc(c.name)}: ${x.posted} posted"><i style="background:${chColor(c.id)}"></i><span style="color:${col}"><span class="ini">${esc(initials(c.name))} </span><b>${x.posted}</b><span class="tg">${d.goal.period === "day" ? "/" + target(c.id) : ""}</span></span>${x.planned ? `<span class="msg tg">+${x.planned}</span>` : ""}</div>`;
      }).join("");
      return `<div class="${cls}" data-cday="${day.date}"><div class="d"><span>${+day.date.slice(8)}</span>${day.closed ? '<span style="color:var(--ok)">&#10003;</span>' : ""}</div>${lines}</div>`;
    }).join("") + "</div>";
  $("calGrid").querySelectorAll("[data-cday]").forEach((el) => (el.onclick = () => { calSel = el.dataset.cday; renderCalDay(); }));
  renderCalDay();
  $("calFinishedBox").classList.toggle("hide", !d.finished.length);
  $("calFinished").innerHTML = d.finished.map((f) => `<div class="librow"><div class="info"><b>${f.target} videos per channel</b> &#10003; finished ${esc(f.finished)}<br><span class="msg">started ${esc(f.start)} · ${Object.entries(f.posted).map(([n, v]) => `${esc(n)}: ${v}`).join(" · ")}</span></div></div>`).join("");
}
function renderCalDay() {
  const d = calData; if (!d || !calSel) { $("calDay").innerHTML = '<div class="msg">Click a day to see it or fix its counts.</div>'; return; }
  const day = d.days.find((x) => x.date === calSel); if (!day) return;
  const nice = new Date(calSel + "T12:00").toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
  $("calDay").innerHTML = `<b>${esc(nice)}</b>${day.closed ? ' <span class="tag big">closed &#10003;</span>' : ""}` + d.channels.map((c) => {
    const x = day.channels[c.id];
    return `<div class="conn"><span class="tag" style="background:${chColor(c.id)};color:#fff">${esc(c.name)}</span><span>${x.posted} posted${x.planned ? `, ${x.planned} scheduled` : ""}</span>
      <button class="ghost" data-dadj="-1" data-cid="${esc(c.id)}" style="padding:3px 9px">-1</button><button class="ghost" data-dadj="1" data-cid="${esc(c.id)}" style="padding:3px 9px">+1</button></div>`;
  }).join("");
  $("calDay").querySelectorAll("[data-dadj]").forEach((b) => (b.onclick = () => calAdjust(calSel, b.dataset.cid, +b.dataset.dadj)));
}
async function calAdjust(date, cid, delta) { try { calData = await postJson("/api/calendar/adjust", { date, cid, delta }); renderCal(); } catch (e) { $("calMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; } }
async function calGoal(body) { try { calData = await postJson("/api/calendar/goal", body); renderCal(); } catch (e) { $("calMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; } }
$("calTarget").onchange = () => calGoal({ target: +$("calTarget").value });
$("calPeriod").onchange = () => calGoal({ period: $("calPeriod").value });
$("calRefresh").onclick = async () => {
  $("calMsg").innerText = "Checking your channels on YouTube...";
  try { await api("/api/stats/refresh", { method: "POST" }); } catch (e) {}
  setTimeout(async () => { await loadCal(); $("calMsg").innerText = `Updated ${calData ? calData.updated : ""}.`; }, 6000);
};
$("tabBtnCal").addEventListener("click", () => loadCal());

// ---------- My videos ----------
let libData = null;
const libUrl = (path, dl) => "/api/library/file?p=" + encodeURIComponent(path) + (dl ? "&dl=1" : "");
async function loadLib() {
  const lk = store.get("cf_libKind"), radio = lk && document.querySelector(`input[name=libKind][value=${lk}]`);
  if (radio) radio.checked = true;
  try { libData = await api("/api/library"); } catch (e) { $("libList").innerHTML = `<div class="panel error">${esc(e.message)}</div>`; return; }
  renderLib();
}
function playLib(title, src) {
  $("libPlayerTitle").innerText = title; $("libVideo").src = src; $("libPlayer").classList.remove("hide"); $("libVideo").play().catch(() => {});
}
$("libPlayerClose").onclick = () => { $("libVideo").pause(); $("libVideo").removeAttribute("src"); $("libVideo").load(); $("libPlayer").classList.add("hide"); };
$("libPlayer").onclick = (e) => { if (e.target === $("libPlayer")) $("libPlayerClose").onclick(); };
function renderLib() {
  const d = libData; if (!d) return;
  const q = $("libSearch").value.trim().toLowerCase();
  const kind = (document.querySelector("input[name=libKind]:checked") || {}).value || "all";
  const hit = (...xs) => !q || xs.some((x) => String(x || "").toLowerCase().includes(q));
  let html = "";
  if (kind === "all" || kind === "clips") {
    const runs = d.runs.map((r) => ({ ...r, clips: r.clips.filter((c) => hit(c.title, r.video)) })).filter((r) => r.clips.length);
    html += `<div class="panel"><h2>Clips I made <span class="msg">(${runs.reduce((a, r) => a + r.clips.length, 0)})</span></h2>` +
      (runs.length ? runs.map((r) => `<div style="margin-top:14px"><div class="row" style="justify-content:space-between"><div style="min-width:0"><b>${esc(r.video)}</b> <span class="msg">${esc(r.created || "")} · ${r.clips.length} clips</span></div>
          <div class="row"><button class="ghost" data-lrun="${esc(r.id)}" style="padding:5px 10px;font-size:12px">Open</button><a class="btn ghost" href="/api/runs/${encodeURIComponent(r.id)}/zip" style="padding:5px 10px;font-size:12px">Download all (zip)</a><button class="ghost" data-lfolder="${esc(r.id)}" style="padding:5px 10px;font-size:12px">Show folder</button></div></div>
          <div class="libgrid">${r.clips.map((c) => `<div class="libcard"><div class="thumb" data-lplay="${esc(c.url)}" data-ltitle="${esc(c.title)}" style="${c.poster ? `background-image:url('${esc(c.poster)}')` : ""}" title="Play"></div>
            <div class="body"><div class="t">${c.n}. ${esc(c.title)}</div>${c.queued ? '<span class="tag big" style="align-self:flex-start">In the schedule</span>' : ""}
            <div class="acts"><button class="ghost" data-lplay="${esc(c.url)}" data-ltitle="${esc(c.title)}">Play</button><a class="btn ghost" href="${esc(c.url)}?dl=1">Download</a></div></div></div>`).join("")}</div></div>`).join("")
        : '<div class="msg">No clips yet - make some in the Make clips tab.</div>') + "</div>";
  }
  if (kind === "all" || kind === "downloaded") {
    const files = d.downloaded.filter((f) => hit(f.title, f.name, f.channel));
    html += `<div class="panel"><h2>Downloaded videos <span class="msg">(${files.length})</span></h2>` +
      (files.length ? files.map((f) => `<div class="librow"><div class="info"><b>${esc(f.title)}</b><br><span class="msg">${esc(f.channel ? f.channel + " · " : "")}${f.size_mb} MB · ${esc(f.date)}</span>${f.url ? ` · <a href="${esc(f.url)}" target="_blank" rel="noopener" style="color:var(--accent);font-size:13px">original</a>` : ""}</div>
          <button class="ghost" data-lplay="${esc(libUrl(f.path))}" data-ltitle="${esc(f.title)}" style="padding:5px 10px;font-size:12px">Play</button>
          <button data-lmake="${esc(f.name)}" style="padding:5px 10px;font-size:12px">Make clips</button>
          <button class="ghost" data-lreveal="${esc(f.path)}" style="padding:5px 10px;font-size:12px">Show file</button></div>`).join("")
        : '<div class="msg">No downloaded videos yet - find and download some in the Find viral videos tab.</div>') + "</div>";
  }
  if (kind === "all" || kind === "wayne") {
    const vids = d.wayne.filter((w) => hit(w.title, w.source));
    html += `<div class="panel"><h2>Wayne Factory videos <span class="msg">(${vids.length})</span></h2>` +
      (vids.length ? vids.map((w) => `<div class="librow"><div class="info"><b>${esc(w.title)}</b><br><span class="msg">${w.kind === "short" ? "Short" : "Full video"} · ${esc(w.source)}</span>${w.queued ? ' <span class="tag big">In the schedule</span>' : ""}</div>
          <button class="ghost" data-lplay="${esc(libUrl(w.file))}" data-ltitle="${esc(w.title)}" style="padding:5px 10px;font-size:12px">Play</button>
          <a class="btn ghost" href="${esc(libUrl(w.file, true))}" style="padding:5px 10px;font-size:12px">Download</a>
          <button class="ghost" data-lreveal="${esc(w.file)}" style="padding:5px 10px;font-size:12px">Show file</button></div>`).join("")
        : '<div class="msg">No finished Wayne Factory videos found.</div>') + "</div>";
  }
  $("libList").innerHTML = html;
  const L = $("libList");
  L.querySelectorAll("[data-lplay]").forEach((b) => (b.onclick = () => playLib(b.dataset.ltitle, b.dataset.lplay)));
  L.querySelectorAll("[data-lrun]").forEach((b) => (b.onclick = () => openRun(b.dataset.lrun)));
  L.querySelectorAll("[data-lfolder]").forEach((b) => (b.onclick = async () => { try { await api(`/api/runs/${encodeURIComponent(b.dataset.lfolder)}/open-folder`, { method: "POST" }); b.innerText = "Opened"; } catch (e) { b.innerText = e.message.slice(0, 50); } }));
  L.querySelectorAll("[data-lreveal]").forEach((b) => (b.onclick = async () => { try { await postJson("/api/library/reveal", { p: b.dataset.lreveal }); b.innerText = "Opened"; } catch (e) { b.innerText = e.message.slice(0, 50); } }));
  L.querySelectorAll("[data-lmake]").forEach((b) => (b.onclick = async () => { showTab("clips"); await loadInputs(b.dataset.lmake); $("inputSel").scrollIntoView({ behavior: "smooth", block: "center" }); }));
}
$("libSearch").oninput = () => renderLib();
document.querySelectorAll("input[name=libKind]").forEach((r) => (r.onchange = () => { store.set("cf_libKind", r.value); renderLib(); }));
$("libRefresh").onclick = () => loadLib();
$("tabBtnLib").addEventListener("click", () => loadLib());

// ---------- Publish ----------
let pubData = null, pubTimer = null;
const chColor = (cid) => { const list = statsData ? statsData.config.channels : (pubData ? pubData.channels : []); const i = list.findIndex((c) => c.id === cid); return i >= 0 ? CH_COLORS[i] : "#555"; };
const postJson = (url, body) => api(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
async function loadPub() {
  try { pubData = await api("/api/publish"); } catch (e) { return; }
  renderPub();
  clearTimeout(pubTimer);
  if (pubData.connecting || pubData.uploading || pubData.queue.some((q) => q.status === "uploading")) pubTimer = setTimeout(loadPub, 2000);
}
async function loadPubSources() {
  if (!pubData) await loadPub();
  let src;
  try { src = await api("/api/publish/sources"); } catch (e) { return; }
  $("addRun").innerHTML = src.runs.length ? src.runs.map((r) => `<option value="${esc(r.id)}">${esc(r.video)} (${r.clips} clips, ${esc(r.created || "")})</option>`).join("") : '<option value="">No clips made yet</option>';
  const fresh = src.wayne.filter((w) => !w.queued);
  window._wayne = fresh;
  const opts = (sel) => pubData.channels.map((c) => `<option value="${esc(c.id)}" ${c.id === sel ? "selected" : ""}>${esc(c.name)}</option>`).join("");
  $("wayneList").innerHTML = fresh.length ? fresh.map((w, i) => `<div class="row" style="padding:6px 0;border-top:1px solid var(--line)">
      <span style="flex:1 1 260px;min-width:0"><b style="color:var(--text)">${esc(w.title)}</b><br><span class="msg">${w.kind === "short" ? "Short" : "Full video"} · ${esc(w.source)}</span></span>
      <select data-wch="${i}" style="width:auto"><option value="">Channel...</option>${opts(w.cid)}</select>
      <button class="ghost" data-wadd="${i}" style="padding:6px 12px">Add</button></div>`).join("") : "No new finished videos found in Wayne Factory's content folders.";
  $("wayneList").querySelectorAll("[data-wadd]").forEach((b) => (b.onclick = () => addWayne([+b.dataset.wadd])));
  $("addAllWayne").disabled = !fresh.length;
}
async function addWayne(idxs) {
  const items = idxs.map((i) => ({ ...window._wayne[i], cid: document.querySelector(`[data-wch="${i}"]`).value }));
  if (items.some((it) => !it.cid)) { $("addMsg").innerHTML = '<span class="error">Pick a channel for each video first.</span>'; return; }
  const r = await postJson("/api/publish/add", { wayne: items });
  $("addMsg").innerText = `Added ${r.added}. Click "Fill the schedule" to give them times.`;
  await loadPub(); loadPubSources();
}
$("addAllWayne").onclick = () => addWayne(window._wayne.map((_, i) => i));
$("addRunBtn").onclick = async () => {
  if (!$("addRun").value) return;
  try {
    const r = await postJson("/api/publish/add", { run_id: $("addRun").value, cid: $("addRunCh").value });
    $("addMsg").innerText = r.added ? `Added ${r.added} clips. Click "Fill the schedule" to give them times.` : "Those clips are already in the schedule.";
  } catch (e) { $("addMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
  loadPub();
};
const STATUS_TXT = (d, it) => ({ waiting: d.approved ? "Waiting to upload" : "To do", uploading: `Uploading ${it.progress || 0}%`,
  uploaded: "Uploaded", scheduled: "Scheduled by you", failed: "Failed" }[it.status] || it.status);
function renderPub() {
  const d = pubData;
  const secretOk = !!d.client_secret;
  $("st1n").className = "n" + (secretOk ? " ok" : ""); $("st1n").innerHTML = secretOk ? "&#10003;" : "1";
  $("st1msg").innerHTML = secretOk ? `Found: <code style="word-break:break-all">${esc(d.client_secret)}</code>` : "Not found yet - follow the steps below.";
  const wanted = d.channels.filter((c) => c.ref), connected = d.channels.filter((c) => c.connected && !c.connected.mismatch);
  const allConn = wanted.length > 0 && wanted.every((c) => c.connected && !c.connected.mismatch);
  $("st2n").className = "n" + (allConn ? " ok" : ""); $("st2n").innerHTML = allConn ? "&#10003;" : "2";
  $("connList").innerHTML = d.channels.map((c) => {
    const k = c.connected;
    const st = d.connecting === c.id ? '<span class="msg">Waiting for the Google login in your browser...</span>'
      : k ? (k.mismatch ? `<span class="error">Logged in as "${esc(k.title)}" (${esc(k.handle)}) - that's not this channel. Connect again and pick ${esc(c.name)}.</span>`
                        : `<span style="color:var(--ok)">&#10003; Connected as ${esc(k.title)} ${esc(k.handle || "")}</span>`)
      : '<span class="msg">Not connected</span>';
    return `<div class="conn"><b>${esc(c.name)}</b>${st}<button class="ghost" data-conn="${esc(c.id)}" style="padding:5px 12px" ${secretOk && !d.connecting ? "" : "disabled"}>${k ? "Reconnect" : "Connect"}</button>${k ? `<button class="ghost" data-disc="${esc(c.id)}" style="padding:5px 12px">Disconnect</button>` : ""}</div>`;
  }).join("");
  $("connErr").innerText = d.connect_error || ""; $("connErr").classList.toggle("hide", !d.connect_error);
  $("connList").querySelectorAll("[data-conn]").forEach((b) => (b.onclick = async () => {
    try { await postJson("/api/publish/connect", { cid: b.dataset.conn }); } catch (e) { $("connErr").innerText = e.message; $("connErr").classList.remove("hide"); }
    loadPub();
  }));
  $("connList").querySelectorAll("[data-disc]").forEach((b) => (b.onclick = async () => { pubData = await postJson("/api/publish/disconnect", { cid: b.dataset.disc }); renderPub(); }));
  $("approvedChk").checked = d.approved;
  $("st3n").className = "n" + (d.approved ? " ok" : ""); $("st3n").innerHTML = d.approved ? "&#10003;" : "3";
  const keep = $("addRunCh").value;
  $("addRunCh").innerHTML = d.channels.map((c) => `<option value="${esc(c.id)}">${esc(c.name)}</option>`).join("");
  $("addRunCh").value = keep || (d.channels.find((c) => c.id === "clips") || d.channels[0] || {}).id || "";
  $("quotaMsg").innerText = d.approved ? `YouTube quota today: ${d.quota.uploads_left} uploads left` : "";
  const ruleTxt = (r) => `${r.kind === "long" ? "full video" : "Short"} ${r.every ? `every ${r.every >= 60 ? r.every / 60 + "h" : r.every + " min"} ${r.from}-${r.to}` : `${r.days.length === 7 ? "daily" : r.days.map((x) => d.weekdays[x]).join("/")} ${r.time}`}`;
  $("slotsMsg").innerHTML = "Weekly plan: " + d.channels.map((c) => `<b>${esc(c.name)}</b> ` + c.slots.map(ruleTxt).join(", ")).join(" · ") + ` · at least ${d.gap >= 60 ? d.gap / 60 + " hour" + (d.gap > 60 ? "s" : "") : d.gap + " minutes"} between posts`;
  $("gapSel").value = String(d.gap);
  const PLAN_TXT = { "1day": "1 a day (12:00)", "3day": "3 a day (9:00, 15:00, 21:00)", "2h": "1 every 2 hours (9:00-23:00)", "1h": "1 every hour (9:00-23:00)" };
  $("planList").innerHTML = d.channels.map((c) => `<div class="conn"><b>${esc(c.name)}</b><span class="msg">Shorts:</span>
    <select data-plan="${esc(c.id)}" style="width:auto">${c.plan ? "" : '<option value="">custom</option>'}${Object.entries(PLAN_TXT).map(([k, v]) => `<option value="${k}" ${k === c.plan ? "selected" : ""}>${v}</option>`).join("")}</select></div>`).join("");
  $("planList").querySelectorAll("[data-plan]").forEach((sel) => (sel.onchange = async () => { pubData = await postJson("/api/publish/timing", { cid: sel.dataset.plan, plan: sel.value }); renderPub(); }));
  renderTracker();
  $("modeBanner").innerHTML = d.approved
    ? '<div class="banner auto">Automatic: each video is uploaded up to 3 days before its time, and YouTube publishes it at that time by itself. Open Clip Factory at least every couple of days so it can upload.</div>'
    : '<div class="banner manual">Until Google approves, post each item yourself: click <b>Show file</b>, upload it in YouTube Studio, paste the title, description and tags with the copy buttons, set <b>Schedule</b> to the time shown, then click <b>Scheduled</b>. Tip: do the whole week in one sitting on Sunday.</div>';
  let html = "", day = null;
  if (!d.queue.length) html = '<div class="msg">Nothing in the schedule yet - add clips or videos above.</div>';
  for (const it of d.queue) {
    const dlabel = it.when ? new Date(it.when).toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }) : "No time yet - click Fill the schedule";
    if (dlabel !== day) { day = dlabel; html += `<div class="qday">${esc(dlabel)}</div>`; }
    const done = it.status === "uploaded" || it.status === "scheduled";
    const ch = d.channels.find((c) => c.id === it.cid) || {};
    const studio = ch.connected ? `https://studio.youtube.com/channel/${encodeURIComponent(ch.connected.id)}/videos/upload` : "https://studio.youtube.com/";
    html += `<div class="qitem" data-q="${esc(it.id)}">
      <div class="time">${it.when ? esc(it.when.slice(11, 16)) : "--:--"}</div>
      <div style="min-width:0">
        <div><span class="tag" style="background:${chColor(it.cid)};color:#fff">${esc(it.channel)}</span> <span class="tag">${it.kind === "long" ? "Full video" : "Short"}</span>
          <span class="tag ${done ? "big" : it.status === "failed" ? "no" : "maybe"}">${esc(STATUS_TXT(d, it))}</span></div>
        <div style="font-weight:700;margin-top:4px">${esc(it.title)}</div>
        <div class="msg" style="font-size:12px">${esc(it.source)}${it.missing ? ' · <span class="error">file missing</span>' : ""}</div>
        ${it.error ? `<div class="${it.status === "failed" ? "error" : "msg"}" style="font-size:12px">${esc(it.error)}</div>` : ""}
        ${it.url ? `<a href="${esc(it.url)}" target="_blank" rel="noopener" style="color:var(--accent);font-size:13px">${esc(it.url)}</a>` : ""}
        <div class="acts">
          <button class="ghost" data-cp="title">Copy title</button><button class="ghost" data-cp="description">Copy description</button><button class="ghost" data-cp="tags">Copy tags</button>
          <button class="ghost" data-act="reveal">Show file</button>
          ${!d.approved && !done ? `<a class="btn ghost" href="${studio}" target="_blank" rel="noopener">Open YouTube Studio</a><button data-act="scheduled">Scheduled</button>` : ""}
          ${d.approved && it.status !== "uploaded" && it.status !== "uploading" ? `<button data-act="upload">Upload now</button>` : ""}
          ${!d.approved && it.status === "waiting" && ch.connected ? `<button class="ghost" data-act="test">Test upload (private)</button>` : ""}
          ${it.status === "failed" || it.status === "scheduled" ? `<button class="ghost" data-act="retry">Back to to-do</button>` : ""}
          <select data-act="cid" style="width:auto;padding:4px 6px;font-size:12px" aria-label="Channel">${d.channels.map((c) => `<option value="${esc(c.id)}" ${c.id === it.cid ? "selected" : ""}>${esc(c.name)}</option>`).join("")}</select>
          <input type="datetime-local" data-act="when" value="${esc(it.when || "")}" style="width:auto;padding:4px 6px;font-size:12px" aria-label="Publish time">
          <button class="ghost" data-act="remove">Remove</button>
        </div>
      </div></div>`;
  }
  $("queueList").innerHTML = html;
  const byId = Object.fromEntries(d.queue.map((i) => [i.id, i]));
  $("queueList").querySelectorAll(".qitem").forEach((el) => {
    const it = byId[el.dataset.q];
    el.querySelectorAll("[data-cp]").forEach((b) => (b.onclick = async () => {
      const text = b.dataset.cp === "tags" ? it.tags.join(", ") : it[b.dataset.cp];
      try { await navigator.clipboard.writeText(text); b.innerText = "Copied"; } catch (e) { b.innerText = "Can't copy"; }
      setTimeout(() => (b.innerText = { title: "Copy title", description: "Copy description", tags: "Copy tags" }[b.dataset.cp]), 1500);
    }));
    el.querySelectorAll("[data-act]").forEach((b) => {
      const act = b.dataset.act;
      if (act === "when" || act === "cid") { b.onchange = async () => { pubData = await postJson(`/api/publish/item/${it.id}`, { [act]: b.value }); renderPub(); }; return; }
      b.onclick = async () => {
        try {
          if (act === "reveal") { await postJson("/api/publish/reveal", { id: it.id }); b.innerText = "Opened"; return; }
          if (act === "scheduled") pubData = await postJson(`/api/publish/item/${it.id}`, { status: "scheduled" });
          if (act === "retry") pubData = await postJson(`/api/publish/item/${it.id}`, { status: "waiting" });
          if (act === "remove") pubData = await postJson(`/api/publish/item/${it.id}/remove`);
          if (act === "upload" || act === "test") { await postJson(`/api/publish/item/${it.id}/upload`, { test: act === "test" }); return loadPub(); }
          renderPub();
        } catch (e) { b.innerText = e.message.slice(0, 60); }
      };
    });
  });
}
function fmtLeft(ms) {
  const t = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), sec = t % 60;
  return (h >= 24 ? Math.floor(h / 24) + "d " + (h % 24) + "h " : h ? h + "h " : "") + String(m).padStart(2, "0") + "m " + String(sec).padStart(2, "0") + "s";
}
let trackTimer = null, clockSkew = 0;
function renderTracker() {
  const d = pubData; if (!d) return;
  clockSkew = new Date(d.now).getTime() - Date.now();  // follow the app's clock, not the browser's
  const now = () => Date.now() + clockSkew;
  const name = (cid) => (d.channels.find((c) => c.id === cid) || {}).name || cid;
  const planned = d.queue.filter((q) => q.when && q.status !== "failed").map((q) => ({ ...q, t: new Date(q.when).getTime() })).sort((a, b) => a.t - b.t);
  const draw = () => {
    const n = now();
    const next = planned.find((q) => q.t > n);
    const late = planned.filter((q) => q.t <= n && q.status === "waiting");
    const today = new Date(n).toDateString();
    const todays = planned.filter((q) => new Date(q.t).toDateString() === today);
    let html = next ? `<div class="next"><div><div class="msg">Next post in</div><div class="count">${fmtLeft(next.t - n)}</div></div>
        <div style="min-width:0"><span class="tag" style="background:${chColor(next.cid)};color:#fff">${esc(name(next.cid))}</span> <b>${esc(next.when.slice(11, 16))}</b>
        ${next.status === "waiting" && !d.approved ? '<span class="tag maybe">not scheduled in YouTube Studio yet</span>' : ""}<div style="margin-top:4px">${esc(next.title)}</div></div></div>`
      : '<div class="next"><span class="msg">No posts planned - add videos and click Fill the schedule.</span></div>';
    if (late.length) html += `<div class="late"><b>${late.length} post${late.length > 1 ? "s" : ""} missed ${late.length > 1 ? "their" : "its"} time</b> (${late.slice(0, 3).map((q) => esc(q.when.slice(5, 16).replace("T", " "))).join(", ")}${late.length > 3 ? "..." : ""}). ${d.approved ? "They get new times automatically, one by one." : "Click <b>Re-plan all to-do posts</b> under Posting times to give them new times."}</div>`;
    if (todays.length) html += `<div class="today"><span class="msg" style="background:none;border:0;padding:4px 0">Today:</span>${todays.map((q) => `<span class="${q.t <= n ? "done" : ""}" style="border-left-color:${chColor(q.cid)}" title="${esc(name(q.cid) + " - " + q.title)}">${esc(q.when.slice(11, 16))}</span>`).join("")}</div>`;
    if (d.approved && d.per_day > 6) html += `<div class="msg">About ${d.per_day} posts a day are planned, but YouTube allows about 6 automatic uploads a day until Google raises your quota - the rest wait for the next days.</div>`;
    $("tracker").innerHTML = html;
  };
  draw();
  clearInterval(trackTimer); trackTimer = setInterval(draw, 1000);
}
$("gapSel").onchange = async () => { pubData = await postJson("/api/publish/timing", { gap: +$("gapSel").value }); renderPub(); };
$("replanBtn").onclick = async () => { const r = await postJson("/api/publish/fill", { replan: true }); await loadPub(); $("replanBtn").innerText = `Re-planned ${r.filled}`; setTimeout(() => ($("replanBtn").innerText = "Re-plan all to-do posts"), 1800); };
$("fillBtn").onclick = async () => { const r = await api("/api/publish/fill", { method: "POST" }); await loadPub(); $("fillBtn").innerText = `Filled ${r.filled}`; setTimeout(() => ($("fillBtn").innerText = "Fill the schedule"), 1800); };
$("weekBtn").onclick = async () => {
  $("weekBtn").disabled = true;
  try {
    const r = await postJson("/api/publish/week");
    const box = $("weekBox"); box.classList.remove("hide");
    if (!r.channels.length) { box.innerHTML = '<div class="msg">Nothing to post in the next 7 days - add videos and click Fill the schedule first.</div>'; return; }
    box.innerHTML = `<div class="banner auto" style="color:var(--text)"><b>This week is ready.</b> For each channel: click <b>Open folder</b>, open YouTube Studio for that channel &rarr; <b>Create</b> &rarr; <b>Upload videos</b> &rarr; select all the videos in the folder (up to 15 at a time). The file <b>00 - titles, descriptions, tags.txt</b> has what to paste and the time to set under <b>Visibility &rarr; Schedule</b>. Then click <b>Done</b>.</div>` +
      r.channels.map((c, i) => `<div class="conn"><span class="tag" style="background:${chColor(c.cid)};color:#fff">${esc(c.name)}</span><span>${c.count} video${c.count > 1 ? "s" : ""}</span>
        <button class="ghost" data-wopen="${i}" style="padding:5px 12px">Open folder</button>
        <a class="btn ghost" href="https://studio.youtube.com/" target="_blank" rel="noopener" style="padding:5px 12px;font-size:13px">YouTube Studio</a>
        <button data-wdone="${i}" style="padding:5px 12px">Done - I scheduled them</button></div>`).join("");
    box.querySelectorAll("[data-wopen]").forEach((b) => (b.onclick = async () => {
      try { const x = await postJson("/api/publish/open-folder", { name: r.channels[+b.dataset.wopen].name }); b.innerText = "Opened"; b.title = x.path; }
      catch (e) { b.innerText = e.message.slice(0, 60); }
    }));
    box.querySelectorAll("[data-wdone]").forEach((b) => (b.onclick = async () => {
      pubData = await postJson("/api/publish/mark", { ids: r.channels[+b.dataset.wdone].ids }); renderPub();
      b.innerText = "Marked as scheduled"; b.disabled = true;
    }));
  } catch (e) { $("weekBox").classList.remove("hide"); $("weekBox").innerHTML = `<div class="error">${esc(e.message)}</div>`; }
  finally { $("weekBtn").disabled = false; }
};
$("approvedChk").onchange = async () => { pubData = await postJson("/api/publish/approved", { approved: $("approvedChk").checked }); renderPub(); };
$("auditBtn").onclick = async () => { const r = await api("/api/publish/audit"); $("auditText").value = r.text; $("auditBox").classList.toggle("hide"); };
$("auditCopy").onclick = async () => { try { await navigator.clipboard.writeText($("auditText").value); $("auditCopy").innerText = "Copied"; } catch (e) { $("auditText").select(); } };
$("tabBtnPub").addEventListener("click", () => { loadPubSources(); });

// ---------- My channels ----------
const CH_COLORS = ["#3987e5", "#d95926", "#199e70", "#9085e9", "#c98500", "#d55181", "#008300", "#e66767"];
let statsData = null, statsTimer = null, chartTable = false;
const fmtN = (n) => (n == null ? "-" : Number(n).toLocaleString("en-US"));
function pct(a, b) { if (a == null || b == null || b === 0) return ""; const p = Math.round(((a - b) / b) * 100); return `<span class="${p >= 0 ? "up" : "down"}">${p >= 0 ? "+" : ""}${p}%</span>`; }
async function loadStats() {
  try { statsData = await api("/api/stats"); } catch (e) { return; }
  renderStats();
  clearTimeout(statsTimer);
  if (statsData.refreshing) statsTimer = setTimeout(loadStats, 2500);
}
function renderStats() {
  const d = statsData, g = d.goal, t = d.totals;
  const configured = d.channels.filter((c) => c.ref);
  if (!configured.length) $("statsSetup").classList.remove("hide");
  $("statsMsg").innerHTML = d.refreshing ? "Checking your channels..." : d.latest_at ? `Last checked ${esc(d.latest_at.replace("T", " "))}` : "";
  $("statsSource").innerText = !configured.length ? "Add your channels to start tracking." :
    (d.source === "api" ? `Exact numbers from the YouTube API (key ${d.key_where}).` : "Numbers read from your channel pages (rounded by YouTube, e.g. 1.2K). Add an API key in Channels & goal for exact numbers.") +
    (d.first_at && new Date(d.first_at) > new Date(Date.now() - 7 * 864e5) ? ` Tracking started ${d.first_at.slice(0, 10)}, so "this week" covers the days since then.` : "");
  // setup form
  $("chanRows").innerHTML = d.config.channels.map((c, i) => `<div class="chrow">
      <input type="text" id="chName${i}" value="${esc(c.name)}" aria-label="Channel ${i + 1} name">
      <input type="text" id="chRef${i}" value="${esc(c.ref)}" placeholder="@handle or channel link" aria-label="Channel ${i + 1} handle">
    </div>`).join("");
  $("goalViews").value = d.config.goal_views; $("goalStart").value = d.config.start; $("goalEnd").value = d.config.deadline;
  $("ytKeyState").innerText = d.config.api_key_set ? "Saved." : d.key_where ? `Using the key ${d.key_where}.` : "None - the public channel pages are used.";
  // KPIs
  const done = Math.min(100, (g.done / g.views) * 100);
  const weekCard = d.have_week
    ? `<div class="kpi"><span class="lbl">Views this week</span><span class="big">${fmtN(t.week)}</span><span class="sub">${d.have_prev ? `${pct(t.week, t.prev_week)} vs last week (${fmtN(t.prev_week)})` : "Last week: not tracked yet"}</span></div>`
    : `<div class="kpi"><span class="lbl">Views on videos posted in the last 7 days</span><span class="big">${fmtN(configured.length && d.snapshots ? t.new_week_views : null)}</span><span class="sub">${fmtN(t.new_week_videos)} new videos. Views gained per week appear after the next check (every 3 hours while the app is open).</span></div>`;
  $("kpis").innerHTML = `
    <div class="kpi"><span class="lbl">All channels together</span><span class="big">${fmtN(d.snapshots ? t.all_time : null)}</span><span class="sub">total views · ${fmtN(d.snapshots ? t.subs : null)} subscribers</span></div>
    ${weekCard}
    <div class="kpi"><span class="lbl">Goal: ${fmtN(g.views)} views by ${esc(g.deadline)}</span><span class="big">${fmtN(g.done)}</span>
      <div class="goalbar"><div style="width:${done}%"></div></div><span class="sub">${done.toFixed(done < 1 ? 2 : 1)}% done · ${g.days_left} days left</span></div>
    <div class="kpi"><span class="lbl">Needed per day</span><span class="big">${fmtN(g.needed_per_day)}</span><span class="sub">Your pace this week: ${g.pace_per_day == null ? "-" : fmtN(g.pace_per_day) + " a day"}</span></div>
    <div class="kpi"><span class="lbl">At this pace, by ${esc(g.deadline)}</span><span class="big">${fmtN(g.projection)}</span><span class="sub">${g.projection == null ? "Needs a day of data" : g.projection >= g.views ? '<span class="up">On track for the goal</span>' : `<span class="down">${fmtN(g.views - g.projection)} short of the goal</span>`}</span></div>`;
  renderChart();
  // channel table
  $("chanTable").innerHTML = `<thead><tr><th>Channel</th><th class="r">Subscribers</th><th class="r">Total views</th><th class="r">This week</th><th class="r">Last week</th><th class="r">Shorts / long</th><th>Best video this week</th></tr></thead><tbody>` +
    d.channels.map((c, i) => c.ref ? `<tr>
      <td><span class="tag" style="background:${CH_COLORS[i]};color:#fff;padding:1px 6px">&nbsp;</span> <b>${esc(c.name)}</b>${c.error ? `<div class="error" style="font-size:12px">${esc(c.error)}</div>` : ""}</td>
      <td class="r">${fmtN(c.subs)}<div class="msg" style="font-size:12px">${c.subs != null ? Math.min(100, Math.round((c.subs / 1000) * 100)) + "% of 1,000" : ""}</div></td>
      <td class="r">${fmtN(c.views)}<div class="msg" style="font-size:12px">${c.videos != null ? fmtN(c.videos) + " videos" : ""}</div></td>
      <td class="r">${c.week != null ? fmtN(c.week) + " " + pct(c.week, c.prev_week) : `<span class="msg">after next check</span>`}${c.new_week_videos ? `<div class="msg" style="font-size:12px">${c.new_week_videos} new: ${fmtN(c.new_week_views)} views</div>` : ""}</td><td class="r">${fmtN(c.prev_week)}</td>
      <td class="r">${c.week != null ? fmtN(c.week_shorts) + " / " + fmtN(c.week_long) : "-"}</td>
      <td>${c.best ? `<a href="https://www.youtube.com/watch?v=${esc(c.best.id)}" target="_blank" rel="noopener" style="color:var(--text)">${esc(c.best.title)}</a> <span class="msg">+${fmtN(c.best.gain)}</span>` : '<span class="msg">-</span>'}</td>
    </tr>` : `<tr><td><b>${esc(c.name)}</b></td><td colspan="6" class="msg">No @handle yet - add it in Channels &amp; goal</td></tr>`).join("") + "</tbody>";
  $("topTitle").innerText = d.top.length ? "Top videos this week" : "Most viewed recent videos";
  const recent = d.recent_top || [];
  $("topVids").innerHTML = !d.top.length && recent.length ? recent.map((v, i) => `<div style="display:flex;gap:10px;padding:7px 0;border-top:${i ? "1px solid var(--line)" : "0"}">
      <b style="color:var(--accent);width:22px">${i + 1}</b>
      <div style="min-width:0"><a href="https://www.youtube.com/watch?v=${esc(v.id)}" target="_blank" rel="noopener" style="color:var(--text)">${esc(v.title)}</a>
      <div class="msg">${esc(v.channel)} · ${v.short ? "Short" : "Video"} · ${fmtN(v.views)} views${v.posted ? " · posted " + esc(v.posted) : ""}</div></div></div>`).join("") :
    d.top.length ? d.top.map((v, i) => `<div style="display:flex;gap:10px;padding:7px 0;border-top:${i ? "1px solid var(--line)" : "0"}">
      <b style="color:var(--accent);width:22px">${i + 1}</b>
      <div style="min-width:0"><a href="https://www.youtube.com/watch?v=${esc(v.id)}" target="_blank" rel="noopener" style="color:var(--text)">${esc(v.title)}</a>
      <div class="msg">${esc(v.channel)} · ${v.short ? "Short" : "Video"} · +${fmtN(v.gain)} views this week</div></div></div>`).join("") :
    '<div class="msg">Shows up after the first day of tracking.</div>';
  if (!$("coach").innerHTML) loadCoach(false);
}
function renderChart() {
  const d = statsData, chans = d.channels.map((c, i) => ({ ...c, color: CH_COLORS[i] })).filter((c) => c.ref);
  $("chartLegend").innerHTML = chans.map((c) => `<span><i style="background:${c.color}"></i>${esc(c.name)}</span>`).join("");
  const rows = d.days.map((r) => ({ date: r.date, parts: chans.map((c) => ({ c, v: r[c.id] || 0 })), any: chans.some((c) => r[c.id] != null) }));
  const max = Math.max(1, ...rows.map((r) => r.parts.reduce((a, p) => a + p.v, 0)));
  const nice = (m) => { const e = Math.pow(10, Math.floor(Math.log10(m))); return [1, 2, 2.5, 5, 10].map((f) => f * e).find((x) => x >= m); };
  const top = nice(max), W = 720, H = 250, L = 56, R = 8, T = 10, B = 28, bw = (W - L - R) / rows.length;
  const y = (v) => T + (H - T - B) * (1 - v / top);
  let svg = "";
  for (let k = 0; k <= 4; k++) {
    const v = (top / 4) * k, yy = y(v);
    svg += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" stroke="#2c303b" stroke-width="1"/>`;
    svg += `<text x="${L - 8}" y="${yy + 4}" fill="#9a9fad" font-size="11" text-anchor="end">${v >= 1e6 ? v / 1e6 + "M" : v >= 1e3 ? v / 1e3 + "K" : v}</text>`;
  }
  rows.forEach((r, i) => {
    const x = L + i * bw + bw * 0.18, w = bw * 0.64;
    let acc = 0;
    const visible = r.parts.filter((p) => p.v > 0);
    visible.forEach((p, k) => {
      const y1 = y(acc + p.v), y0 = y(acc);
      const h = Math.max(0, y0 - y1 - (k ? 2 : 0));  // 2px gap between stacked segments
      const last = k === visible.length - 1, rad = last ? Math.min(4, h / 2, w / 2) : 0;
      svg += rad ? `<path d="M${x},${y1 + h} V${y1 + rad} Q${x},${y1} ${x + rad},${y1} H${x + w - rad} Q${x + w},${y1} ${x + w},${y1 + rad} V${y1 + h} Z" fill="${p.c.color}"/>`
                 : `<rect x="${x}" y="${y1}" width="${w}" height="${h}" fill="${p.c.color}"/>`;
      acc += p.v;
    });
    if (i % 2 === rows.length % 2 || rows.length < 8) svg += `<text x="${x + w / 2}" y="${H - 8}" fill="#9a9fad" font-size="11" text-anchor="middle">${r.date.slice(5).replace("-", "/")}</text>`;
    svg += `<rect class="hit" data-i="${i}" x="${L + i * bw}" y="${T}" width="${bw}" height="${H - T - B}" fill="transparent"/>`;
  });
  $("chart").innerHTML = svg;
  const tip = $("chartTip");
  $("chart").querySelectorAll(".hit").forEach((h) => {
    h.onmousemove = (e) => {
      const r = rows[+h.dataset.i], box = $("chartWrap").getBoundingClientRect();
      tip.innerHTML = `<b>${r.date}</b><br>` + (r.any ? r.parts.map((p) => `<span style="color:${p.c.color}">&#9632;</span> ${esc(p.c.name)}: ${fmtN(p.v)}`).join("<br>") + `<br><b>Total: ${fmtN(r.parts.reduce((a, p) => a + p.v, 0))}</b>` : "Not tracked");
      tip.classList.remove("hide");
      const left = Math.min(e.clientX - box.left + 12, box.width - tip.offsetWidth - 4);
      tip.style.left = left + "px"; tip.style.top = Math.max(0, e.clientY - box.top - tip.offsetHeight - 8) + "px";
    };
    h.onmouseleave = () => tip.classList.add("hide");
  });
  $("chartTable").innerHTML = `<table class="tbl"><thead><tr><th>Day</th>${chans.map((c) => `<th class="r">${esc(c.name)}</th>`).join("")}<th class="r">Total</th></tr></thead><tbody>` +
    rows.map((r) => `<tr><td>${r.date}</td>${r.parts.map((p) => `<td class="r">${r.any ? fmtN(p.v) : "-"}</td>`).join("")}<td class="r">${r.any ? fmtN(r.parts.reduce((a, p) => a + p.v, 0)) : "-"}</td></tr>`).join("") + "</tbody></table>";
}
async function loadCoach(useAi) {
  $("coach").innerHTML = '<div class="msg">' + (useAi ? "The AI coach is reading your numbers..." : "") + "</div>";
  try {
    const c = await api("/api/stats/coach", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ use_ai: useAi, host: $("host").value, model: $("model").value }) });
    $("coach").innerHTML = `<div style="font-weight:700;margin-bottom:6px">${esc(c.headline)}</div><ul style="margin:0;padding-left:18px">${c.actions.map((a) => `<li style="margin:4px 0">${esc(a)}</li>`).join("")}</ul><div class="msg" style="margin-top:6px">By ${esc(c.by)}</div>`;
  } catch (e) { $("coach").innerHTML = `<div class="error">${esc(e.message)}</div>`; }
}
$("coachBtn").onclick = () => loadCoach(true);
$("statsSetupBtn").onclick = () => $("statsSetup").classList.toggle("hide");
$("chartAsTable").onclick = () => { chartTable = !chartTable; $("chartTable").classList.toggle("hide", !chartTable); $("chartWrap").classList.toggle("hide", chartTable); $("chartAsTable").innerText = chartTable ? "Show as chart" : "Show as table"; };
$("statsRefresh").onclick = async () => {
  try { await api("/api/stats/refresh", { method: "POST" }); } catch (e) { $("statsMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; return; }
  loadStats();
};
$("statsSave").onclick = async () => {
  const channels = statsData.config.channels.map((c, i) => ({ id: c.id, name: $("chName" + i).value, ref: $("chRef" + i).value }));
  try {
    statsData = await api("/api/stats/config", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ channels, goal_views: +$("goalViews").value, start: $("goalStart").value, deadline: $("goalEnd").value, api_key: $("ytKey").value || null }) });
    $("ytKey").value = "";
    $("statsSaveMsg").innerText = "Saved.";
    if (channels.some((c) => c.ref.trim())) { await api("/api/stats/refresh", { method: "POST" }); }
    loadStats();
  } catch (e) { $("statsSaveMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
};

// ---------- AI engines ----------
const AI_LINKS = {
  gemini: ["https://aistudio.google.com/apikey", "AIza..."], groq: ["https://console.groq.com/keys", "gsk_..."],
  openrouter: ["https://openrouter.ai/settings/keys", "sk-or-..."], anthropic: ["https://console.anthropic.com/settings/keys", "sk-ant-..."],
  openai: ["https://platform.openai.com/api-keys", "sk-..."], xai: ["https://console.x.ai", "xai-..."],
};
let aiState = null;
function renderAi(st) {
  aiState = st;
  $("cloudOn").checked = st.cloud_on;
  $("omniOn").checked = st.omni_on;
  $("omniState").innerHTML = st.omni_up ? '<b style="color:var(--ok)">&#9679; OmniRoute is running.</b>' : '<b style="color:var(--dim)">&#9675; OmniRoute is not running right now.</b>';
  if (document.activeElement !== $("omniUrl")) $("omniUrl").value = st.omni_url;
  if (document.activeElement !== $("omniModel")) $("omniModel").value = st.omni_model;
  $("omniKeyState").innerHTML = st.omni_key ? `Saved (${esc(st.omni_key)}) &middot; <a href="#" id="omniClear" style="color:var(--dim)">remove</a>` : "";
  if ($("omniClear")) $("omniClear").onclick = (e) => { e.preventDefault(); saveAi({ clear_omniroute_key: true }); };
  if (!$("aiKeys").children.length) {
    $("aiKeys").innerHTML = st.providers.map((p) => `
      <div>
        <label>${esc(p.label)} key &middot; <span class="tag ${p.free ? "big" : ""}" style="padding:1px 6px">${p.free ? "free" : "paid"}</span> &middot;
          <a href="${AI_LINKS[p.id][0]}" target="_blank" rel="noopener" style="color:var(--accent)">get a key</a></label>
        <input type="text" id="key_${p.id}" autocomplete="off" spellcheck="false" placeholder="${AI_LINKS[p.id][1]}">
        <div class="msg" id="state_${p.id}"></div>
      </div>`).join("");
  }
  for (const p of st.providers) {
    $("state_" + p.id).innerHTML = p.set ? `Saved (${esc(p.hint)}) &middot; <a href="#" data-clear="${p.id}" style="color:var(--dim)">remove</a>` : "Not set";
  }
  $("aiKeys").querySelectorAll("[data-clear]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); saveAi({ ["clear_" + a.dataset.clear + "_key"]: true }); }));
  const names = [...(st.omni_on && st.omni_up ? ["OmniRoute"] : []), ...(st.cloud_on ? st.providers.filter((p) => p.set).map((p) => p.label) : [])];
  $("aiToggle").innerText = names.length ? `AI engines: ${names.join(" + ")} + this PC` : "AI engines: this PC only - make it faster";
  $("aiToggle").classList.toggle("ghost", !!names.length);
}
async function loadAi() { try { renderAi(await api("/api/ai")); } catch (e) {} }
async function saveAi(extra) {
  $("aiMsg").innerText = "";
  const body = { cloud_on: $("cloudOn").checked, omni_on: $("omniOn").checked, omni_url: $("omniUrl").value, omni_model: $("omniModel").value,
    omniroute_key: $("omniKey").value, ...(extra || {}) };
  for (const p of aiState.providers) body[p.id + "_key"] = $("key_" + p.id).value;
  try {
    const st = await api("/api/ai", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    for (const p of st.providers) $("key_" + p.id).value = "";
    $("omniKey").value = "";
    renderAi(st);
    $("aiMsg").innerText = "Saved.";
    return true;
  } catch (e) { $("aiMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; return false; }
}
$("aiToggle").onclick = () => $("aiPanel").classList.toggle("hide");
$("aiSave").onclick = () => saveAi();
$("cloudOn").onchange = () => saveAi();
$("omniOn").onchange = () => saveAi();
$("aiTest").onclick = async () => {
  if (!(await saveAi())) return;
  $("aiMsg").innerText = "Testing...";
  try {
    const r = await api("/api/ai/test", { method: "POST" });
    const labels = { omniroute: "OmniRoute", ...Object.fromEntries(aiState.providers.map((p) => [p.id, p.label])) };
    const parts = Object.entries(r).map(([id, v]) => `${esc(labels[id] || id)}: ${v.startsWith("ok") ? `<span style="color:var(--ok)">${esc(v)}</span>` : `<span class="error">${esc(v)}</span>`}`);
    $("aiMsg").innerHTML = parts.length ? parts.join(" &nbsp; ") : "Add at least one key first.";
  } catch (e) { $("aiMsg").innerHTML = `<span class="error">${esc(e.message)}</span>`; }
};

(async () => {
  await store.load();
  loadSettings();
  if ($("campOn").checked) $("campBox").open = true;
  loadWatermarks();
  showGameplayBox();
  showLangNote();
  loadMusic();
  loadPresets();
  for (const id of SETTINGS) for (const ev of ["change", "input"]) $(id).addEventListener(ev, saveSettings);  // saved the moment you change it
  const savedKind = store.get("cf_listKind");
  if (savedKind) { const r = document.querySelector(`input[name=listKind][value=${savedKind}]`); if (r) r.checked = true; }
  loadAi();
  loadRules();
  showTab(store.get("cf_tab") || "find");
  await loadStatus();
  await Promise.all([loadInputs(), loadModels(), loadRuns(), loadStreamers(), pollTrends(), pollDownloads(), pollPerms(), loadStats(), loadPub(), loadAlerts()]);
  if (store.get("cf_tab") === "pub") loadPubSources();
  if (store.get("cf_tab") === "lib") loadLib();
  if (store.get("cf_tab") === "camp") loadCampaigns();
  if (store.get("cf_tab") === "cal") loadCal();
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    _load_last_trends()
    channel_stats.start_background()
    publisher.on_fail.append(alerts.upload_failed)
    alerts.start_background()
    publisher.start_background()
    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"Clip Factory running - open http://localhost:{PORT}")
    print(f"Tip: put long videos in {INPUT_DIR} and they show up in the list.")
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)
