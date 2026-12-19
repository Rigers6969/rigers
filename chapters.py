"""YouTube chapters for long videos: "0:00 The bet" lines in the description.

Chapters put markers on the video's timeline, help viewers who skip back, and can
show the video in Google search as "key moments". After the voice-over is timed
(words.json, written by sync.py), the AI writer names the video's sections and
copies the first words of each; those words are found in the narration, and their
seconds become the chapter times.

YouTube's rules, all checked here: the first chapter is at 0:00, there are at
least 3, each lasts 10 seconds or more, in order.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from json_utils import extract_json_items

MIN_CHAPTERS = 3
MIN_SECONDS = 10.0       # YouTube's minimum chapter length
MIN_GAP = 30.0           # in practice: shorter sections aren't worth a chapter in a 6-12 minute video
CHAPTERS_FILE = "chapters.json"

CHAPTER_PROMPT = """Here is the narration of a YouTube documentary for the channel "{channel}".

{script}

Split it into {n} chapters at the points where the story moves to a new part
(the setup, each turn, the reveal). The first chapter starts at the very first sentence.

For each chapter give:
- "title": 2 to 5 words that tell the viewer what that part is about (no clickbait, no emojis, no numbering)
- "starts_with": the first 6 words of the sentence where the chapter begins, copied EXACTLY from the narration

Answer with ONLY a JSON list: [{{"title": "...", "starts_with": "..."}}]"""


def stamp(sec: float) -> str:
    """0:00 / 4:05 / 1:02:09 - the form YouTube reads as a chapter time."""
    s = int(sec)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def place(sections: list[dict], words: list[dict], total: float) -> list[tuple[float, str]]:
    """[(seconds, title)] for the sections found in the narration, cleaned to YouTube's rules ([] if too few)."""
    from sync import _norm, find_anchor

    norm = [_norm(w.get("text", w.get("word", ""))) for w in words]
    out: list[tuple[float, str]] = []
    pos = 0
    for i, sec in enumerate(sections):
        title = re.sub(r"\s+", " ", str(sec.get("title") or "")).strip(" -:#")[:60]
        if not title:
            continue
        if i == 0:
            out.append((0.0, title))
            continue
        idx = find_anchor(norm, str(sec.get("starts_with") or ""), pos, window=len(norm))
        if idx is None:
            continue
        t = float(words[idx]["start"])
        pos = idx + 1
        if t - out[-1][0] >= MIN_GAP and total - t >= MIN_SECONDS:
            out.append((t, title))
    if out:
        out[0] = (0.0, out[0][1])
    return out if len(out) >= MIN_CHAPTERS else []


def as_text(chapters: list[tuple[float, str]]) -> str:
    return "\n".join(f"{stamp(t)} {title}" for t, title in chapters)


def add_to_description(description: str, chapters: list[tuple[float, str]]) -> str:
    """The description with a Chapters block (an older block is replaced, so running it twice is harmless)."""
    desc = re.sub(r"\n*Chapters:\n(?:\d+:\d\d(?::\d\d)? .*(?:\n|$))+", "\n", description or "").strip()
    if not chapters:
        return desc
    return (desc + "\n\n" if desc else "") + "Chapters:\n" + as_text(chapters)


def make_chapters(writer, script: str, channel: str, video_dir: Path, total: Optional[float] = None) -> list[tuple[float, str]]:
    """Asks the writer for the sections, places them on words.json, saves chapters.json. [] when it can't."""
    words_file = video_dir / "words.json"
    if not words_file.exists():
        return []
    words = json.loads(words_file.read_text(encoding="utf-8"))
    if not words:
        return []
    total = total or float(words[-1]["end"])
    n = "4 to 7" if total > 360 else "3 to 5"
    raw = writer._call_model(CHAPTER_PROMPT.format(channel=channel, script=script[:20000], n=n), 1200)
    sections = [s for s in (extract_json_items(raw) or []) if isinstance(s, dict)]
    chapters = place(sections, words, total)
    (video_dir / CHAPTERS_FILE).write_text(json.dumps([{"start": round(t, 2), "title": x} for t, x in chapters], indent=2,
                                                      ensure_ascii=False), encoding="utf-8")
    return chapters
