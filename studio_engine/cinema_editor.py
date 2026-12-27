"""Deep Field44 Cinema Documentary Editor Engine (Zero-PowerPoint Pipeline).

Replaces coded slideshow templates with a real documentary editing stack:
  - 100% real 1080p moving B-roll clips & 2.5D cinema plates (cutting every 2.5-4.5s)
  - Unified moody cinema color grading + 35mm film grain + soft lens vignette
  - Lemmino / Fern / Vox style minimal typography & translucent live HUD overlays (EEG, ECG, Timeline)
  - Real multi-track audio mixer: expressive narration + dark atmospheric drone (-20 dB) +
    automatic silence drops + sub-bass booms, risers, whooshes, heartbeats & clock ticks + -14 LUFS loudness.
"""
from __future__ import annotations

import asyncio
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np
import skia
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "studio_assets"
FONTS_DIR = ASSETS / "fonts"
SFX_DIR = ASSETS / "sfx"
MUSIC_DIR = ASSETS / "music"
OVERLAYS_DIR = ASSETS / "overlays"
CLIPS_DIR = ASSETS / "clips"

W, H, FPS = 1280, 720, 30
OUT_W, OUT_H = 1920, 1080
SR = 48000

# ------------------------------------------------------------------ Font & Texture Cache
_TYPEFACES: dict[str, skia.Typeface] = {}
_OVERLAY_IMGS: dict[str, skia.Image] = {}


def _load_typeface(name: str) -> skia.Typeface:
    if name not in _TYPEFACES:
        mapping = {
            "display": "BebasNeue-Regular.ttf",
            "title": "Montserrat-Black.ttf",
            "bold": "Montserrat-Bold.ttf",
            "body": "Inter-Medium.ttf",
            "ui": "Inter-Bold.ttf",
            "mono": "JetBrainsMono-Bold.ttf",
        }
        p = FONTS_DIR / mapping.get(name, name)
        if p.exists():
            _TYPEFACES[name] = skia.Typeface.MakeFromFile(str(p))
        else:
            _TYPEFACES[name] = skia.Typeface("Arial", skia.FontStyle.Bold())
    return _TYPEFACES[name]


def font(style: str, size: float) -> skia.Font:
    f = skia.Font(_load_typeface(style), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def color_int(hex_s: str, alpha: float = 1.0) -> int:
    s = hex_s.lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    a = int(max(0.0, min(1.0, alpha)) * 255)
    return skia.ColorSetARGB(a, r, g, b)


def draw_text(
    c: skia.Canvas,
    txt: str,
    x: float,
    y: float,
    style: str,
    size: float,
    col: str = "#FFFFFF",
    alpha: float = 1.0,
    align: str = "c",
    shadow: float = 10.0,
) -> float:
    f = font(style, size)
    w = f.measureText(txt)
    tx = x - w / 2.0 if align == "c" else (x - w if align == "r" else x)
    if shadow > 0:
        off = max(2.0, shadow * 0.25)
        c.drawString(txt, tx + off * 0.5, y + off, f, skia.Paint(Color=color_int("#000000", alpha * 0.72), AntiAlias=True))
    c.drawString(txt, tx, y, f, skia.Paint(Color=color_int(col, alpha), AntiAlias=True))
    return w


def wrap_text(txt: str, style: str, size: float, max_w: float) -> list[str]:
    f = font(style, size)
    words = txt.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if cur and f.measureText(cand) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def load_overlay(name: str) -> skia.Image | None:
    if name not in _OVERLAY_IMGS:
        p = OVERLAYS_DIR / name
        if not p.exists():
            return None
        arr = np.asarray(Image.open(p).convert("RGBA"))
        _OVERLAY_IMGS[name] = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
    return _OVERLAY_IMGS[name]


# ------------------------------------------------------------------ Voice Synthesis (Edge Neural + Trim)
async def _edge_tts_to_mp3(text: str, mp3_path: Path, voice: str, rate: str, pitch: str) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(mp3_path))


