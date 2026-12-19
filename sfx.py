"""Sound effects for long videos: a soft whoosh when a new shot comes in, a small hit on big numbers.

Every sound is made here with numpy (no sound files, so nothing to license).
The track is quiet on purpose: on a 10-minute documentary the effects should
be felt, not noticed. Whooshes go only on real shot changes (the start of a
new line's picture), at most one every MIN_WHOOSH_GAP seconds; hits go on the
money / percent / date moments story_graphics.py draws, so the sound and the
pop-up land together.
"""
from __future__ import annotations

import wave
from pathlib import Path
from typing import Iterable

import numpy as np

SR = 44100
MIN_WHOOSH_GAP = 6.0
PEAK = 0.22  # loudest sample of the effects track (voice-over peaks near 0.9)


def _env(sec: float, decay: float) -> tuple[np.ndarray, np.ndarray]:
    q = np.arange(int(SR * sec)) / SR
    return q, np.exp(-q * decay)


def sounds(seed: int = 7) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    lw = int(SR * 0.45)
    nz = rng.standard_normal(lw)
    whoosh = (nz - np.convolve(nz, np.ones(14) / 14, "same")) * np.sin(np.pi * np.arange(lw) / lw) ** 2
    q, e = _env(0.9, 4.5)
    ching = (np.sin(2 * np.pi * 2093 * q) + 0.6 * np.sin(2 * np.pi * 2637 * q) + 0.4 * np.sin(2 * np.pi * 3136 * q)) * e
    q, e = _env(0.5, 9)
    hit = np.sin(2 * np.pi * (50 + 80 * np.exp(-q * 25)) * q) * e + 0.25 * rng.standard_normal(len(q)) * np.exp(-q * 45)
    q, e = _env(0.12, 30)
    pop = np.sin(2 * np.pi * (500 + 800 * q / 0.12) * q) * e
    q, e = _env(0.3, 14)
    stamp = np.sin(2 * np.pi * (70 + 120 * np.exp(-q * 30)) * q) * e + 0.4 * rng.standard_normal(len(q)) * np.exp(-q * 40)
    out = {"whoosh": whoosh, "ching": ching, "hit": hit, "pop": pop, "stamp": stamp}
    return {k: (v / (np.abs(v).max() + 1e-9)).astype(np.float32) for k, v in out.items()}


KIND_SOUND = {"money": ("ching", 0.8), "percent": ("pop", 0.9), "date": ("stamp", 0.8)}


def plan(shot_starts: Iterable[float], moments: Iterable[dict], total: float) -> list[tuple[float, str, float]]:
    """[(second, sound, loudness 0-1)] - whooshes just before shot changes, hits on number moments."""
    events, last = [], -MIN_WHOOSH_GAP
    for t in sorted(shot_starts):
        if 0.5 < t < total - 0.5 and t - last >= MIN_WHOOSH_GAP:
            events.append((max(0.0, t - 0.25), "whoosh", 0.7))  # the whoosh peaks as the picture changes
            last = t
    for mo in moments:
        name, amp = KIND_SOUND.get(mo.get("kind"), ("hit", 0.7))
        if 0 <= mo["start"] < total:
            events.append((float(mo["start"]), name, amp))
    return sorted(events)


def render(events: list[tuple[float, str, float]], total: float) -> np.ndarray:
    lib = sounds()
    n = int(SR * total)
    out = np.zeros(n, np.float32)
    for at, name, amp in events:
        sig = lib[name]
        s = int(at * SR)
        if 0 <= s < n:
            e = min(n, s + len(sig))
            out[s:e] += amp * sig[: e - s]
    m = np.abs(out).max()
    return out * (PEAK / m) if m > 0 else out


def write_wav(samples: np.ndarray, path: Path) -> Path:
    data = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path


def build_track(shot_starts: list[float], words: list[dict], total: float, out: Path) -> int:
    """Writes the effects track (WAV) and returns how many effects it has (0 = nothing written)."""
    try:
        from story_graphics import find_moments

        moments = find_moments([{"word": w.get("text", w.get("word", "")), "start": w["start"], "end": w["end"]}
                                for w in words]) if words else []
    except Exception:
        moments = []
    events = plan(shot_starts, moments, total)
    if not events:
        return 0
    write_wav(render(events, total), out)
    return len(events)
