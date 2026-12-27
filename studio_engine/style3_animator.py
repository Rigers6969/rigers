"""Deep Field44 — Reusable Style 3 Animated 2D Graphic-Novel Documentary Engine ($0 Pipeline).

Supports BOTH:
  - 16:9 Long-Form Documentaries (aspect="16:9" -> renders 960x540 -> Lanczos 1920x1080 30fps)
  - 9:16 Linked Teaser Shorts    (aspect="9:16" -> renders 540x960 -> Lanczos 1080x1920 30fps)

Features:
  - Multi-pose sequential 2D cel animation (pixel-locked blink/droop/jolt/gesture transitions)
  - Localized 30fps OpenCV puppet breathing, head-nod & shock-recoil warping (keeps room/desk steady)
  - Live 30fps graphic-novel VFX: spinning golden/violet gears, lamp flicker, coffee steam,
    drifting sparkles, crimson neural pulse, translucent Timeline & EEG/Stat HUDs
  - Multi-track cinema sound design: Edge-TTS narrator + dark atmospheric drone (-20 dB) +
    automatic 0.55s silence drops + sub-bass booms, risers, whooshes, clock ticks & heartbeats + -14 LUFS
  - True BGRA->YUV420P color pipeline + faststart MP4 atom + 5-frame QA contact sheet.
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import skia
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "studio_assets"
FONTS = ASSETS / "fonts"

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from cinema_editor import SR, mix_cinema_audio, synth_voice_line  # noqa: E402

FPS = 30
_TF_CACHE: dict[str, skia.Typeface] = {}


def _tf(name: str) -> skia.Typeface:
    if name not in _TF_CACHE:
        mapping = {
            "display": "BebasNeue-Regular.ttf",
            "black": "Montserrat-Black.ttf",
            "bold": "Montserrat-Bold.ttf",
            "body": "Inter-Medium.ttf",
            "mono": "JetBrainsMono-Bold.ttf",
        }
        p = FONTS / mapping.get(name, name)
        _TF_CACHE[name] = skia.Typeface.MakeFromFile(str(p)) if p.exists() else skia.Typeface("Arial", skia.FontStyle.Bold())
    return _TF_CACHE[name]


def ci(hex_s: str, a: float = 1.0) -> int:
    s = hex_s.lstrip("#")
    return skia.ColorSetARGB(int(max(0.0, min(1.0, a)) * 255), int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def draw_text(
    c: skia.Canvas,
    s: str,
    x: float,
    y: float,
    style: str,
    sz: float,
    col: str = "#FFFFFF",
    a: float = 1.0,
    align: str = "c",
    stroke: float = 0.0,
    shadow: float = 3.5,
) -> float:
    f = skia.Font(_tf(style), sz)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    w = f.measureText(s)
    tx = x - w / 2.0 if align == "c" else (x - w if align == "r" else x)
    if shadow > 0:
        c.drawString(s, tx + shadow * 0.45, y + shadow, f, skia.Paint(Color=ci("#000000", a * 0.82), AntiAlias=True))
    if stroke > 0:
        sp = skia.Paint(Color=ci("#000000", a), StrokeWidth=stroke, Style=skia.Paint.kStroke_Style, AntiAlias=True)
        sp.setStrokeJoin(skia.Paint.kRound_Join)
        c.drawString(s, tx, y, f, sp)
    c.drawString(s, tx, y, f, skia.Paint(Color=ci(col, a), AntiAlias=True))
    return w


def draw_gear(c: skia.Canvas, cx: float, cy: float, r: float, teeth: int, angle: float, col: str, alpha: float) -> None:
    c.save()
    c.translate(cx, cy)
    c.rotate(math.degrees(angle))
    c.drawCircle(0, 0, r * 0.72, skia.Paint(Color=ci(col, alpha), Style=skia.Paint.kStroke_Style, StrokeWidth=max(2.0, r * 0.18), AntiAlias=True))
    c.drawCircle(0, 0, r * 0.28, skia.Paint(Color=ci(col, alpha * 0.8), Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.5, r * 0.1), AntiAlias=True))
    p_t = skia.Paint(Color=ci(col, alpha), StrokeWidth=max(2.5, r * 0.20), StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True)
    for k in range(teeth):
        a = k * (math.tau / teeth)
        c.drawLine(math.cos(a) * r * 0.78, math.sin(a) * r * 0.78, math.cos(a) * r * 1.06, math.sin(a) * r * 1.06, p_t)
    c.restore()


class PuppetWarper:
    """Localized 2D character breathing / head-nod / recoil warper (keeps room/desk anchored)."""

    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self._mask_cache: dict[tuple[float, float, float, float], np.ndarray] = {}

    def _mask(self, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        key = (round(cx, 2), round(cy, 2), round(rx, 2), round(ry, 2))
        if key not in self._mask_cache:
            m = np.exp(-(((self.xx - self.w * cx) / (self.w * rx)) ** 2 + ((self.yy - self.h * cy) / (self.h * ry)) ** 2))
            self._mask_cache[key] = m.astype(np.float32)
        return self._mask_cache[key]

    def warp(
        self,
        frame_bgra: np.ndarray,
        *,
        center: tuple[float, float] = (0.50, 0.50),
        breath_dy: float = 0.0,
        nod_dy: float = 0.0,
        nod_dx: float = 0.0,
    ) -> np.ndarray:
        if abs(breath_dy) < 0.05 and abs(nod_dy) < 0.05 and abs(nod_dx) < 0.05:
            return frame_bgra
        cx, cy = center
        body_m = self._mask(cx, cy + 0.04, 0.28, 0.24)
        head_m = self._mask(cx, cy - 0.05, 0.20, 0.16)
        map_x = self.xx - nod_dx * head_m
        map_y = self.yy - (breath_dy * body_m + nod_dy * head_m)
        return cv2.remap(frame_bgra, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _resolve_img(ref: str, ep_dir: Path) -> Path:
    p = Path(ref)
    if p.is_absolute() and p.exists():
        return p
    for base in (ep_dir, ASSETS / "animations", ASSETS, ROOT):
        cand = (base / ref).resolve()
        if cand.exists():
            return cand
    raise FileNotFoundError(f"Style 3 illustration not found: {ref}")


def _draw_hud(c: skia.Canvas, hud: dict[str, Any], w: int, h: int, t_s: float, T: float, vertical: bool) -> None:
    kind = hud.get("type", "timeline")
    accent = hud.get("accent", "#FDE047")
    fade = min(1.0, t_s / 0.35)

    if kind == "timeline":
        steps = hud.get("steps", ["HR 24", "HR 48", "HR 72", "DAY 7", "DAY 11"])
        active = int(hud.get("active", 0))
        pad = 36 if vertical else 58
        by = 54 if vertical else 26
        bh = 44 if vertical else 46
        c.drawRoundRect(skia.Rect.MakeXYWH(pad, by, w - pad * 2, bh), 8, 8, skia.Paint(Color=ci("#090612", 0.72 * fade), AntiAlias=True))
        c.drawRoundRect(skia.Rect.MakeXYWH(pad, by, w - pad * 2, bh), 8, 8, skia.Paint(Color=ci(accent, 0.38 * fade), StrokeWidth=1.2, Style=skia.Paint.kStroke_Style, AntiAlias=True))
        x0, x1, ry = pad + 24, w - pad - 24, by + bh - 12
        c.drawLine(x0, ry, x1, ry, skia.Paint(Color=ci("#FFFFFF", 0.22 * fade), StrokeWidth=2.5, Style=skia.Paint.kStroke_Style, AntiAlias=True))
        n = max(1, len(steps) - 1)
        prog = min(1.0, (active + min(1.0, t_s / 8.0) * 0.35) / n)
        c.drawLine(x0, ry, x0 + (x1 - x0) * prog, ry, skia.Paint(Color=ci(accent, 0.95 * fade), StrokeWidth=3.0, Style=skia.Paint.kStroke_Style, AntiAlias=True))
        for i, lbl in enumerate(steps):
            px = x0 + (x1 - x0) * (i / n)
            on = i <= active
            c.drawCircle(px, ry, 4.5 if on else 3.5, skia.Paint(Color=ci(accent if on else "#64748B", fade), AntiAlias=True))
            draw_text(c, lbl, px, ry - 11, "mono", 10 if vertical else 11, "#FFFFFF" if on else "#94A3B8", fade, "c", shadow=0)

    elif kind == "stat_card":
        bw = (w - 72) if vertical else 360
        bh = 78 if vertical else 88
        bx = 36 if vertical else 42
        by = 54 if vertical else (h - 146)
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 10, 10, skia.Paint(Color=ci("#090612", 0.78 * fade), AntiAlias=True))
        c.drawRect(skia.Rect.MakeXYWH(bx, by + 10, 4, bh - 20), skia.Paint(Color=ci(accent, fade)))
        draw_text(c, hud.get("kicker", "SLEEP SCIENCE"), bx + 16, by + 22, "mono", 11, accent, fade, "l", shadow=0)
        draw_text(c, hud.get("big", "72 HOURS"), bx + 16, by + 56, "display", 38 if vertical else 42, "#FFFFFF", fade, "l", shadow=2)
        if hud.get("sub"):
            draw_text(c, hud["sub"], bx + 16, by + 74, "body", 11 if vertical else 12, "#CBD5E1", fade, "l", shadow=0)

    elif kind == "eeg":
        bw = (w - 72) if vertical else 290
        bh = 74 if vertical else 88
        bx = 36 if vertical else (w - bw - 40)
        by = 54 if vertical else 30
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 10, 10, skia.Paint(Color=ci("#090612", 0.76 * fade), AntiAlias=True))
        c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), 10, 10, skia.Paint(Color=ci(accent, 0.45 * fade), StrokeWidth=1.2, Style=skia.Paint.kStroke_Style, AntiAlias=True))
        draw_text(c, hud.get("label", "BRAIN ACTIVITY · LIVE"), bx + 12, by + 20, "mono", 10, accent, fade, "l", shadow=0)
        if hud.get("value"):
            draw_text(c, hud["value"], bx + bw - 12, by + 20, "mono", 10, "#FFFFFF", fade, "r", shadow=0)
        pth = skia.Path()
        stress = float(hud.get("stress", 1.2))
        cy = by + bh * 0.66
        for i in range(64):
            u = i / 63.0
            px = bx + 12 + u * (bw - 24)
            ph = u * 16.0 - T * 6.0
            dy = (8 * math.sin(ph) + 5.5 * math.sin(ph * 2.8) * stress + 3 * math.cos(ph * 6.1))
            if i == 0: pth.moveTo(px, cy + dy)
            else: pth.lineTo(px, cy + dy)
        c.drawPath(pth, skia.Paint(Color=ci(accent, 0.95 * fade), StrokeWidth=1.8, Style=skia.Paint.kStroke_Style, AntiAlias=True))


def render_style3(ep_dir: Path, spec: dict[str, Any], *, out_name: str = "final.mp4") -> Path:
    ep_dir.mkdir(parents=True, exist_ok=True)
    work = ep_dir / "_build"
    work.mkdir(exist_ok=True)
    voice_dir = work / "voice"
    voice_dir.mkdir(exist_ok=True)

    vertical = spec.get("aspect", "16:9") == "9:16"
    w, h = (540, 960) if vertical else (960, 540)
    out_w, out_h = (1080, 1920) if vertical else (1920, 1080)

    voice_name = spec.get("voice", "en-GB-RyanNeural")
    voice_rate = spec.get("voice_rate", "+2%")
    voice_pitch = spec.get("voice_pitch", "+0Hz")
    drone_name = spec.get("drone", "tense_medical_pulse.wav")

    # 1. Voice synthesis & timeline construction
    print(f"[1/4] Synthesizing Style 3 narration ({spec.get('aspect', '16:9')})...")
    timeline: list[dict[str, Any]] = []
    cur_t = 0.0
    for i, sc in enumerate(spec["scenes"]):
        lead = float(sc.get("lead", 0.22 if i > 0 else 0.25))
        tail = float(sc.get("tail", 0.28))
        if sc.get("silence_drop"):
            lead = max(lead, 0.55)
        pcm = synth_voice_line(sc["narration"], voice_dir / f"s{i:02d}.wav", voice=voice_name, rate=voice_rate, pitch=voice_pitch)
        v_dur = len(pcm) / SR
        dur = max(float(sc.get("min_dur", 2.6)), lead + v_dur + tail)

        shots = sc["shots"]
        cut_times: list[float] = []
        acc = 0.0
        resolved = []
        for si, sh in enumerate(shots):
            sd = float(sh.get("dur", dur / len(shots)))
            resolved.append({**sh, "_start": acc, "_dur": sd})
            if si > 0:
                cut_times.append(cur_t + acc)
            acc += sd
        if resolved:
            resolved[-1]["_dur"] = max(resolved[-1]["_dur"], dur - resolved[-1]["_start"])

        timeline.append({
            **sc,
            "idx": i,
            "start": cur_t,
            "end": cur_t + dur,
            "dur": dur,
            "voice_start": cur_t + lead,
            "voice_pcm": pcm,
            "resolved_shots": resolved,
            "internal_cut_times": cut_times,
        })
        cur_t += dur

    total_sec = cur_t
    total_frames = int(math.ceil(total_sec * FPS))
    print(f"      {len(timeline)} scenes, {total_sec:.1f}s ({total_sec/60:.2f} min), {total_frames} frames")

    # 2. Multi-track cinema sound design + -14 LUFS loudness
    print("[2/4] Mixing Style 3 multi-track SFX & atmospheric drone...")
    raw_wav = work / "mix_raw.wav"
    norm_wav = work / "mix_norm.wav"
    mix_cinema_audio(timeline, total_sec, drone_name, raw_wav)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "warning", "-i", str(raw_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=8", "-ar", str(SR), "-ac", "2", str(norm_wav)],
        check=True,
    )

    # 3. Preload all unique Style 3 artwork panels at working resolution (fast cover-crop)
    print("[3/4] Rendering animated 2D character frames & encoding 1080p H.264...")
    img_cache: dict[str, np.ndarray] = {}

    def get_bgra(ref: str) -> np.ndarray:
        if ref not in img_cache:
            path = _resolve_img(ref, ep_dir)
            im = Image.open(path).convert("RGBA")
            # Cover-resize cleanly to (w, h)
            scale = max(w / im.width, h / im.height)
            nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
            im = im.resize((nw, nh), Image.Resampling.LANCZOS)
            x0, y0 = (nw - w) // 2, (nh - h) // 2
            im = im.crop((x0, y0, x0 + w, y0 + h))
            img_cache[ref] = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGBA2BGRA)
        return img_cache[ref]

    warper = PuppetWarper(w, h)
    rng = np.random.default_rng(777)
    sparkles = [(rng.uniform(0, w), rng.uniform(0, h * 0.78), rng.uniform(1.6, 3.8), rng.uniform(0, 6.28)) for _ in range(28)]

    out_mp4 = ep_dir / out_name
    ff_cmd = [
        "ffmpeg", "-y", "-loglevel", "warning",
        "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(norm_wav),
        "-vf", f"scale={out_w}:{out_h}:flags=lanczos,eq=contrast=1.05:saturation=1.09,noise=alls=3:allf=t+u",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(out_mp4),
    ]
    ff_log = work / "ffmpeg.log"
    ff_err = open(ff_log, "wb")
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=ff_err)
    assert proc.stdin is not None

    surf = skia.Surface(w, h)
    seg_ptr = 0

    for fi in range(total_frames):
        T = fi / FPS
        while seg_ptr + 1 < len(timeline) and T >= timeline[seg_ptr]["end"]:
            seg_ptr += 1
        seg = timeline[seg_ptr]
        t_s = T - seg["start"]

        sh = seg["resolved_shots"][-1]
        for cand in seg["resolved_shots"]:
            if t_s < cand["_start"] + cand["_dur"]:
                sh = cand
                break
        t_cut = max(0.0, t_s - sh["_start"])
        d_cut = max(0.1, sh["_dur"])
        u = min(1.0, t_cut / d_cut)

        # Multi-pose cel animation (blend between primary image and alt pose for blinks/droops/reactions!)
        base = get_bgra(sh["src"])
        if sh.get("alt_src"):
            alt = get_bgra(sh["alt_src"])
            mode = sh.get("pose_mode", "blink")
            if mode == "blink":
                # Natural human blink cycle every ~2.6s (shut for 0.25s)
                cyc = (t_cut + 0.7) % 2.6
                bl = 1.0 - abs(cyc - 0.14) / 0.14 if cyc < 0.28 else 0.0
            elif mode == "droop":
                bl = min(1.0, max(0.0, (u - 0.15) / 0.45))
            else:
                bl = 0.5 + 0.5 * math.sin(t_cut * 2.5)
            base = cv2.addWeighted(base, 1.0 - bl, alt, bl, 0.0)

        # Localized 2D character motion (breathing + droop / shock jolt recoil)
        anim = sh.get("anim", "breathe")
        center = tuple(sh.get("char_center", (0.50, 0.50)))
        breath_dy = 2.8 * math.sin(T * 2.4)
        nod_dy = 1.6 * math.sin(T * 1.4)
        nod_dx = 1.4 * math.cos(T * 1.1)
        if anim == "droop":
            nod_dy += 11.0 * (u ** 1.5)
            nod_dx -= 3.5 * u
        elif anim == "jolt":
            nod_dy = -15.0 * math.exp(-t_cut * 7.5) * math.cos(t_cut * 18.0)
            nod_dx = 3.0 * math.exp(-t_cut * 3.5) * math.sin(t_cut * 42.0)
            breath_dy = 3.8 * math.sin(T * 4.5)
        elif anim == "none":
            breath_dy = nod_dy = nod_dx = 0.0

        warped = warper.warp(base, center=center, breath_dy=breath_dy, nod_dy=nod_dy, nod_dx=nod_dx)
        rgba_view = cv2.cvtColor(warped, cv2.COLOR_BGRA2RGBA)
        im = skia.Image.fromarray(rgba_view, colorType=skia.ColorType.kRGBA_8888_ColorType)

        c = surf.getCanvas()
        c.clear(ci("#090612"))

        z0 = float(sh.get("z0", 1.04))
        z1 = float(sh.get("z1", 1.14))
        whip = 0.12 * math.exp(-t_cut * 13.0) if (t_cut < 0.22 and fi > 2) else 0.0
        zoom = z0 + (z1 - z0) * u + whip
        fx, fy = sh.get("focus", (0.50, 0.48))
        iw, ih = w * zoom, h * zoom
        shake_x = shake_y = 0.0
        if anim == "jolt" and t_cut < 0.36:
            amp = 12.0 * math.exp(-t_cut * 10.0)
            shake_x = amp * math.sin(t_cut * 72.0)
            shake_y = amp * math.cos(t_cut * 60.0)
        ix = min(0.0, max(w - iw, w / 2.0 - iw * fx)) + shake_x
        iy = min(0.0, max(h - ih, h / 2.0 - ih * fy)) + shake_y
        c.drawImageRect(im, skia.Rect.MakeXYWH(ix, iy, iw, ih), skia.SamplingOptions(skia.FilterMode.kLinear))

        # Live 30fps graphic-novel VFX layers
        vfx_list = sh.get("vfx") or seg.get("vfx") or ["sparkles"]
        for fx_name in vfx_list:
            if fx_name == "lamp_flicker":
                la = 0.09 + 0.035 * math.sin(T * 11.0)
                gl = skia.GradientShader.MakeRadial((w * 0.20, h * 0.50), w * 0.38, [ci("#FBBF24", la), ci("#FBBF24", 0.0)])
                c.drawCircle(w * 0.20, h * 0.50, w * 0.38, skia.Paint(Shader=gl, AntiAlias=True))
            elif fx_name == "neural_pulse":
                pa = 0.20 + 0.12 * math.sin(T * 12.0)
                gn = skia.GradientShader.MakeRadial((w * center[0], h * (center[1] - 0.06)), w * 0.34, [ci("#F97316", pa), ci("#EF4444", pa * 0.45), ci("#EF4444", 0.0)])
                c.drawCircle(w * center[0], h * (center[1] - 0.06), w * 0.34, skia.Paint(Shader=gn, AntiAlias=True))
            elif fx_name == "gears":
                draw_gear(c, w * 0.24, h * 0.28, 34 if vertical else 38, 10, T * 1.3, "#FDE68A", 0.54)
                draw_gear(c, w * 0.34, h * 0.20, 22 if vertical else 26, 8, -T * 2.1, "#FBBF24", 0.48)
                draw_gear(c, w * 0.72, h * 0.22, 26 if vertical else 30, 9, T * 1.6, "#C084FC", 0.44)
            elif fx_name == "sparkles":
                for sx, sy, sr, sph in sparkles:
                    py = (sy - T * 22) % (h * 0.76)
                    tw = 0.22 + 0.58 * (0.5 + 0.5 * math.sin(T * 4.8 + sph))
                    c.drawCircle(sx + math.sin(T * 1.3 + sph) * 7, py, sr, skia.Paint(Color=ci("#FDE68A", tw), AntiAlias=True))

        # Bottom shadow gradient + subtle graphic-novel border
        gb = skia.GradientShader.MakeLinear([(0, h * 0.68), (0, h)], [ci("#080510", 0.0), ci("#080510", 0.86)])
        c.drawRect(skia.Rect.MakeLTRB(0, h * 0.68, w, h), skia.Paint(Shader=gb))
        c.drawRoundRect(
            skia.Rect.MakeXYWH(12, 12, w - 24, h - 24), 14, 14,
            skia.Paint(Color=ci("#FDE68A", 0.26), StrokeWidth=2.0, Style=skia.Paint.kStroke_Style, AntiAlias=True),
        )

        # Optional translucent HUD
        if seg.get("hud"):
            _draw_hud(c, seg["hud"], w, h, t_s, T, vertical)

        # Optional center graphic-novel chapter/title impact
        if seg.get("title"):
            k_in = min(1.0, max(0.0, (t_s - 0.12) / 0.35))
            k_out = min(1.0, max(0.0, (seg["dur"] - t_s) / 0.30))
            al = (1.0 - (1.0 - k_in) ** 3) * k_out
            if al > 0.01:
                t_lines = seg["title"] if isinstance(seg["title"], list) else [seg["title"]]
                accent = seg.get("accent", "#FFE02E")
                sz = float(seg.get("title_size", 74 if vertical else 68))
                y0 = h * (0.44 if vertical else 0.48) - (len(t_lines) - 1) * (sz * 0.52)
                for li, ln in enumerate(t_lines):
                    draw_text(c, ln, w / 2.0, y0 + li * (sz * 0.96), "display", sz, "#FFFFFF" if li == 0 else accent, al, "c", stroke=3.5, shadow=6)

        # Viral yellow-stroke captions (Shorts) OR clean documentary captions (16:9 Long)
        if spec.get("captions", True) and t_s >= (seg["voice_start"] - seg["start"]):
            v_rel = t_s - (seg["voice_start"] - seg["start"])
            v_tot = max(0.1, len(seg["voice_pcm"]) / SR)
            if 0.0 <= v_rel <= v_tot:
                words = seg["narration"].split()
                chunk_n = 3 if vertical else 8
                chunks = [" ".join(words[k : k + chunk_n]) for k in range(0, len(words), chunk_n)]
                if chunks:
                    cidx = min(len(chunks) - 1, int((v_rel / v_tot) * len(chunks)))
                    cap = chunks[cidx].upper() if vertical else chunks[cidx]
                    if vertical:
                        draw_text(c, cap, w / 2.0, h - 168, "black", 36, "#FFE02E", 1.0, "c", stroke=5.0, shadow=4)
                    else:
                        f_c = skia.Font(_tf("bold"), 21)
                        cw = f_c.measureText(cap)
                        c.drawRoundRect(skia.Rect.MakeXYWH(w / 2.0 - cw / 2.0 - 16, h - 66, cw + 32, 34), 6, 6, skia.Paint(Color=ci("#090612", 0.72), AntiAlias=True))
                        draw_text(c, cap, w / 2.0, h - 42, "bold", 21, "#FFE02E", 0.98, "c", stroke=1.5, shadow=2)

        # Crisp flash on internal shot cuts
        if t_cut < 0.09 and fi > 2:
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=ci("#FEF3C7", 0.34 * (1.0 - t_cut / 0.09))))

        # Subtle channel signature
        draw_text(c, spec.get("channel", "DEEP FIELD44"), w - 26, h - 20, "mono", 10, "#FDE68A", 0.45, "r", shadow=0)

        proc.stdin.write(surf.makeImageSnapshot().tobytes())
        if fi % 300 == 0 and fi > 0:
            print(f"      rendered {fi}/{total_frames} ({100*fi//total_frames}%)", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    ff_err.close()
    if ret != 0:
        raise RuntimeError(f"FFmpeg encode failed ({ret}): {ff_log.read_text(errors='replace')[-500:]}")

    # 4. Generate 5-frame QA strip
    print("[4/4] Building QA contact sheet...")
    marks = [0.4, min(3.5, total_sec * 0.20), total_sec * 0.45, total_sec * 0.72, max(0.5, total_sec - 2.0)]
    tmp_f = []
    for idx, ts in enumerate(marks):
        fp = work / f"qa_{idx}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "warning", "-ss", f"{ts:.2f}", "-i", str(out_mp4), "-frames:v", "1", "-vf", "scale=320:-2", "-q:v", "4", str(fp)], capture_output=True)
        if fp.exists():
            tmp_f.append(fp)
    if tmp_f:
        cmd = ["ffmpeg", "-y", "-loglevel", "warning"]
        for fp in tmp_f:
            cmd.extend(["-i", str(fp)])
        cmd.extend(["-filter_complex", f"hstack=inputs={len(tmp_f)}", "-frames:v", "1", "-q:v", "3", str(ep_dir / "qa_contact_sheet.jpg")])
        subprocess.run(cmd, capture_output=True)

    print(f"DONE_STYLE3: {out_mp4} ({out_mp4.stat().st_size / 1048576:.2f} MB, {total_sec:.1f}s)")
    return out_mp4
