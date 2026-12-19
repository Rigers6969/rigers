"""Autopilot Shorts with the real-footage engine (real_short.py) instead of the long-video editor.

For a channel whose playbook says format "short" (What If Lab), the AI writer
turns the day's topic into a real_short story: 8-12 short spoken lines, each
with on-screen caption words (KEY WORDS in capitals) and 2-3 stock-clip
searches. real_short.py then builds it: a new real clip every ~1.7 s, zoom
punches, whooshes, bold captions and the hook as a title from frame 1.

The playbook (structure, hook rules, lessons) goes into the prompt, and the
first line is tested against the hook rules in hooks.py before building.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from json_utils import extract_json_items

APP_DIR = Path(__file__).resolve().parent
STORIES_DIR = APP_DIR / "stories"
ProgressCB = Callable[[str], None]

STORY_PROMPT = """{guide}

Write ONE YouTube Short for the channel "{channel}" about: {topic}

Rules for the format:
- 8 to 12 lines. Each line is ONE short spoken sentence (4-14 words). The whole Short is {words} words, about {seconds} seconds.
- Line 1 is the hook, spoken in the first 2 seconds. The last line loops back to line 1.
- "say": exactly what the narrator says. Write numbers as words ("seventeen hours") so the voice reads them right.
- "cap": the same sentence for the captions, numbers as digits, the 1-3 most important words in CAPITALS.
- "clips": 2-3 stock VIDEO searches (2-4 words each) for something a camera can film, literally matching the line: "man yawning at desk", "brain scan monitor". Never named people, never abstract ideas.
- "title": the on-screen title for frame 1, max 32 characters, in capitals.
- Only true facts that a health authority, NASA or a review paper would confirm. No medical advice.

