"""YouTube 2026-2027 compliance & growth policy gate for autopost.

Enforces pre-upload guardrails across all 3 channels:
  - Blocks macabre/distressing/shock titles and banned emojis (🔪, 🩸, ☠).
  - Blocks actionable AI financial or medical advice claims.
  - Caps Shorts per channel per day (default: 2) while permitting long-form uploads.
  - Enforces cross-channel stagger (>= 30 minutes between uploads across channels).
  - Prevents duplicate opening templates on the same channel on the same day
    (protects against YouTube's repetitious / inauthentic content YPP flags).
  - Resolves containsSyntheticMedia under YouTube's May 2026 rules (False by default
    for stylized animations/illustrations unless a spec explicitly opts in).
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from typing import Any

MAX_SHORTS_PER_DAY = 2
MAX_LONGS_PER_DAY = 1
MIN_CROSS_CHANNEL_STAGGER_MINUTES = 30
MAX_TITLE_LEN = 100

BANNED_EMOJIS = ("🔪", "🩸", "☠", "☠️", "⚰", "⚰️", "🪦", "💀")

# Macabre / distressing / shock patterns that trigger limited ads or Shorts suppression
MACABRE_PATTERNS = (
    re.compile(r"\b(body\s+rot|rot\s+to\s+keep|corpse|mutilat|dismember|decapitat|tortur|slaughter|gory|gruesome)\b", re.I),
    re.compile(r"\b(suicide|self[\s-]?harm|kill\s+yourself|cut\s+yourself)\b", re.I),
    re.compile(r"\b(awake\s+for\s+the\s+whole\s+surgery|scalpel\s+cut)\b", re.I),
)

# Actionable financial / medical advice claims (disclaimers like "Not financial advice" are stripped first)
DISCLAIMER_RE = re.compile(r"\bnot\s+(a\s+)?(financial|investment|medical|legal|health)\s+advice\b", re.I)

FINANCIAL_ADVICE_PATTERNS = (
    re.compile(r"\b(buy\s+this\s+stock|invest\s+all\s+your|guaranteed\s+returns?|get\s+rich\s+quick|financial\s+advice\s*:|must\s+buy\s+crypto)\b", re.I),
)

MEDICAL_ADVICE_PATTERNS = (
    re.compile(r"\b(stop\s+taking\s+your\s+(meds|medication|prescription)|cures?\s+cancer\s+overnight|miracle\s+cure\s+for|replace\s+your\s+doctor|medical\s+advice\s*:)\b", re.I),
)


@dataclass
class PolicyReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", re.sub(r"#\S+", "", title.lower()))


def synthetic_media_flag(spec: dict[str, Any] | Any) -> bool:
    """Return YouTube containsSyntheticMedia flag under May 2026 rules.

    Stylized animations, diagrams, and clearly non-photorealistic illustrations
    default to False. Specs depicting realistic altered likenesses, deepfakes,
    or realistic fabricated footage must set CONTAINS_SYNTHETIC_MEDIA = True.
    """
    if isinstance(spec, dict):
        if "CONTAINS_SYNTHETIC_MEDIA" in spec:
            return bool(spec["CONTAINS_SYNTHETIC_MEDIA"])
        up = spec.get("UPLOAD") or {}
        if "containsSyntheticMedia" in up:
            return bool(up["containsSyntheticMedia"])
        return False
    if hasattr(spec, "CONTAINS_SYNTHETIC_MEDIA"):
        return bool(getattr(spec, "CONTAINS_SYNTHETIC_MEDIA"))
    up = getattr(spec, "UPLOAD", {}) or {}
    if isinstance(up, dict) and "containsSyntheticMedia" in up:
        return bool(up["containsSyntheticMedia"])
    return False


def opening_template(spec: dict[str, Any] | Any) -> str:
    """Extract a concrete opening visual template identifier for diversity checks."""
    scenes = spec.get("SCENES") if isinstance(spec, dict) else getattr(spec, "SCENES", None)
    if isinstance(scenes, (list, tuple)) and scenes:
        first = scenes[0]
        if isinstance(first, dict) and first.get("kind"):
            kind = str(first["kind"])
            if kind == "cinematic" and first.get("image"):
                return f"cinematic:{first['image']}"
            if kind == "footage" and first.get("src"):
                return f"footage:{first['src']}"
            return kind
    # 3D GLSL / HUD simulation engines may declare HUD, OPENING_TEMPLATE, TEMPLATE, ENGINE, or MODE
    getter = spec.get if isinstance(spec, dict) else lambda k, d=None: getattr(spec, k, d)
    explicit = getter("OPENING_TEMPLATE") or getter("TEMPLATE") or getter("MODE")
    if explicit:
        return str(explicit)
    hud = getter("HUD")
    if hud:
        return f"sim:{str(hud).strip().lower()}"
    return "custom"


def check_spec_visual_pacing(spec: dict[str, Any] | Any, *, is_long: bool = False) -> PolicyReport:
    """Flag static text-card Shorts or specs missing visual motion."""
    rep = PolicyReport()
    if is_long:
        return rep
    scenes = spec.get("SCENES") if isinstance(spec, dict) else getattr(spec, "SCENES", None)
    if not isinstance(scenes, (list, tuple)) or not scenes:
        return rep
    static_kinds = {"statement", "card", "quote", "list", "facts"}
    kinds = [str(s.get("kind", "")).lower() for s in scenes if isinstance(s, dict)]
    if kinds and all(k in static_kinds for k in kinds):
        rep.errors.append(
            "All Short scenes use static text-card templates (inauthentic/repetitive YPP risk); "
            "use cinematic/simulation visuals."
        )
    return rep


def check_item_content(
    title: str,
    description: str,
    *,
    channel: str = "",
    allow_chapters_placeholder: bool = False,
    tags: list[str] | None = None,
) -> PolicyReport:
    """Validate a single video's title, description, and tags against 2026-2027 compliance rules."""
    rep = PolicyReport()
    prefix = f"[{channel}] " if channel else ""

    if not title or not title.strip():
        rep.errors.append(f"{prefix}Title is empty.")
        return rep

    if not description or not description.strip():
        rep.errors.append(f"{prefix}Description is empty (required for YPP metadata completeness): {title!r}")

    if tags is not None and len(tags) == 0:
        rep.warnings.append(f"{prefix}Tags list is empty: {title!r}")

    if len(title) > MAX_TITLE_LEN:
        rep.errors.append(f"{prefix}Title exceeds {MAX_TITLE_LEN} chars ({len(title)}): {title!r}")

    if re.search(r"[<>]", title + (description or "")):
        rep.errors.append(f"{prefix}YouTube forbids '<' or '>' in title/description: {title!r}")

    for emoji in BANNED_EMOJIS:
        if emoji in title:
            rep.errors.append(f"{prefix}Banned macabre/shock emoji {emoji!r} in title: {title!r}")

    for pat in MACABRE_PATTERNS:
        m = pat.search(title)
        if m:
            rep.errors.append(f"{prefix}Distressing/macabre phrase {m.group(0)!r} in title: {title!r}")

    cleaned = DISCLAIMER_RE.sub("", f"{title}\n{description or ''}")
    for pat in FINANCIAL_ADVICE_PATTERNS:
        m = pat.search(cleaned)
        if m:
            rep.errors.append(f"{prefix}Actionable financial advice phrase {m.group(0)!r} in: {title!r}")

    for pat in MEDICAL_ADVICE_PATTERNS:
        m = pat.search(cleaned)
        if m:
            rep.errors.append(f"{prefix}Actionable medical advice phrase {m.group(0)!r} in: {title!r}")

    if not allow_chapters_placeholder and "{CHAPTERS}" in (description or ""):
        rep.errors.append(f"{prefix}Unresolved '{{CHAPTERS}}' placeholder still in description: {title!r}")

    return rep