def read_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if ch == 2:
            raw = 0.5 * (raw[0::2] + raw[1::2])
    return raw


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if ch == 2:
            return raw.reshape(-1, 2)
        return np.stack([raw, raw], axis=1)


def synth_voice_line(text: str, out_wav: Path, voice: str = "en-GB-RyanNeural", rate: str = "+1%", pitch: str = "+0Hz") -> np.ndarray:
    import time

    if not out_wav.exists() or out_wav.stat().st_size < 1000:
        if not voice.startswith("kokoro:"):
            mp3_tmp = out_wav.with_suffix(".mp3")
            voices_to_try = [voice]
            for alt in ("en-GB-RyanNeural", "en-US-ChristopherNeural", "en-US-GuyNeural"):
                if alt not in voices_to_try:
                    voices_to_try.append(alt)
            last_err = None
            for v_try in voices_to_try:
                for attempt in range(2):
                    try:
                        time.sleep(0.35)
                        asyncio.run(_edge_tts_to_mp3(text, mp3_tmp, voice=v_try, rate=rate, pitch=pitch))
                        subprocess.run(
                            [
                                "ffmpeg", "-y", "-i", str(mp3_tmp),
                                "-af", "silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB",
                                "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav),
                            ],
                            capture_output=True,
                            check=True,
                        )
                        mp3_tmp.unlink(missing_ok=True)
                        return read_wav_mono(out_wav)
                    except Exception as exc:
                        last_err = exc
                        mp3_tmp.unlink(missing_ok=True)
                        time.sleep(1.0)
            # Only fall back to Kokoro if models are actually downloaded locally
            shorts_eng = ROOT / "shorts_src" / "engine"
            if str(shorts_eng) not in sys.path:
                sys.path.insert(0, str(shorts_eng))
            import kokoro_voice

            if not kokoro_voice.available():
                raise RuntimeError(f"Edge TTS failed ({last_err}) and local Kokoro models not installed.")
        else:
            shorts_eng = ROOT / "shorts_src" / "engine"
            if str(shorts_eng) not in sys.path:
                sys.path.insert(0, str(shorts_eng))
            import kokoro_voice

        k_voice = voice.split(":", 1)[1] if voice.startswith("kokoro:") else "bm_george"
        pcm, _words = kokoro_voice.line(text, k_voice, 1.0, SR, out_wav.parent / "kokoro_cache")
        pcm = np.clip(pcm, -0.98, 0.98)
        with wave.open(str(out_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes((pcm * 32767.0).astype(np.int16).tobytes())
        return pcm.astype(np.float32)
    return read_wav_mono(out_wav)


# ------------------------------------------------------------------ Streaming Video Frame Cache (Real 1080p B-Roll)
class ClipReader:
    """Extracts & caches clip frames at 30fps on demand via fast ffmpeg jpg cache (1280x720 scaled cleanly to 1920x1080)."""

    def __init__(self, cache_root: Path):
        self.cache_root = cache_root
        self.cache_root.mkdir(parents=True, exist_ok=True)
        self._frame_lists: dict[str, list[Path]] = {}
        self._last_img: dict[str, tuple[int, skia.Image]] = {}
        self._still_cache: dict[str, skia.Image] = {}

    def _resolve_media(self, rel_or_abs: str, ep_dir: Path) -> Path:
        p = Path(rel_or_abs)
        if p.is_absolute() and p.exists():
            return p
        for base in (ep_dir, CLIPS_DIR, ASSETS, ROOT):
            cand = (base / rel_or_abs).resolve()
            if cand.exists():
                return cand
        raise FileNotFoundError(f"Media not found: {rel_or_abs}")

    def get_frame(self, media_ref: str, ep_dir: Path, sec: float) -> skia.Image:
        path = self._resolve_media(media_ref, ep_dir)
        if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            key = str(path)
            if key not in self._still_cache:
                arr = np.asarray(Image.open(path).convert("RGBA"))
                self._still_cache[key] = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
            return self._still_cache[key]

        # Video clip -> extract once into lightweight 30fps jpeg cache
        key = str(path)
        if key not in self._frame_lists:
            fdir = self.cache_root / f"{path.parent.name}_{path.stem}"
            fdir.mkdir(parents=True, exist_ok=True)
            existing = sorted(fdir.glob("f_*.jpg"))
            if len(existing) < 30:
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-i", str(path),
                        "-vf", "fps=30,scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
                        "-q:v", "4", str(fdir / "f_%04d.jpg"),
                    ],
                    capture_output=True,
                    check=True,
                )
                existing = sorted(fdir.glob("f_*.jpg"))
            self._frame_lists[key] = existing

        frames = self._frame_lists[key]
        # Ping-pong loop cleanly if shot exceeds clip length (zero jarring jump-cut!)
        n = len(frames)
        raw_idx = int(max(0.0, sec) * FPS)
        period = max(1, 2 * (n - 1))
        pos = raw_idx % period
        idx = pos if pos < n else (period - pos)

        cached = self._last_img.get(key)
        if cached and cached[0] == idx:
            return cached[1]
        arr = np.asarray(Image.open(frames[idx]).convert("RGBA"))
        im = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
        self._last_img[key] = (idx, im)
        return im