Answer with ONLY this JSON, no other text:
{{"title": "...", "scenes": [{{"say": "...", "cap": "...", "clips": ["...", "..."]}}],
  "upload": {{"title": "YouTube title under 70 characters, ends with ?", "description": "2-3 sentences, then 'Sources:' and the sources you relied on", "tags": ["8-12 tags"]}},
  "sources": ["source 1", "source 2"]}}"""


class ShortError(RuntimeError):
    pass


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50] or "short"


def clean_story(data: dict, channel: str) -> dict:
    """Checks and tidies the writer's JSON so real_short.py can build it; raises ShortError if it's unusable."""
    if isinstance(data, list):
        data = data[0] if data and isinstance(data[0], dict) else {}
    scenes = []
    for sc in data.get("scenes") or []:
        if not isinstance(sc, dict):
            continue
        say = re.sub(r"\s+", " ", str(sc.get("say") or "")).strip()
        if not say:
            continue
        clips = [str(c).strip() for c in (sc.get("clips") or []) if str(c).strip()][:3] or [" ".join(say.split()[:4])]
        scenes.append({"say": say, "cap": str(sc.get("cap") or say).strip(), "clips": clips})
    if len(scenes) < 4:
        raise ShortError(f"The writer returned only {len(scenes)} usable line(s) - need at least 4.")
    up = data.get("upload") or {}
    title = str(data.get("title") or up.get("title") or scenes[0]["say"]).strip().upper()[:32]
    sources = [str(s) for s in data.get("sources") or [] if str(s).strip()]
    desc = str(up.get("description") or "").strip()
    if sources and "source" not in desc.lower():
        desc += "\n\nSources:\n" + "\n".join(f"- {s}" for s in sources)
    tags = [str(t).strip().lstrip("#") for t in up.get("tags") or [] if str(t).strip()][:15]
    yt_title = str(up.get("title") or title.title()).strip()[:100]
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    return {"slug": f"{_slug(channel)}-{_slug(yt_title)[:36]}-{stamp}", "channel": channel, "title": title,
            "scenes": scenes, "sources": sources,
            "upload": {"title": yt_title, "description": desc, "tags": tags or ["shorts", "science", "facts"],
                       "pinned": "Did you know this? Tell me in the comments."}}


def write_story(writer, topic: str, channel: str, words: int = 95) -> dict:
    import playbook

    prompt = STORY_PROMPT.format(guide=playbook.guide(channel), channel=channel, topic=topic,
                                 words=words, seconds=round(words / 2.8))
    raw = writer._call_model(prompt, 2500)
    items = extract_json_items(raw) or []
    data = items[0] if items and isinstance(items[0], dict) else {}
    if data.get("say"):  # the writer sent just the list of lines
        data = {"scenes": items}
    story = clean_story(data, channel)
    return improve_hook(writer, story, topic, channel)


def improve_hook(writer, story: dict, topic: str, channel: str, avoid: str = "") -> dict:
    """Asks for 5 alternative first lines and keeps the best-scoring one (hooks.py rules)."""
    import playbook
    from hooks import _json_list, score_hook

    first = story["scenes"][0]["say"]
    prompt = (f"{playbook.guide(channel, 'hook')}\n\n{avoid}\n\nThis is the first line of a YouTube Short about {topic}: \"{first}\"\n"
              "The rest of the Short:\n" + "\n".join(s["say"] for s in story["scenes"][1:]) +
              "\n\nWrite 5 different first lines (max 14 words each) that stop the scroll, using only facts from the Short. "
              "Answer with JSON only: [\"line 1\", ...]")
    try:
        options = [o for o in _json_list(writer._call_model(prompt, 600)) if 3 <= len(o.split()) <= 16]
    except Exception:
        return story
    best = max(options, key=score_hook, default=None)
    if best and score_hook(best) > score_hook(first):
        story["scenes"][0] = {"say": best, "cap": best, "clips": story["scenes"][0]["clips"]}
        story["hook_options"] = options
    return story


def make_short(topic: str, channel: str, writer, voice: str = "en-US-GuyNeural", progress: ProgressCB = lambda m: None,
               offline_clips: Optional[Path] = None, grade: str = "clean_bright") -> dict:
    """Writes and builds one Short. Returns {"slug", "title"} or {"slug", "video_error"} - same shape as produce_video()."""
    import real_short

    import quality_checks as qc

    progress("Writing the Short (playbook + lessons)...")
    story = write_story(writer, topic, channel)
    previous = qc.recent_videos(channel, APP_DIR / "content")
    script = "\n".join(s["say"] for s in story["scenes"])
    orig = qc.originality(script, previous, title=story["upload"]["title"])
    if orig["opening_clash"]:
        progress("Opening too close to an earlier Short - writing a different one...")
        story = improve_hook(writer, story, topic, channel, avoid=qc.avoid_note(previous))
        script = "\n".join(s["say"] for s in story["scenes"])
        orig = qc.originality(script, previous, title=story["upload"]["title"])
    STORIES_DIR.mkdir(exist_ok=True)
    path = STORIES_DIR / f"auto-{story['slug']}.json"
    path.write_text(json.dumps(story, indent=2, ensure_ascii=False), encoding="utf-8")
    progress(f"Building '{story['title']}' with real clips...")
    try:
        real_short.build(path, voice=voice, grade=grade, offline_clips=offline_clips, log=progress)
    except SystemExit as exc:  # real_short stops with SystemExit when no clips are found
        return {"slug": story["slug"], "title": story["upload"]["title"], "video_error": str(exc)}
    out = APP_DIR / "content" / story["slug"]
    (out / "script.txt").write_text(script, encoding="utf-8")
    facts, fact_error = None, ""
    try:
        progress("Listing every fact to check...")
        facts = qc.fact_list(writer, script, channel)
    except Exception as exc:
        fact_error = f"{type(exc).__name__}: {exc}"
    qc.save(out, orig, facts, fact_error)
    if story.get("sources"):
        (out / "sources.txt").write_text("\n".join(story["sources"]), encoding="utf-8")
    return {"slug": story["slug"], "title": story["upload"]["title"]}