def validate_schedule(
    videos: list[dict[str, Any]],
    *,
    now: dt.datetime | None = None,
    only_future: bool = False,
    max_shorts_per_day: int = MAX_SHORTS_PER_DAY,
    max_longs_per_day: int = MAX_LONGS_PER_DAY,
    min_stagger_minutes: int = MIN_CROSS_CHANNEL_STAGGER_MINUTES,
    focus_channel: str | None = None,
) -> PolicyReport:
    """Validate an entire scheduled queue for compliance, caps, stagger, and template diversity.

    Each item in `videos` should contain:
      - channel: str
      - at: datetime (timezone-aware)
      - long: bool
      - up: {"title": str, "description": str, ...}
      - opening_template (optional): str
    If `only_future=True` and `now` is provided, past items (already uploaded before `now`)
    are skipped for schedule/content errors so historical log entries don't block new runs.
    """
    rep = PolicyReport()
    active: list[dict[str, Any]] = []
    seen_titles: set[tuple[str, str]] = set()

    for v in sorted(videos, key=lambda x: x["at"]):
        ch = v["channel"]
        up = v["up"]
        title = up["title"]
        desc = up.get("description", "")
        key = (ch, norm_title(title))
        if key in seen_titles:
            rep.errors.append(f"[{ch}] Duplicate title in queue: {title!r}")
        seen_titles.add(key)

        if only_future and now is not None and v["at"] < now:
            continue
        active.append(v)

        if focus_channel and ch != focus_channel:
            rep.errors.append(
                f"[{ch}] Channel is frozen during 90-day {focus_channel!r} focus sprint: {title!r}"
            )

        item_rep = check_item_content(
            title,
            desc,
            channel=ch,
            allow_chapters_placeholder=True,
            tags=up.get("tags"),
        )
        rep.errors.extend(item_rep.errors)
        rep.warnings.extend(item_rep.warnings)

    # 1. Per-channel daily caps (Shorts <= 2/day, Longs <= 1/day)
    shorts_per_day: dict[tuple[str, dt.date], int] = {}
    longs_per_day: dict[tuple[str, dt.date], int] = {}
    templates_per_day: dict[tuple[str, dt.date], dict[str, str]] = {}

    for v in active:
        ch = v["channel"]
        day = v["at"].date()
        k = (ch, day)
        is_long = bool(v.get("long"))
        if is_long:
            longs_per_day[k] = longs_per_day.get(k, 0) + 1
            if longs_per_day[k] > max_longs_per_day:
                rep.errors.append(f"[{ch}] Exceeds {max_longs_per_day} long-form/day on {day} ({longs_per_day[k]} scheduled)")
        else:
            shorts_per_day[k] = shorts_per_day.get(k, 0) + 1
            if shorts_per_day[k] > max_shorts_per_day:
                rep.errors.append(f"[{ch}] Exceeds {max_shorts_per_day} Shorts/day on {day} ({shorts_per_day[k]} scheduled)")

            tmpl = v.get("opening_template")
            if tmpl:
                day_tmpls = templates_per_day.setdefault(k, {})
                if tmpl in day_tmpls:
                    rep.errors.append(
                        f"[{ch}] Duplicate opening template {tmpl!r} on {day}: "
                        f"{day_tmpls[tmpl]!r} and {v['up']['title']!r}"
                    )
                else:
                    day_tmpls[tmpl] = v["up"]["title"]

    # 2. Cross-channel stagger (>= min_stagger_minutes between uploads on different channels)
    for a, b in zip(active, active[1:]):
        if a["channel"] != b["channel"]:
            gap_min = abs((b["at"] - a["at"]).total_seconds()) / 60.0
            if gap_min < min_stagger_minutes:
                rep.errors.append(
                    f"Cross-channel stagger too tight ({gap_min:.0f}m < {min_stagger_minutes}m): "
                    f"{a['channel']} @ {a['at']:%Y-%m-%d %H:%M} vs {b['channel']} @ {b['at']:%Y-%m-%d %H:%M}"
                )

    return rep