# ------------------------------------------------------------------ Cinema Color Grade + Live Motion HUDs
# Moody documentary teal-shadow / clean contrast color matrix (subtle, unifies all mixed B-roll)
CINEMA_GRADE = skia.ColorFilters.Matrix([
    1.04, -0.02, -0.02, 0.0, -0.015,
    -0.01, 1.03,  0.01, 0.0, -0.010,
    -0.02,  0.02, 1.08, 0.0,  0.005,
    0.0,   0.0,   0.0,  1.0,  0.0,
])


def draw_live_hud(c: skia.Canvas, hud: dict[str, Any], t_scene: float, t_global: float) -> None:
    """Translucent Lemmino/Fern-style scientific motion graphics floating cleanly over real footage."""
    kind = hud.get("type", "telemetry")
    accent = hud.get("accent", "#E5B84B")
    fade = min(1.0, t_scene / 0.35)

    if kind == "timeline":
        # Sleek bottom-left to right documentary time progression bar (e.g. HOUR 0 -> HOUR 264)
        labels = hud.get("steps", ["HR 24", "HR 72", "DAY 7", "DAY 11"])
        active_idx = int(hud.get("active", 0))
        x0, x1, y = 76, W - 76, 60
        # Glass strip
        c.drawRoundRect(
            skia.Rect.MakeXYWH(52, 30, W - 104, 54), 8, 8,
            skia.Paint(Color=color_int("#070B14", 0.64 * fade), AntiAlias=True),
        )
        # Base rail
        rail_p = skia.Paint(Color=color_int("#FFFFFF", 0.22 * fade), StrokeWidth=2.5, Style=skia.Paint.kStroke_Style, AntiAlias=True)
        c.drawLine(x0, y, x1, y, rail_p)
        n = max(1, len(labels) - 1)
        prog = min(1.0, (active_idx + min(1.0, t_scene / 6.0) * 0.35) / n)
        fill_p = skia.Paint(Color=color_int(accent, 0.94 * fade), StrokeWidth=3, Style=skia.Paint.kStroke_Style, AntiAlias=True)
        c.drawLine(x0, y, x0 + (x1 - x0) * prog, y, fill_p)
        for i, lbl in enumerate(labels):
            px = x0 + (x1 - x0) * (i / n)
            is_on = i <= active_idx
            c.drawCircle(px, y, 5.5 if is_on else 4, skia.Paint(Color=color_int(accent if is_on else "#64748B", fade), AntiAlias=True))
            draw_text(c, lbl, px, y - 12, "mono", 13, "#FFFFFF" if is_on else "#94A3B8", fade, "c", shadow=0)

    elif kind in ("eeg", "ecg"):
        # Translucent live animated brainwave/ECG scientific monitor card (top-right)
        bx, by, bw, bh = W - 380, 50, 330, 118
        c.drawRoundRect(
            skia.Rect.MakeXYWH(bx, by, bw, bh), 10, 10,
            skia.Paint(Color=color_int("#060B15", 0.72 * fade), AntiAlias=True),
        )
        border_p = skia.Paint(Color=color_int(accent, 0.45 * fade), StrokeWidth=1.5, Style=skia.Paint.kStroke_Style, AntiAlias=True)
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 10, 10, border_p)
        draw_text(c, hud.get("label", "PREFRONTAL EEG · LIVE"), bx + 14, by + 22, "mono", 13, accent, fade, "l", shadow=0)
        if hud.get("value"):
            draw_text(c, hud["value"], bx + bw - 14, by + 22, "mono", 14, "#FFFFFF", fade, "r", shadow=0)

        # Animated live waveform
        path = skia.Path()
        pts = 80
        cy = by + 74
        stress = float(hud.get("stress", 1.0))
        for i in range(pts):
            u = i / (pts - 1)
            px = bx + 14 + u * (bw - 28)
            ph = u * 16.0 - t_global * (4.5 + 2.5 * stress)
            if kind == "ecg":
                cyc = (u * 3.0 - t_global * 1.15) % 1.0
                if 0.44 < cyc < 0.47:
                    dy = -28 * stress
                elif 0.47 <= cyc < 0.50:
                    dy = 15 * stress
                elif 0.52 < cyc < 0.60:
                    dy = -7 * math.sin((cyc - 0.52) / 0.08 * math.pi)
                else:
                    dy = 1.5 * math.sin(ph)
            else:
                dy = (
                    11.0 * math.sin(ph * 1.1)
                    + 7.5 * math.sin(ph * 2.9 + 1.3) * stress
                    + 4.5 * math.cos(ph * 6.3) * stress
                )
            py = cy + dy
            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        glow_p = skia.Paint(Color=color_int(accent, 0.28 * fade), StrokeWidth=5.5, Style=skia.Paint.kStroke_Style, AntiAlias=True)
        c.drawPath(path, glow_p)
        line_p = skia.Paint(Color=color_int(accent, 0.96 * fade), StrokeWidth=2.0, Style=skia.Paint.kStroke_Style, AntiAlias=True)
        c.drawPath(path, line_p)

    elif kind == "stat_card":
        # Sleek glassmorphic documentary metric callout (bottom-left — zero opaque white boxes!)
        bx, by, bw, bh = 56, H - 175, 410, 104
        c.drawRoundRect(
            skia.Rect.MakeXYWH(bx, by, bw, bh), 10, 10,
            skia.Paint(Color=color_int("#060A14", 0.74 * fade), AntiAlias=True),
        )
        c.drawRect(skia.Rect.MakeXYWH(bx, by + 10, 4, bh - 20), skia.Paint(Color=color_int(accent, fade)))
        draw_text(c, hud.get("kicker", "CLINICAL DATA"), bx + 18, by + 26, "mono", 13, accent, fade, "l", shadow=0)
        draw_text(c, hud.get("big", "72 HOURS"), bx + 18, by + 68, "display", 46, "#FFFFFF", fade, "l", shadow=3)
        if hud.get("sub"):
            draw_text(c, hud["sub"], bx + 18, by + 91, "body", 14, "#CBD5E1", fade, "l", shadow=0)


