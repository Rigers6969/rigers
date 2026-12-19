"""Two checks on every script before it's recorded, both shown in the Review list.

1. Originality: YouTube's "inauthentic content" rule targets channels whose
   videos look mass-produced from one template. The script is compared with
   the channel's last 10 videos: shared 3-word phrases (boilerplate reused
   video after video), the opening sentence and the title. If the opening is
   nearly the same as an earlier one, the hook step is run again with those
   openings listed as "don't start like this".
2. Fact list: the AI writer lists every checkable claim in the script - each
   number, date, name, quote and health claim - with where to check it and
   how risky a mistake would be. That's your 10-minute check, ready-made.

Results: checks.json in the video's folder.
"""
from __future__ import annotations

import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Optional

from json_utils import extract_json_items

LOOKBACK = 10
PHRASE_LIMIT = 0.18     # share of 3-word phrases in common with one earlier script
OPENING_LIMIT = 0.80    # opening sentence similarity
TITLE_LIMIT = 0.85


def _words(text: str) -> list[str]:
    return [w for w in re.sub(r"[^a-z0-9' ]", " ", text.lower()).split() if w]


def _shingles(text: str, n: int = 3) -> set[tuple[str, ...]]:
    w = _words(text)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def _first_sentence(text: str) -> str:
    m = re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)
    return " ".join(_words(m[0] if m else text)[:25])


