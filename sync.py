"""Cuts that follow the narration: each shot starts when the narrator reaches its line.

The shot list is written with an anchor per shot: the first few words of the
sentence the picture belongs to. After the voice-over is recorded, Whisper
writes down when every word is said (once - saved as words.json and reused by
the captions step), each anchor is found in those words, and the shot is
placed at that second. A long shot is split into several cuts at the
channel's pace, using that shot's other pictures, so the screen never sits
still longer than the playbook allows.

Anchors that can't be found (the hook rewriter changed the words, Whisper
misheard) are spread evenly between the anchors that were found, so a missed
anchor only shifts one picture, never the whole video.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, Optional

ProgressCB = Callable[[str], None]

WORDS_FILE = "words.json"
ANCHORS_FILE = "shot_anchors.json"
CUTS_FILE = "cut_plan.json"   # where each shot starts - used for the sound effects
MIN_SEG = 1.2   # never cut faster than this


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(w).lower())


# ------------------------------------------------------------ word timings (Whisper, cached)

def voice_words(video_dir: Path, progress: Optional[ProgressCB] = None, model: str = "base") -> list[dict]:
    """[{start, end, text}] for the voice-over, from words.json or Whisper (then saved)."""
    cache = video_dir / WORDS_FILE
    audio = video_dir / "voiceover.mp3"
    if cache.exists() and (not audio.exists() or cache.stat().st_mtime >= audio.stat().st_mtime):
        try:
            return json.loads(cache.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pass
    from video_editor import transcribe_words

    words = transcribe_words(audio, model, progress)
    cache.write_text(json.dumps(words), encoding="utf-8")
    return words


# ------------------------------------------------------------ finding the anchors

def find_anchor(words: list[str], anchor: str, start: int = 0, window: int = 400) -> Optional[int]:
    """Index in `words` (already normalized) where `anchor` begins, searching from `start`.
    Fuzzy: the best spot where most of the anchor's first 6 words appear in order nearby."""
    target = [t for t in (_norm(x) for x in anchor.split()) if t][:6]
    if not target:
        return None
    best, best_score = None, 0.0
    end = min(len(words), start + window)
    for i in range(start, end):
        if words[i] != target[0] and (len(target) < 2 or words[i] != target[1]):
            continue
        hits, j = 0, i
        for t in target:
            for k in range(j, min(j + 3, len(words))):  # allow a misheard/extra word in between
                if words[k] == t:
                    hits, j = hits + 1, k + 1
                    break
        score = hits / len(target)
        if score > best_score:
            best, best_score = i, score
            if score == 1.0:
                break
    return best if best_score >= 0.6 else None


def anchor_times(anchors: list[str], words: list[dict], total: float) -> list[float]:
    """Start second for each shot. The first shot always starts at 0; missing anchors are interpolated."""
    norm = [_norm(w.get("text", "")) for w in words]
    found: list[Optional[float]] = []
    pos = 0
    for a in anchors:
        idx = find_anchor(norm, a or "", pos) if a else None
        if idx is not None:
            found.append(float(words[idx]["start"]))
            pos = idx + 1
        else:
            found.append(None)
    if found:
        found[0] = 0.0
    # keep times increasing: a found time earlier than one before it is treated as missing
    last = -1.0
    for i, t in enumerate(found):
        if t is not None and t <= last:
            found[i] = None
        elif t is not None:
            last = t
    # fill gaps evenly between known neighbours (the end of the audio closes the last gap)
    known = [(i, t) for i, t in enumerate(found) if t is not None] + [(len(found), total)]
    out = list(found)
    for (i0, t0), (i1, t1) in zip(known, known[1:]):
        for k in range(i0 + 1, i1):
            out[k] = t0 + (t1 - t0) * (k - i0) / (i1 - i0)
    return [float(t) for t in out]


# ------------------------------------------------------------ the cut plan

def plan_segments(shots: list[dict], total: float, pace: float) -> list[tuple[Path, float, bool]]:
    """shots: [{"start": s, "media": [paths best first]}] in order.
    Returns [(media path, duration, zoom-out?)] covering exactly `total` seconds.
    A shot longer than ~1.6x pace is cut into several pieces, cycling its own pictures."""
    pace = max(MIN_SEG * 1.5, float(pace or 5.0))
    segs: list[tuple[Path, float, bool]] = []
    for i, s in enumerate(shots):
        start = s["start"]
        end = shots[i + 1]["start"] if i + 1 < len(shots) else total
        dur = max(0.0, end - start)
        media = s["media"]
        if dur <= 0 or not media:
            continue
        pieces = max(1, round(dur / pace)) if dur > pace * 1.6 else 1
        piece = dur / pieces
        for p in range(pieces):
            segs.append((media[p % len(media)], piece, p % 2 == 1))  # alternate zoom in / out
    # merge flicker cuts into the one before
    merged: list[tuple[Path, float, bool]] = []
    for seg in segs:
        if merged and seg[1] < MIN_SEG:
            m = merged[-1]
            merged[-1] = (m[0], m[1] + seg[1], m[2])
        else:
            merged.append(seg)
    if merged:  # absorb rounding so the cut list matches the audio exactly
        diff = total - sum(d for _, d, _ in merged)
        m = merged[-1]
        merged[-1] = (m[0], max(MIN_SEG, m[1] + diff), m[2])
    return merged


def media_per_shot(manifest_path: Path) -> dict[str, list[Path]]:
    """{shot_id: [media paths, best rank first]} from the shotsource manifest."""
    import csv

    rows: dict[str, list[tuple[int, Path]]] = {}
    with manifest_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                rank = int(row.get("rank") or 99)
            except ValueError:
                rank = 99
            rows.setdefault(row["shot_id"], []).append((rank, Path(row["local_path"])))
    return {k: [p for _, p in sorted(v, key=lambda x: x[0]) if p.exists()] for k, v in rows.items()}


def synced_segments(video_dir: Path, total: float, pace: float,
                    progress: Optional[ProgressCB] = None) -> Optional[list[tuple[Path, float, bool]]]:
    """The cut list for a video whose shot list has anchors; None if it hasn't (old videos) or sync isn't possible."""
    anchors_path = video_dir / ANCHORS_FILE
    manifest = video_dir / "media" / "manifest.csv"
    if not anchors_path.exists() or not manifest.exists():
        return None
    try:
        anchors = json.loads(anchors_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(anchors, list) or len(anchors) < 2:
        return None
    try:
        words = voice_words(video_dir, progress)
    except Exception as exc:  # no Whisper: fall back to the even split
        if progress:
            progress(f"Sync skipped ({type(exc).__name__}) - using even cuts")
        return None
    if not words:
        return None
    times = anchor_times([str(a or "") for a in anchors], words, total)
    media = media_per_shot(manifest)
    shots = [{"start": times[i], "media": media.get(f"shot-{i + 1:03d}", [])} for i in range(len(anchors))]
    # a shot with no picture: the shot before it simply runs longer
    shots = [s for s in shots if s["media"]] or []
    if not shots:
        return None
    shots[0]["start"] = 0.0
    (video_dir / CUTS_FILE).write_text(json.dumps({"shot_starts": [round(x["start"], 2) for x in shots]}), encoding="utf-8")
    if progress:
        progress(f"Cuts synced to the voice: {len(shots)} shots placed on their lines")
    return plan_segments(shots, total, pace)