# ------------------------------------------------------------------ Multi-Track Cinema Audio Mixer
def mix_cinema_audio(
    segments: list[dict[str, Any]],
    total_sec: float,
    drone_name: str,
    out_wav: Path,
) -> None:
    n_samples = int(math.ceil(total_sec * SR)) + SR
    mix = np.zeros((n_samples, 2), dtype=np.float32)

    # 1. Load & loop dark atmospheric documentary drone at -20 dB (0.11 linear)
    drone_path = MUSIC_DIR / drone_name
    drone_env = np.ones(n_samples, dtype=np.float32) * 0.13
    # Smooth intro fade-in and ending fade-out
    fi = min(n_samples, int(1.8 * SR))
    drone_env[:fi] *= np.linspace(0.0, 1.0, fi)
    fo = min(n_samples, int(2.5 * SR))
    drone_env[-fo:] *= np.linspace(1.0, 0.0, fo)

    # Apply dramatic silence drops right before reveal segments!
    for seg in segments:
        if seg.get("silence_drop"):
            s_end = int(seg["start"] * SR)
            s_start = max(0, s_end - int(0.65 * SR))
            ramp = int(0.08 * SR)
            if s_end > s_start + ramp:
                drone_env[s_start : s_start + ramp] *= np.linspace(1.0, 0.0, ramp)
                drone_env[s_start + ramp : s_end] = 0.0

    if drone_path.exists():
        d_raw = read_wav_stereo(drone_path)
        reps = int(math.ceil(n_samples / len(d_raw)))
        d_full = np.tile(d_raw, (reps, 1))[:n_samples]
        mix += d_full * drone_env[:, None]

    # 2. Place voice tracks + per-segment / per-cut SFX cleanly
    sfx_cache: dict[str, np.ndarray] = {}

    def add_sfx(name: str, at_sec: float, gain: float = 0.55) -> None:
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            return
        if name not in sfx_cache:
            sfx_cache[name] = read_wav_stereo(p)
        clip = sfx_cache[name]
        st = max(0, int(at_sec * SR))
        en = min(n_samples, st + len(clip))
        if en > st:
            mix[st:en] += clip[: en - st] * gain

    for idx, seg in enumerate(segments):
        # Voiceover (centered, crisp presence)
        v = seg["voice_pcm"]
        st = int(seg["voice_start"] * SR)
        en = min(n_samples, st + len(v))
        if en > st:
            mix[st:en, 0] += v[: en - st] * 0.92
            mix[st:en, 1] += v[: en - st] * 0.92

        # Segment entrance SFX (sub_boom, whoosh_deep, heartbeat_pulse, clock_tick, etc.)
        if seg.get("sfx"):
            add_sfx(seg["sfx"], seg["start"], gain=float(seg.get("sfx_gain", 0.48)))
        elif idx > 0:
            add_sfx("whoosh_fast", max(0.0, seg["start"] - 0.14), gain=0.22)

        # Optional tension riser leading INTO the next dramatic reveal
        if seg.get("riser_to_end"):
            add_sfx("riser_tension", max(0.0, seg["end"] - 3.15), gain=0.32)

        # Subtle rhythmic clock ticks or heartbeats during tension scenes
        if seg.get("pulse_sfx"):
            step = float(seg.get("pulse_every", 1.2))
            tp = seg["start"] + 0.4
            while tp < seg["end"] - 0.5:
                add_sfx(seg["pulse_sfx"], tp, gain=float(seg.get("pulse_gain", 0.20)))
                tp += step

        # Subtle air whoosh on internal B-roll cuts
        for cut_t in seg.get("internal_cut_times", []):
            add_sfx("whoosh_fast", max(0.0, cut_t - 0.12), gain=0.14)

    # Soft limiter & write stereo WAV
    mix = np.tanh(mix * 1.05) * 0.95
    interleaved = np.empty(mix.shape[0] * 2, dtype=np.int16)
    interleaved[0::2] = (mix[:, 0] * 32767.0).astype(np.int16)
    interleaved[1::2] = (mix[:, 1] * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())