def phrase_overlap(a: str, b: str) -> float:
    sa, sb = _shingles(a), _shingles(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / min(len(sa), len(sb))


def similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def same_subject(a: str, b: str, limit: float) -> bool:
    """Near-identical wording AND about the same thing. The channel's own templates ("How Costco Really Makes
    Money" / "How Google Really Makes Money") are fine: the words that differ are the subject, so it's new."""
    wa, wb = set(_words(a)), set(_words(b))
    if len(wa) < 3 or len(wb) < 3:
        return False
    return similar(" ".join(_words(a)), " ".join(_words(b))) >= limit and len(wa ^ wb) <= 1


def recent_videos(channel: str, content_root: Path, exclude: str = "", n: int = LOOKBACK) -> list[dict]:
    """The channel's last n videos with their script and title (newest first)."""
    if not content_root.exists():
        return []
    out = []
    dirs = [d for d in content_root.iterdir() if d.is_dir() and not d.name.startswith(("_", ".")) and d.name != exclude]
    for d in sorted(dirs, key=lambda d: d.stat().st_mtime, reverse=True):
        notes = d / "notes.txt"
        script = d / "script.txt"
        if not notes.exists() or not script.exists():
            continue
        first = notes.read_text(encoding="utf-8", errors="replace").splitlines()[:1]
        if not first or first[0].split(" - ", 1)[0].strip().lower() != channel.lower():
            continue
        title = ""
        try:
            title = (json.loads((d / "metadata.json").read_text(encoding="utf-8")).get("youtube") or {}).get("title", "")
        except (OSError, json.JSONDecodeError):
            pass
        out.append({"slug": d.name, "title": title, "script": script.read_text(encoding="utf-8", errors="replace")})
        if len(out) >= n:
            break
    return out


def originality(script: str, previous: list[dict], title: str = "") -> dict:
    """How close this script is to the channel's recent videos. ok=False means it looks templated."""
    rep = {"ok": True, "compared": len(previous), "phrase_overlap": 0.0, "closest": None,
           "opening_clash": None, "title_clash": None, "repeated_phrases": []}
    opening = _first_sentence(script)
    counts: dict[tuple, int] = {}
    mine = _shingles(script)
    for v in previous:
        ov = phrase_overlap(script, v["script"])
        if ov > rep["phrase_overlap"]:
            rep["phrase_overlap"], rep["closest"] = round(ov, 3), v["title"] or v["slug"]
        if same_subject(opening, _first_sentence(v["script"]), OPENING_LIMIT) and not rep["opening_clash"]:
            rep["opening_clash"] = _first_sentence(v["script"])
        if title and v["title"] and same_subject(title, v["title"], TITLE_LIMIT) and not rep["title_clash"]:
            rep["title_clash"] = v["title"]
        for sh in mine & _shingles(v["script"]):
            counts[sh] = counts.get(sh, 0) + 1
    # phrases this script shares with 3+ recent videos = the channel's boilerplate
    w = _words(script)
    first_at = {}
    for i in range(len(w) - 2):
        first_at.setdefault(tuple(w[i:i + 3]), i)
    rep["repeated_phrases"] = [" ".join(k) for k, c in sorted(counts.items(), key=lambda kv: (-kv[1], first_at.get(kv[0], 0)))
                               if c >= 3][:8]  # most-shared first, then in script order (stable, readable)
    rep["ok"] = rep["phrase_overlap"] < PHRASE_LIMIT and not rep["opening_clash"] and not rep["title_clash"]
    return rep


def avoid_note(previous: list[dict]) -> str:
    """Extra hook instructions: the recent openings this video must not echo."""
    openings = [_first_sentence(v["script"]) for v in previous[:6] if v.get("script")]
    if not openings:
        return ""
    return ("Recent videos on this channel opened like this - the new opening must be clearly different in words and "
            "structure:\n" + "\n".join(f"- {o}" for o in openings))


# ------------------------------------------------------------ fact list

FACT_PROMPT = """You are a fact-checker for the YouTube channel "{channel}". List EVERY checkable claim in this script:
each number, amount, percentage, date, name, quote, ranking ("the biggest", "the first") and health or science claim.

SCRIPT:
{script}

For each claim give where a person can check it quickly (the specific official source: e.g. "Costco annual report 2025 (10-K), membership fees", "NHS page on sleep deprivation", "Encyclopaedia Britannica: Radium Girls") and the risk if it is wrong:
high = a number/claim in the title or hook, a health claim, or anything about a real living person; medium = other numbers and dates; low = general background.
Answer with ONLY a JSON array, in script order: [{{"claim": "...", "check": "...", "risk": "high|medium|low"}}]"""

RISKY_WORDS = re.compile(r"\b(cures?|guaranteed|always|never|100%|proven|everyone|no one|scientists agree)\b", re.I)


def fact_list(writer, script: str, channel: str) -> list[dict]:
    raw = writer._call_model(FACT_PROMPT.format(channel=channel, script=script[:14000]), 3000)
    out = []
    for item in extract_json_items(raw) or []:
        if isinstance(item, dict) and str(item.get("claim", "")).strip():
            risk = str(item.get("risk", "medium")).lower()
            out.append({"claim": str(item["claim"]).strip(), "check": str(item.get("check", "")).strip(),
                        "risk": risk if risk in ("high", "medium", "low") else "medium"})
    # absolute words that often make a claim false, whatever the writer listed
    for sent in re.split(r"(?<=[.!?])\s+", script):
        if RISKY_WORDS.search(sent) and not any(sent.strip()[:40] in f["claim"] for f in out):
            out.append({"claim": sent.strip(), "check": "Absolute wording - make sure it's really true, or soften it",
                        "risk": "medium"})
    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(out, key=lambda f: order[f["risk"]])


def save(video_dir: Path, originality_report: Optional[dict] = None, facts: Optional[list] = None,
         fact_error: str = "") -> dict:
    path = video_dir / "checks.json"
    data = {}
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
    if originality_report is not None:
        data["originality"] = originality_report
    if facts is not None:
        data["facts"] = facts
    if fact_error:
        data["fact_error"] = fact_error
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    if facts:  # also as plain text next to the video, for reading on the phone
        (video_dir / "FACTS_TO_CHECK.txt").write_text(
            "\n".join(f"[{f['risk'].upper()}] {f['claim']}\n    check: {f['check']}" for f in facts), encoding="utf-8")
    return data