# ------------------------------------------------------------------ Episode Renderer
def render_episode(ep_dir: Path, spec: dict[str, Any]) -> Path:
    ep_dir.mkdir(parents=True, exist_ok=True)
    work = ep_dir / "_build"
    work.mkdir(exist_ok=True)
    voice_dir = work / "voice"
    voice_dir.mkdir(exist_ok=True)

    voice_name = spec.get("voice", "en-US-AndrewMultilingualNeural")
    voice_rate = spec.get("voice_rate", "+2%")
    voice_pitch = spec.get("voice_pitch", "-2Hz")
    drone_name = spec.get("drone", "dark_science_drone.wav")

    # 1. Synthesize all spoken narration beats & build exact cinema timeline
    print("[1/4] Synthesizing expressive narration...")
    timeline: list[dict[str, Any]] = []
    cur_t = 0.0
    for i, sc in enumerate(spec["scenes"]):
        lead = float(sc.get("lead", 0.25 if i > 0 else 0.35))
        tail = float(sc.get("tail", 0.35))
        if sc.get("silence_drop"):
            lead = max(lead, 0.55)
        pcm = synth_voice_line(sc["narration"], voice_dir / f"s{i:02d}.wav", voice=voice_name, rate=voice_rate, pitch=voice_pitch)
        v_dur = len(pcm) / SR
        dur = max(float(sc.get("min_dur", 3.0)), lead + v_dur + tail)

        # Compute internal B-roll cut timestamps (switching clips every ~3-4s!)
        shots = sc["shots"]
        n_shots = len(shots)
        cut_times: list[float] = []
        acc = 0.0
        resolved_shots = []
        for si, sh in enumerate(shots):
            sd = float(sh.get("dur", dur / n_shots))
            resolved_shots.append({**sh, "_start": acc, "_dur": sd})
            if si > 0:
                cut_times.append(cur_t + acc)
            acc += sd
        # Stretch last shot to cleanly fill scene end
        if resolved_shots:
            resolved_shots[-1]["_dur"] = max(resolved_shots[-1]["_dur"], dur - resolved_shots[-1]["_start"])

        timeline.append({
            **sc,
            "idx": i,
            "start": cur_t,
            "end": cur_t + dur,
            "dur": dur,
            "voice_start": cur_t + lead,
            "voice_pcm": pcm,
            "resolved_shots": resolved_shots,
            "internal_cut_times": cut_times,
        })
        cur_t += dur

    total_sec = cur_t
    print(f"      {len(timeline)} documentary scenes, {total_sec:.1f}s ({total_sec/60:.2f} min)")

    # 2. Mix multi-track cinema audio (Voice + Atmospheric Drone + Silence Drops + SFX)
    print("[2/4] Mixing multi-track cinema sound design...")
    raw_audio = work / "mix_raw.wav"
    norm_audio = work / "mix_norm.wav"
    mix_cinema_audio(timeline, total_sec, drone_name, raw_audio)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_audio),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
            "-ar", str(SR), "-ac", "2", str(norm_audio),
        ],
        capture_output=True,
        check=True,
    )

    # 3. Render 720p Skia canvas -> FFmpeg SIMD cinema color grade + film grain + 1080p Lanczos upscale (15x faster!)
    print("[3/4] Rendering cinema frames & encoding 1080p H.264...")
    reader = ClipReader(work / "clip_cache")
    vignette = load_overlay("cinema_vignette.png")

    out_mp4 = ep_dir / "final.mp4"
    ff_cmd = [
        "ffmpeg", "-y", "-loglevel", "warning",
        "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(norm_audio),
        "-vf", f"scale={OUT_W}:{OUT_H}:flags=lanczos,eq=contrast=1.06:saturation=1.07:brightness=-0.015,colorbalance=rs=-0.025:gs=0.005:bs=0.04,noise=alls=4:allf=t+u",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(out_mp4),
    ]
    ff_log = work / "ffmpeg.log"
    ff_err_f = open(ff_log, "wb")
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=ff_err_f)
    assert proc.stdin is not None

    surface = skia.Surface(W, H)
    total_frames = int(math.ceil(total_sec * FPS))
    seg_ptr = 0

    for fi in range(total_frames):
        T = fi / FPS
        while seg_ptr + 1 < len(timeline) and T >= timeline[seg_ptr]["end"]:
            seg_ptr += 1
        seg = timeline[seg_ptr]
        t_s = T - seg["start"]

        # Pick active shot within scene
        sh = seg["resolved_shots"][-1]
        for cand in seg["resolved_shots"]:
            if t_s < cand["_start"] + cand["_dur"]:
                sh = cand
                break
        t_cut = max(0.0, t_s - sh["_start"])
        d_cut = max(0.1, sh["_dur"])

        c = surface.getCanvas()
        c.clear(color_int("#04070E"))

        # Layer 1 + 2: Moving B-Roll / 2.5D Plate + Unified Cinema Grade + Smooth Ken Burns
        im = reader.get_frame(sh["src"], ep_dir, float(sh.get("t0", 0.0)) + t_cut * float(sh.get("speed", 1.0)))
        u = min(1.0, t_cut / d_cut)
        base_z = float(sh.get("zoom", 1.05))
        motion = sh.get("motion", "push")
        z_mul = (1.0 + 0.065 * u) if motion == "push" else (1.07 - 0.055 * u)
        pan_x = (u - 0.5) * 0.04 if motion == "pan_r" else ((0.5 - u) * 0.04 if motion == "pan_l" else 0.0)
        fx, fy = sh.get("focus", (0.5, 0.5))
        fx = max(0.15, min(0.85, fx + pan_x))
        z = max(W / im.width(), H / im.height()) * base_z * z_mul
        iw, ih = im.width() * z, im.height() * z
        # Gentle organic handheld breathing (micro-drift, zero snap-glitch)
        drift_x = 3.5 * math.sin(T * 0.9)
        drift_y = 2.5 * math.cos(T * 0.7)
        ix = min(0.0, max(W - iw, W / 2.0 - iw * fx)) + drift_x
        iy = min(0.0, max(H - ih, H / 2.0 - ih * fy)) + drift_y
        c.drawImageRect(im, skia.Rect.MakeXYWH(ix, iy, iw, ih), skia.SamplingOptions(skia.FilterMode.kLinear))

        # Dark cinematic mood dim + edge readability gradients
        dim = float(seg.get("dim", 0.34))
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=color_int("#04070E", dim)))
        g_top = skia.GradientShader.MakeLinear([(0, 0), (0, 150)], [color_int("#03050B", 0.65), color_int("#03050B", 0.0)])
        g_bot = skia.GradientShader.MakeLinear([(0, H - 220), (0, H)], [color_int("#03050B", 0.0), color_int("#03050B", 0.85)])
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 150), skia.Paint(Shader=g_top))
        c.drawRect(skia.Rect.MakeLTRB(0, H - 220, W, H), skia.Paint(Shader=g_bot))

        # Layer 3: Soft Lens Vignette (35mm grain & color grade applied in FFmpeg SIMD!)
        if vignette is not None:
            c.drawImageRect(vignette, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear))

        # Layer 4: Minimal Documentary Motion Graphics & Typography (Zero White Boxes!)
        if seg.get("hud"):
            draw_live_hud(c, seg["hud"], t_s, T)

        # Sleek center/lower-third kinetic title reveal
        if seg.get("title"):
            k_in = min(1.0, max(0.0, (t_s - 0.15) / 0.45))
            ease_k = 1.0 - (1.0 - k_in) ** 3
            k_out = min(1.0, max(0.0, (seg["dur"] - t_s) / 0.35))
            al = ease_k * k_out
            if al > 0.01:
                t_lines = seg["title"] if isinstance(seg["title"], list) else [seg["title"]]
                y_pos = float(seg.get("title_y", H * 0.50)) - (len(t_lines) - 1) * 40
                accent = seg.get("accent", "#E5B84B")
                for li, ln in enumerate(t_lines):
                    sz = float(seg.get("title_size", 82))
                    col = "#FFFFFF" if li == 0 else accent
                    draw_text(c, ln, W / 2.0, y_pos + li * 78 + 12 * (1.0 - ease_k), "display", sz, col, al, "c", shadow=10)
                if seg.get("subtitle"):
                    draw_text(c, seg["subtitle"], W / 2.0, y_pos + len(t_lines) * 78 - 10, "mono", 17, "#CBD5E1", al * 0.9, "c", shadow=4)

        # Clean minimal documentary captions along bottom (only active during narration)
        if spec.get("captions", True) and t_s >= (seg["voice_start"] - seg["start"]):
            v_rel = t_s - (seg["voice_start"] - seg["start"])
            v_tot = max(0.1, len(seg["voice_pcm"]) / SR)
            if 0.0 <= v_rel <= v_tot:
                words = seg["narration"].split()
                chunk_size = 8
                chunks = [" ".join(words[k : k + chunk_size]) for k in range(0, len(words), chunk_size)]
                if chunks:
                    cidx = min(len(chunks) - 1, int((v_rel / v_tot) * len(chunks)))
                    cap = chunks[cidx]
                    f_cap = font("body", 22)
                    cw = f_cap.measureText(cap)
                    c.drawRoundRect(
                        skia.Rect.MakeXYWH(W / 2.0 - cw / 2.0 - 18, H - 76, cw + 36, 38), 6, 6,
                        skia.Paint(Color=color_int("#04070E", 0.65), AntiAlias=True),
                    )
                    draw_text(c, cap, W / 2.0, H - 50, "body", 22, "#F8FAFC", 0.96, "c", shadow=3)

        # Subtle shot-cut cinema dip/flash (0.09s)
        if t_cut < 0.09 and (fi > 3):
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=color_int("#000000", 0.25 * (1.0 - t_cut / 0.09))))

        # Subtle channel watermark (clean low-opacity)
        draw_text(c, spec.get("channel", "DEEP FIELD44"), W - 38, H - 24, "mono", 12, "#FFFFFF", 0.28, "r", shadow=0)

        # Fade in from black (0.6s) and fade out to black (0.8s)
        if T < 0.6:
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=color_int("#000000", 1.0 - T / 0.6)))
        elif T > total_sec - 0.8:
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=color_int("#000000", min(1.0, (T - (total_sec - 0.8)) / 0.8))))

        proc.stdin.write(surface.makeImageSnapshot().tobytes())
        if fi % 300 == 0:
            print(f"      rendered {fi}/{total_frames} frames ({100*fi//max(1,total_frames)}%)", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    ff_err_f.close()
    if ret != 0:
        err = ff_log.read_text(encoding="utf-8", errors="replace")
        raise RuntimeError(f"FFmpeg encode failed ({ret}): {err[-500:]}")

    # 4. Generate 5-frame QA contact sheet right next to final.mp4
    print("[4/4] Generating QA contact sheet...")
    marks = [0.5, 4.5, total_sec * 0.30, total_sec * 0.62, max(0.5, total_sec - 4.0)]
    tmp_f = []
    for idx, ts in enumerate(marks):
        fp = work / f"qa_{idx}.jpg"
        subprocess.run(["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(out_mp4), "-frames:v", "1", "-vf", "scale=384:-2", "-q:v", "4", str(fp)], capture_output=True)
        if fp.exists():
            tmp_f.append(fp)
    if tmp_f:
        cmd = ["ffmpeg", "-y"]
        for fp in tmp_f:
            cmd.extend(["-i", str(fp)])
        cmd.extend(["-filter_complex", f"hstack=inputs={len(tmp_f)}", "-frames:v", "1", "-q:v", "3", str(ep_dir / "qa_contact_sheet.jpg")])
        subprocess.run(cmd, capture_output=True)

    print(f"DONE_CINEMA: {out_mp4} ({out_mp4.stat().st_size / 1048576:.2f} MB, {total_sec:.1f}s)")
    return out_mp4
