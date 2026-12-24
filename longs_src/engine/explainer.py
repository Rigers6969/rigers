"""Long-video explainer engine (16:9, 1920x1080, 30 fps) - animated diagrams, counters and icons, made in Skia.

    python explainer.py <episode_folder>            # full video  -> content/<slug>/final.mp4 (+ .srt, UPLOAD.txt, thumbnail)
    python explainer.py <episode_folder> --stills   # contact sheet only (one frame per scene, fast)
    python explainer.py <episode_folder> --thumb    # thumbnail only
    python explainer.py <episode_folder> --vertical # vertical Short (1080x1920 layout, 4K out): scene card,
                                                    #   hook title on top, big word captions under it

Voice: VOICE = "kokoro:am_michael" (free local voice, models via shorts_src/engine/download_models.py)
or an edge-tts voice name like "en-GB-RyanNeural". LONG_VOICE=kokoro:<name> overrides any spec.

An episode folder holds spec.py with SLUG, TITLE, VOICE, SCENES (see templates.py for the scene kinds) and UPLOAD.
"""
from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import sys
import types
import wave
from pathlib import Path

import numpy as np
import skia

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "shorts_src" / "engine"))
import audio as A  # noqa: E402  (synth instruments + sound effects, shared with the Shorts engine)
import kokoro_voice  # noqa: E402
import draw as D  # noqa: E402
from templates import TEMPLATES  # noqa: E402
from templates_doc import DOC  # noqa: E402

TEMPLATES.update(DOC)
import templates_vert as TV
TEMPLATES.update({k: TV.probe for k in TV.KINDS})   # full-screen vertical scenes
TEMPLATES["footage"] = lambda c, S: None   # real footage; drawn by draw_footage in --vertical mode


def _probe_cinematic(c, S):
    p = S.p
    if S.i > 0:
        S.k(0.0, 0.25, D.ease_out, p.get("sfx", "whoosh"))
    elif p.get("sfx"):
        S.k(0.05, 0.25, D.ease_out, p["sfx"])
    if p.get("callout"):
        S.k(S.at(p.get("callout_at", 0.35)), 0.35, D.ease_out, p.get("callout_sfx", "stamp"))
    if p.get("impact_at") is not None:
        S.k(S.at(p["impact_at"]), 0.35, D.ease_out, p.get("impact_sfx", "boom"))


TEMPLATES["cinematic"] = _probe_cinematic  # full-bleed 1080x1920 30fps keyframe motion scene

W, H, FPS = D.W, D.H, 30
SR = A.SR
APP = HERE.parents[1]
OUT = APP / "content"
CACHE = HERE / "cache"


def say(m):
    print(m, flush=True)


# ------------------------------------------------------------------ voice (edge-tts, word timings)
async def _tts(text, path, voice, rate, pitch):
    import edge_tts
    import edge_tts.network as net
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if proxy and os.path.exists("/root/.ccr/ca-bundle.crt"):  # cloud machine proxy (verification stays on)
        net.SSL_CTX.load_verify_locations("/root/.ccr/ca-bundle.crt")
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
    words = []
    with open(path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def tokens(s):
    return [w for w in s.split() if re.search(r"\w", w)]


def core(w):
    return re.sub(r"[^0-9a-z$%¢]", "", w.lower().replace("’", "'"))


def voice_line(s, voice, rate, pitch):
    if voice.startswith("kokoro:"):
        if not kokoro_voice.available():
            raise SystemExit("Free voice model missing: run  python shorts_src/engine/download_models.py")
        name, _, spd = voice[7:].partition("@")
        return kokoro_voice.line(s, name, float(spd or 1.0), SR, CACHE)
    CACHE.mkdir(exist_ok=True)
    h = hashlib.sha1(f"{voice}|{rate}|{pitch}|{s}".encode()).hexdigest()[:16]
    mp3, js = CACHE / f"v_{h}.mp3", CACHE / f"v_{h}.json"
    if not (mp3.exists() and js.exists()):
        for attempt in range(5):
            try:
                js.write_text(json.dumps(asyncio.run(_tts(s, mp3, voice, rate, pitch))))
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 4:
                    if kokoro_voice.available():
                        say(f"  edge-tts failed ({exc}); falling back to local kokoro:am_michael")
                        return kokoro_voice.line(s, "am_michael", 1.05, SR, CACHE)
                    raise
                say(f"  voice retry ({exc})")
    wb = json.loads(js.read_text())
    a = decode(mp3)
    idx = np.where(np.abs(a) > 0.012)[0]
    s0 = max(0, idx[0] - int(0.01 * SR)); s1 = min(len(a), idx[-1] + int(0.08 * SR))
    a = a[s0:s1]
    off = s0 / SR
    toks = tokens(s)
    if len(wb) != len(toks) and sum(len(b["text"].split()) for b in wb) == len(toks):
        split, i = [], 0
        for b in wb:
            parts = b["text"].split()
            mine = toks[i:i + len(parts)]; i += len(parts)
            tot = sum(len(x) + 1 for x in mine); x0 = b["start"]
            for w in mine:
                dd = (b["end"] - b["start"]) * (len(w) + 1) / tot
                split.append({"text": w, "start": x0, "end": x0 + dd}); x0 += dd
        wb = split
    words = []
    if len(wb) == len(toks):
        for w, b in zip(toks, wb):
            words.append({"text": w, "start": max(0.0, b["start"] - off), "end": max(0.0, b["end"] - off)})
    else:
        say(f"  ({len(wb)} boundaries for {len(toks)} words - spreading by length)")
        dur = len(a) / SR
        tot = sum(len(re.sub(r"\W", "", w)) + 2 for w in toks)
        t = 0.0
        for w in toks:
            d = dur * (len(re.sub(r"\W", "", w)) + 2) / tot
            words.append({"text": w, "start": t, "end": t + d}); t += d
    return a, words


# ------------------------------------------------------------------ scenes
class Scene:
    def __init__(self, i, d):
        self.i = i
        self.kind = d["kind"]
        self.lines = d.get("lines", [])
        self.p = d
        self.dark = bool(d.get("dark", False))
        self.start = 0.0
        self.dur = 0.0
        self.words = []          # scene-local word times
        self.line_spans = []     # scene-local (start, end) per line
        self.audio = []          # (scene-local start, samples)
        self.t = 0.0
        self.probe = False
        self.events = []
        self.chapter = None      # "PART 2 · ..." label shown in the corner

    def w(self, word, nth=0):
        key = core(word)
        hits = [x for x in self.words if core(x["text"]) == key]
        if not hits:
            hits = [x for x in self.words if core(x["text"]).startswith(key)]
        if not hits:
            raise KeyError(f"scene {self.i} ({self.kind}): word '{word}' not in: {' '.join(x['text'] for x in self.words)}")
        return hits[min(nth, len(hits) - 1)]["start"]

    def at(self, x, default=0.0):
        if x is None:
            return default
        if isinstance(x, (int, float)):
            return float(x)
        if isinstance(x, str) and x.startswith("end"):
            return self.dur + float(x[3:] or 0)
        if isinstance(x, (tuple, list)):
            return self.w(x[0], x[1]) + (x[2] if len(x) > 2 else 0.0)
        return self.w(x)

    def k(self, t0, d=0.45, fn=D.ease_out, sfx="pop"):
        if self.probe and sfx and -0.5 <= t0 <= self.dur + 8.0:
            self.events.append((round(t0, 2), sfx))
        if d <= 0:
            return 1.0 if self.t >= t0 else 0.0
        return fn((self.t - t0) / d) if self.t > t0 else 0.0

    def ticks(self, t0, t1):
        if self.probe:
            self.events.append((round(t0, 2), ("ticks", round(t1, 2))))


def load_spec(folder):
    """spec.py, or spec.json (same names, plain data only: safe for scenes written by an AI)."""
    js = folder / "spec.json"
    if js.exists() and not (folder / "spec.py").exists():
        m = types.SimpleNamespace(**json.loads(js.read_text(encoding="utf-8")), __file__=str(js))
        bad = [d.get("kind") for d in m.SCENES if d.get("kind") not in TEMPLATES]
        if bad:
            raise ValueError(f"unknown scene kinds: {bad}. Known: {sorted(TEMPLATES)}")
        if not re.fullmatch(r"[a-z0-9-]{3,90}", m.SLUG):
            raise ValueError("SLUG may only have a-z, 0-9 and -")
        apply_theme(m)
        return m
    sp = importlib.util.spec_from_file_location("spec", folder / "spec.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    apply_theme(m)
    return m


def apply_theme(spec):
    """THEME = "archive": old film / old paper look. FONT_MAP swaps fonts, e.g. {"anton": "serif"}."""
    for k, v in getattr(spec, "FONT_MAP", {}).items():
        D.FONTS[k] = D.FONTS[v]
    D.face.cache_clear(); D.font.cache_clear()
    if getattr(spec, "THEME", "") == "archive":
        D.CARD = "#F3EAD7"
        D.PANEL_DARK = "#2A2119"
        D.GRID_DARK = "#3E3328"


def build(spec):
    voice = os.environ.get("LONG_VOICE") or getattr(spec, "VOICE", "en-GB-RyanNeural")
    rate = getattr(spec, "RATE", "+0%")
    pitch = getattr(spec, "PITCH", "+0Hz")
    scenes = [Scene(i, d) for i, d in enumerate(spec.SCENES)]
    T = 0.0
    chap = None
    n_lines = sum(len(s.lines) for s in scenes)
    done = 0
    for s in scenes:
        s.start = T
        default_lead = 0.12 if VERT else 0.25
        default_gap = 0.14 if VERT else 0.28
        default_hold = 0.16 if VERT else 0.25
        t = s.p.get("lead", default_lead)
        for ln in s.lines:
            a, words = voice_line(ln, voice, rate, pitch)
            done += 1
            if done % 10 == 0:
                say(f"     voice {done}/{n_lines}")
            s.audio.append((t, a))
            for w in words:
                s.words.append({"text": w["text"], "start": t + w["start"], "end": t + w["end"]})
            s.line_spans.append((t, t + len(a) / SR))
            t += len(a) / SR + s.p.get("gap", default_gap)
        t += s.p.get("hold", default_hold)
        s.dur = max(t, s.p.get("min", 1.2 if VERT else 1.5))
        T += s.dur
        if s.kind == "chapter":
            chap = f"{s.p.get('label', 'PART ' + str(s.p['num']))} · {s.p['title']}"
        s.chapter = None if s.kind in ("chapter", "endcard", "title") else chap
    probe_events(scenes, spec)
    T = 0.0
    for s in scenes:
        last = 0.0
        for t0, kind in s.events:
            last = max(last, kind[1] if isinstance(kind, tuple) else t0)
        if s.kind not in ("endcard",):
            default_after = 0.45 if VERT else 1.5
            s.dur = max(s.dur, last + s.p.get("after", default_after))
        s.start = T
        T += s.dur
    probe_events(scenes, spec)
    return scenes, T


def scene_at(scenes, T):
    for s in scenes:
        if T < s.start + s.dur:
            return s
    return scenes[-1]


# ------------------------------------------------------------------ frames
def draw_frame(c, scenes, T, spec):
    s = scene_at(scenes, T)
    t = T - s.start
    s.t = t
    s.probe = False
    archive = getattr(spec, "THEME", "") == "archive"
    if archive:
        D.bg_archive(c, T, s.dark)
    elif s.dark:
        D.bg_dark(c, T)
    else:
        D.bg_light(c, T)
    z = (1.0 + 0.035 * (t / max(s.dur, 0.1))) * (1.0 + 0.05 * (1 - D.ease_out(t / 0.55)))
    c.save()
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    TEMPLATES[s.kind](c, s)
    c.restore()
    if archive:
        D.archive_fx(c, T, s.dark)
    if t < 0.2:
        if archive:
            bgc = D.ARCH_DARK if s.dark else D.ARCH_LIGHT
        else:
            bgc = D.NIGHT if s.dark else D.PAPER
        c.drawRect(skia.Rect.MakeWH(W, H), D.paint(bgc, 1 - t / 0.2))
    if s.chapter and not s.p.get("clean") and not VERT:
        pc = ("#3A2E24" if not s.dark else "#2A2119") if archive else (D.INK if not s.dark else "#1E2738")
        D.pill(c, 70, 66, s.chapter, "black", 22, pc, D.WHITE, 0.92, pad=20, track=2, align="l")
    mark = getattr(spec, "CHANNEL", "")
    if mark and not VERT:
        D.text(c, mark, W - 60, H - 46, "black", 20, D.WHITE if s.dark else D.INK, 0.35, "r", track=4)


# ------------------------------------------------------------------ vertical Shorts (--vertical)
# Layout is in 1080x1920 units; output is VS times bigger (2 = 4K, SHORTS_SCALE=1 for a quick test).
VERT = False
VW, VH = 1080, 1920
VS = max(1, int(os.environ.get("SHORTS_SCALE", "2")))
CARD_X, CARD_Y, CARD_W, CARD_R = 24, 540, 1032, 36
CARD_K = 1.22 * CARD_W / W                  # scene zoom: crops ~9% off each side of the 16:9 scene
CARD_H = H * CARD_K
CAP_Y = 1430
_VWORDS = {}


def _vwords(scenes):
    key = id(scenes)
    if key not in _VWORDS:
        ws = [{"text": w["text"], "start": s.start + w["start"], "end": s.start + w["end"]} for s in scenes for w in s.words]
        chunks, cur = [], []
        for w in ws:
            cur.append(w)
            n = sum(len(x["text"]) for x in cur)
            if len(cur) >= 3 or n >= 13 or re.search(r"[,.!?;:]$", w["text"]):
                chunks.append(cur); cur = []
        if cur:
            chunks.append(cur)
        _VWORDS[key] = chunks
    return _VWORDS[key]


def _cap_text(c, s, x, y, size, col, k=1.0):
    f = D.font("black", size)
    m = f.getMetrics()
    base = y - (m.fAscent + m.fDescent) / 2
    st = D.paint("#000000", 1.0)
    st.setStyle(skia.Paint.kStroke_Style); st.setStrokeWidth(size * 0.16); st.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawString(s, x, base, f, st)
    c.drawString(s, x, base, f, D.paint(col, 1.0))


_FOOT = {}


def _foot_img(folder, idx):
    files = _FOOT.get(folder)
    if files is None:
        files = _FOOT[folder] = sorted(Path(folder).glob("*.jpg"))
    idx = max(0, min(len(files) - 1, idx))
    import numpy as _np
    from PIL import Image as _PI
    arr = _np.asarray(_PI.open(files[idx]).convert("RGBA"))
    return skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)


def draw_footage(c, s, spec):
    """Real footage full-bleed (frames as JPGs at 30 fps in p['src']); p['t0'] = start second, slow push-in."""
    p = s.p
    im = _foot_img(p["src"], int((p.get("t0", 0.0) + s.t * p.get("speed", 1.0)) * 30))
    z = max(VW / im.width(), VH / im.height()) * p.get("zoom", 1.08) * (1 + 0.04 * s.t / max(s.dur, 0.1))
    fx, fy = p.get("focus", (0.5, 0.5))
    w, h = im.width() * z, im.height() * z
    x = min(0, max(VW - w, VW / 2 - w * fx)); y = min(0, max(VH - h, VH / 2 - h * fy))
    c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear))
    # shade top and bottom so the title and captions stay readable
    for y0, y1, a0, a1 in ((0, 700, 0.95, 0.0), (1150, VH, 0.0, 0.9)):
        g = skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [D.C("#05070C", a0), D.C("#05070C", a1)])
        c.drawRect(skia.Rect.MakeLTRB(0, y0, VW, y1), skia.Paint(Shader=g))
    if s.t < 0.12:   # quick flash cut
        c.drawRect(skia.Rect.MakeWH(VW, VH), D.paint("#FFFFFF", 0.35 * (1 - s.t / 0.12)))


_CINE = {}


def _cine_img(path_str, spec):
    p = Path(path_str)
    if not p.is_absolute():
        base = Path(spec.__file__).resolve().parent
        p = (base / p).resolve()
    key = str(p)
    if key not in _CINE:
        from PIL import Image as _PI
        arr = np.asarray(_PI.open(p).convert("RGBA"))
        _CINE[key] = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)
    return _CINE[key]


def draw_cinematic(c, s, T, spec):
    """Full-bleed 1080x1920 cinematic 3D/Pixar keyframe with smooth Ken Burns camera motion & impact FX."""
    p = s.p
    im = _cine_img(p["image"], spec)
    u = D.clamp(s.t / max(s.dur, 0.1))
    motion = p.get("motion", "zoom_in")
    base_zoom = p.get("zoom", 1.12)
    pan_x, pan_y = 0.0, 0.0
    if motion == "zoom_in":
        z_mul = 1.0 + 0.11 * u
    elif motion == "zoom_out":
        z_mul = 1.12 - 0.10 * u
    elif motion == "pan_left":
        z_mul = 1.14
        pan_x = (0.5 - u) * 0.09
    elif motion == "pan_right":
        z_mul = 1.14
        pan_x = (u - 0.5) * 0.09
    elif motion == "tilt_up":
        z_mul = 1.14
        pan_y = (0.5 - u) * 0.08
    else:
        z_mul = 1.05 + 0.05 * math.sin(u * math.pi)

    # Subtle handheld micro-drift + optional impact shake
    shake_x = 3.0 * math.sin(T * 1.9)
    shake_y = 2.5 * math.cos(T * 1.4)
    if p.get("impact_at") is not None:
        dt_imp = s.t - s.at(p["impact_at"])
        if 0.0 <= dt_imp < 0.35:
            amp = 18.0 * math.exp(-dt_imp * 12.0)
            shake_x += amp * math.sin(dt_imp * 95.0)
            shake_y += amp * math.cos(dt_imp * 77.0)

    z = max(VW / im.width(), VH / im.height()) * base_zoom * z_mul
    fx, fy = p.get("focus", (0.5, 0.5))
    fx = D.clamp(fx + pan_x, 0.15, 0.85)
    fy = D.clamp(fy + pan_y, 0.15, 0.85)
    w, h = im.width() * z, im.height() * z
    x = min(0.0, max(VW - w, VW / 2 - w * fx)) + shake_x
    y = min(0.0, max(VH - h, VH / 2 - h * fy)) + shake_y
    c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))

    # Subtle cinematic top & bottom readability gradient (keeps middle 65% crystal clear)
    for y0, y1, a0, a1 in ((0, 420, 0.52, 0.0), (1260, VH, 0.0, 0.78)):
        g = skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [D.C("#04060A", a0), D.C("#04060A", a1)])
        c.drawRect(skia.Rect.MakeLTRB(0, y0, VW, y1), skia.Paint(Shader=g))

    # Soft vignette
    vg = skia.GradientShader.MakeRadial((VW / 2, VH / 2), VH * 0.68, [D.C("#000000", 0.0), D.C("#000000", 0.34)])
    c.drawRect(skia.Rect.MakeWH(VW, VH), skia.Paint(Shader=vg))

    # Optional floating kinetic stat / year callout (no boxy template bar!)
    if p.get("callout"):
        ct0 = s.at(p.get("callout_at", 0.35))
        ck = D.back(D.clamp((s.t - ct0) / 0.32))
        if ck > 0:
            cy = p.get("callout_y", 340)
            c.save(); c.translate(VW / 2, cy); c.scale(ck, ck)
            csz = min(116, 116 * 940 / max(1, D.text_w(p["callout"], "anton", 116)))
            D.text(c, p["callout"], 0, 0, "anton", csz, p.get("callout_col", D.GOLD), shadow=12)
            if p.get("callout_sub"):
                D.text(c, p["callout_sub"], 0, 74, "black", 34, D.WHITE, 0.95, shadow=6, track=2)
            c.restore()

    # Crisp cinematic cut flash / entrance polish
    if s.t < 0.14:
        flash = 0.28 * (1.0 - s.t / 0.14)
        c.drawRect(skia.Rect.MakeWH(VW, VH), D.paint("#FFF6E5" if p.get("warm_cut") else "#FFFFFF", flash))


def draw_vertical(c, scenes, T, spec):
    s = scene_at(scenes, T)
    if s.kind == "cinematic":
        s.t = T - s.start
        c.save(); c.scale(VS, VS)
        draw_cinematic(c, s, T, spec)
        _vert_text(c, scenes, T, spec, True, minimal=True)
        c.restore()
        return
    if s.kind == "footage" or s.kind in TV.KINDS:
        s.t = T - s.start
        c.save(); c.scale(VS, VS)
        if s.kind == "footage":
            draw_footage(c, s, spec)
        else:
            TV.KINDS[s.kind](c, s, T)
        c.restore()
        c.save()
        c.scale(VS, VS)
        _vert_text(c, scenes, T, spec, True)
        c.restore()
        return
    c.save()
    c.scale(VS, VS)
    archive = getattr(spec, "THEME", "") == "archive"
    dark = s.dark or archive
    # full-frame background in the scene's look
    c.save(); z = VH / H; c.translate(VW / 2, VH / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    if archive:
        D.bg_archive(c, T, True)
    elif s.dark:
        D.bg_dark(c, T)
    else:
        D.bg_light(c, T)
    c.restore()
    # the 16:9 scene on a rounded card
    D.shadow_rrect(c, CARD_X, CARD_Y, CARD_W, CARD_H, CARD_R, 1.0, blur=30, dy=14, strength=0.35)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(CARD_X, CARD_Y, CARD_W, CARD_H), CARD_R, CARD_R), True)
    c.translate(VW / 2 - W * CARD_K / 2, CARD_Y)
    c.scale(CARD_K, CARD_K)
    draw_frame(c, scenes, T, spec)
    c.restore()
    _vert_text(c, scenes, T, spec, dark)
    c.restore()


def _vert_text(c, scenes, T, spec, dark, minimal=False):
    archive = getattr(spec, "THEME", "") == "archive"
    cap_style = getattr(spec, "CAPTION_STYLE", "default")
    is_zelva = cap_style == "zelva"
    fgc = D.WHITE if dark else D.INK
    total_dur = max(0.1, scenes[-1].start + scenes[-1].dur)

    # Top progress bar (keeps forward momentum without cluttering artwork)
    prog = D.clamp(T / total_dur)
    bar_col = getattr(spec, "PILL", None) or (D.GOLD if (archive or minimal or is_zelva) else D.RED)
    bar_h = 5 if is_zelva else 8
    c.drawRect(skia.Rect.MakeXYWH(0, 0, VW, bar_h), D.paint("#000000", 0.30))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, VW * prog, bar_h), D.paint(bar_col, 0.95))

    # Pop-in hook banner (disabled in 'zelva' mode for pure full-bleed art; fades out at 2.7s in minimal mode)
    hook_alpha = 0.0 if is_zelva else 1.0
    if minimal and not is_zelva:
        if T > 2.8:
            hook_alpha = 0.0
        elif T > 2.3:
            hook_alpha = D.clamp(1.0 - (T - 2.3) / 0.5)
    if hook_alpha > 0.01:
        pop = D.back(D.clamp(T / 0.32))
        c.save()
        if not minimal:
            mark = getattr(spec, "CHANNEL", "")
            if mark:
                D.pill(c, VW / 2, 205, mark, "black", 26, getattr(spec, "PILL", None) or (D.RED if not archive else "#8A2B1E"), D.WHITE, hook_alpha, pad=22, track=3)
        hook = getattr(spec, "HOOK", None) or spec.TITLE
        lines = D.wrap(hook.upper(), "anton", 82 if minimal else 92, 960)[:3]
        cy = 245 if minimal else 395
        y0 = cy - (len(lines) - 1) * (46 if minimal else 52)
        c.translate(VW / 2, cy); c.scale(pop, pop); c.translate(-VW / 2, -cy)
        for i, ln in enumerate(lines):
            D.text(c, ln, VW / 2, y0 + i * (92 if minimal else 104), "anton", 82 if minimal else 92, fgc, hook_alpha, shadow=10)
        c.restore()

    # Clean minimal word-by-word captions (Zelva mode: bold uniform bright yellow 1-3 word chunks above YouTube UI)
    cap_y = 1410 if is_zelva else (1495 if minimal else CAP_Y)
    for ch in _vwords(scenes):
        if ch[0]["start"] - 0.02 <= T < (ch[-1]["end"] + 0.25):
            nxt = [x for x in _vwords(scenes) if x[0]["start"] > ch[0]["start"]]
            if nxt and T >= nxt[0][0]["start"] - 0.02:
                continue
            k = D.ease_out(min(1.0, (T - ch[0]["start"]) / 0.07))
            size = 90 if is_zelva else (78 if minimal else 84)
            words = [w["text"].strip(",;:") if is_zelva else w["text"].upper().strip(",.;:") for w in ch]
            ws = [D.text_w(w, "black", size) for w in words]
            gap = size * 0.26
            tot = sum(ws) + gap * (len(ws) - 1)
            sc = min(1.0, 940 / max(1.0, tot)) * ((0.90 + 0.10 * k) if is_zelva else (0.88 + 0.12 * k))
            c.save(); c.translate(VW / 2, cap_y); c.scale(sc, sc)
            x = -tot / 2
            cur = max((i for i, w in enumerate(ch) if w["start"] - 0.02 <= T), default=0)
            for i, (w, wt, word) in enumerate(zip(ch, ws, words)):
                if is_zelva:
                    col = "#FFE02E"
                else:
                    col = D.GOLD if i == cur else D.WHITE
                _cap_text(c, word, x, 0, size, col)
                x += wt + gap
            c.restore()
            break

    # End CTA / loop pill in final 3.2s (skipped in zelva mode to keep frame clean)
    cta = getattr(spec, "CTA", None)
    if cta and not is_zelva and T >= total_dur - 3.2:
        kcta = D.back(D.clamp((T - (total_dur - 3.2)) / 0.35))
        c.save(); c.translate(VW / 2, 1675); c.scale(kcta, kcta)
        D.pill(c, 0, 0, cta.upper(), "black", 30, bar_col, D.INK if bar_col == D.GOLD else D.WHITE, 0.96, pad=26, track=2)
        c.restore()


def probe_events(scenes, spec):
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    for s in scenes:
        s.events = []
        s.probe = True
        s.t = s.dur + 5.0
        TEMPLATES[s.kind](c, s)
        s.probe = False
        s.events = sorted(set(s.events), key=lambda e: e[0])


_G = {}


def _worker(folder, vertical):
    """Windows can't copy a running program (no fork), so each worker loads the video again; the voice comes from the cache."""
    global VERT, VS
    VERT = vertical
    spec = load_spec(Path(folder))
    if getattr(spec, "NATIVE_1080", False):
        VS = 1
    scenes, _ = build(spec)
    probe_events(scenes, spec)
    _G["scenes"], _G["spec"] = scenes, spec


def _render_chunk(args):
    a, b, path = args
    scenes, spec = _G["scenes"], _G["spec"]
    fw, fh = (VW * VS, VH * VS) if VERT else (W, H)
    surf = skia.Surface(fw, fh)
    c = surf.getCanvas()
    paint_frame = draw_vertical if VERT else draw_frame
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{fw}x{fh}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(getattr(spec, "CRF", 19 if VERT and VS > 1 else 18)), "-pix_fmt", "yuv420p", str(path)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        paint_frame(c, scenes, f / FPS, spec)
        pr.stdin.write(surf.makeImageSnapshot().toarray().tobytes())
        if (f - a) % 900 == 0:
            say(f"     frames {f}..")
    pr.stdin.close()
    pr.wait()
    return path


def render_video(scenes, total, spec, out):
    n = int(math.ceil(total * FPS))
    workers = max(1, min(4, os.cpu_count() or 1))
    step = int(math.ceil(n / workers))
    parts = []
    tmp = out.parent / "parts"
    tmp.mkdir(exist_ok=True)
    for i in range(workers):
        a, b = i * step, min(n, (i + 1) * step)
        if a < b:
            parts.append((a, b, tmp / f"p{i}.mp4"))
    _G["scenes"], _G["spec"] = scenes, spec
    if "fork" in mp.get_all_start_methods() and not os.environ.get("ENGINE_SPAWN"):
        pool = mp.get_context("fork").Pool(len(parts))
    else:
        pool = mp.get_context("spawn").Pool(len(parts), _worker, (str(Path(spec.__file__).parent), VERT))
    with pool:
        pool.map(_render_chunk, parts)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p[2].name}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)],
                   check=True)
    for p in parts:
        p[2].unlink()
    lst.unlink()
    tmp.rmdir()


# ------------------------------------------------------------------ sound
def pop():
    t = np.arange(A.n_(0.09)) / SR
    f = 620 + 520 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38) * 0.8


def tick2():
    t = np.arange(A.n_(0.07)) / SR
    return np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 60) * 0.6


def ding():
    t = np.arange(A.n_(0.9)) / SR
    x = (np.sin(2 * np.pi * 1568 * t) + 0.6 * np.sin(2 * np.pi * 2349 * t) + 0.25 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 6)
    x[A.n_(0.07):] += 0.8 * (np.sin(2 * np.pi * 2093 * t[: len(t) - A.n_(0.07)]) * np.exp(-t[: len(t) - A.n_(0.07)] * 5))
    return x * 0.35


def stamp():
    t = np.arange(A.n_(0.4)) / SR
    th = np.sin(2 * np.pi * np.cumsum(90 + 80 * np.exp(-t * 30)) / SR) * np.exp(-t * 14)
    nz = A.lowpass(A.RNG.standard_normal(len(t)) * np.exp(-t * 35), 2500) * 0.5
    return np.tanh((th + nz) * 1.8) * 0.8


def thud():
    t = np.arange(A.n_(0.6)) / SR
    x = np.sin(2 * np.pi * np.cumsum(46 + 40 * np.exp(-t * 20)) / SR) * np.exp(-t * 7)
    return A.lowpass(x, 300) * 0.9


def bell():
    t = np.arange(A.n_(1.4)) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
            ((1180, 1.0, 3.0), (2730, 0.5, 4.5), (3960, 0.3, 6.0), (590, 0.35, 2.5)))
    x[: A.n_(0.003)] *= np.linspace(0, 1, A.n_(0.003))
    return x * 0.35


def clang():
    t = np.arange(A.n_(1.6)) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
            ((220, 0.9, 3.0), (517, 0.6, 3.6), (931, 0.45, 4.5), (1460, 0.3, 6.0)))
    nz = A.bandpass(A.RNG.standard_normal(len(t)), 600, 4000) * np.exp(-t * 30) * 0.8
    return np.tanh((x + nz) * 1.4) * 0.7


def shutter():
    """Crisp mechanical camera/lab click foley."""
    t = np.arange(A.n_(0.14)) / SR
    click1 = A.bandpass(A.RNG.standard_normal(len(t)), 1400, 6500) * np.exp(-t * 90)
    click2 = np.roll(click1, A.n_(0.045)) * 0.7
    click2[: A.n_(0.045)] = 0
    return (click1 + click2) * 0.65


def glass_clink():
    """Realistic petri-dish / glassware clink foley."""
    t = np.arange(A.n_(0.55)) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
            ((2840, 0.9, 14.0), (4190, 0.65, 18.0), (6320, 0.4, 24.0), (1920, 0.35, 11.0)))
    imp = A.bandpass(A.RNG.standard_normal(len(t)), 2200, 8000) * np.exp(-t * 140) * 0.5
    return (x + imp) * 0.35


SFX = {
    "pop": (pop, 0.10), "tick2": (tick2, 0.10), "ding": (ding, 0.16), "stamp": (stamp, 0.40),
    "whoosh": (lambda: A.whoosh(0.45, True), 0.16), "swipe": (lambda: A.whoosh(0.32, True), 0.10),
    "boom": (lambda: A.boom(1.8, 52), 0.42), "riser": (lambda: A.riser(1.0), 0.20),
    "thud": (thud, 0.30), "bell": (bell, 0.20), "clang": (clang, 0.30),
    "shutter": (shutter, 0.24), "glass": (glass_clink, 0.26), "heartbeat": (A.heartbeat, 0.28),
}


def kick():
    t = np.arange(A.n_(0.35)) / SR
    f = 48 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare():
    t = np.arange(A.n_(0.22)) / SR
    return A.bandpass(A.RNG.standard_normal(len(t)), 900, 5000) * np.exp(-t * 22) * 0.7


def music(total, drums_at, bpm=96):
    """A light, steady 'explainer' bed: pad chords, a plucked arpeggio, bass and soft drums."""
    beat = 60 / bpm
    bar = beat * 4
    prog = [("A2", "E3", "A3", "C4", "E4"), ("F2", "C3", "A3", "C4", "F4"), ("C3", "G3", "C4", "E4", "G4"), ("G2", "D3", "G3", "B3", "D4")]
    arp = [("A4", "C5", "E5", "A5"), ("A4", "C5", "F5", "A5"), ("G4", "C5", "E5", "G5"), ("G4", "B4", "D5", "G5")]
    N = A.n_(total + 2)
    out = np.zeros((N, 2))
    x, k = 0.0, 0
    while x < total + 1:
        ch = prog[k % 4]
        A.place(out, x, A.pad_chord(ch[1:], bar + 1.2, bright=0.35), 0.30)
        root = A.note(ch[0])
        for bt in (0, 1.5, 2, 3.5):
            tt = np.arange(A.n_(beat * 0.9)) / SR
            bs = np.sin(2 * np.pi * root * tt) * np.exp(-tt * 3.5)
            A.place(out, x + bt * beat, A.lowpass(bs, 400), 0.16)
        for i in range(8):
            nm = arp[k % 4][(i * 3) % 4] if i % 2 else arp[k % 4][i % 4]
            A.place(out, x + i * beat / 2, A.pan(A.pluck(A.note(nm), 0.6), 0.4 * math.sin(i * 1.9)), 0.045)
        if x >= drums_at:
            for bt in range(4):
                tb = x + bt * beat
                if bt in (0, 2):
                    A.place(out, tb, kick(), 0.22)
                else:
                    A.place(out, tb, snare(), 0.06)
                A.place(out, tb + beat / 2, A.tick(True), 0.035)
        x += bar; k += 1
    return out[: A.n_(total)]


def music_doc(total, pulse_at, bpm=60):
    """A slow, dark documentary bed in D minor: a low drone, long pad chords, sparse piano notes and,
    from the first chapter on, a soft heartbeat-like pulse."""
    beat = 60 / bpm
    bar = beat * 4
    prog = [("D2", "D3", "F3", "A3"), ("A#1", "A#2", "D3", "F3"), ("G1", "G2", "A#2", "D3"), ("A1", "A2", "C#3", "E3")]
    mel = [("A4", "F4", "D4", "E4"), ("F4", "D4", "A#3", "C4"), ("D4", "A#3", "G3", "A3"), ("E4", "C#4", "A3", "E4")]
    N = A.n_(total + 3)
    out = np.zeros((N, 2))
    tt = np.arange(N) / SR
    drone = (np.sin(2 * np.pi * A.note("D2") * tt) + 0.5 * np.sin(2 * np.pi * A.note("A2") * tt)) * (0.75 + 0.25 * np.sin(tt * 0.35))
    out += np.stack([drone, drone], 1) * 0.05
    x, k = 0.0, 0
    rnd = np.random.default_rng(3)
    while x < total + 1:
        ch = prog[k % 4]
        A.place(out, x, A.pad_chord(ch[1:], bar * 2 + 1.6, bright=0.22), 0.34)
        A.place(out, x, A.lowpass(np.sin(2 * np.pi * A.note(ch[0]) * np.arange(A.n_(bar * 2)) / SR)
                                  * np.exp(-np.arange(A.n_(bar * 2)) / SR * 0.6), 200), 0.12)
        for i, nm in enumerate(mel[k % 4]):
            if rnd.random() < 0.8:
                A.place(out, x + i * beat * 2 + rnd.uniform(0, 0.12), A.pan(A.pluck(A.note(nm), 2.2), 0.3 * math.sin(i * 2.1 + k)), 0.05)
        if x >= pulse_at:
            for b in range(2):
                A.place(out, x + b * bar, A.heartbeat(), 0.10)
        x += bar * 2; k += 1
    return A.verb(out[: A.n_(total)], 0.3)


def box_smooth(x, m):
    """Same result as np.convolve(x, np.ones(m) / m, "same"), in linear time.

    np.convolve is direct, so a 0.35 s window over a 10-minute track was
    about 5e11 multiply-adds; a running sum needs one pass.
    """
    n = len(x)
    if m <= 1 or n == 0:
        return np.asarray(x, dtype=float).copy()
    if m > n:                                          # tiny input: output is m long, cheap anyway
        return np.convolve(x, np.ones(m) / m, "same")
    cs = np.concatenate(([0.0], np.cumsum(x, dtype=np.float64)))
    i = np.arange(n)
    hi = np.minimum(i + (m - 1) // 2, n - 1)          # last sample in the window
    lo = np.maximum(i + (m - 1) // 2 - m + 1, 0)      # first sample in the window
    return (cs[hi + 1] - cs[lo]) / m


def mix_audio(scenes, total, spec):
    N = A.n_(total)
    voice = np.zeros(N)
    speech = np.zeros(N)
    for s in scenes:
        for t0, a in s.audio:
            i0 = A.n_(s.start + t0)
            i1 = min(N, i0 + len(a))
            voice[i0:i1] += a[: i1 - i0]
        for a0, a1 in s.line_spans:
            speech[A.n_(s.start + a0):A.n_(s.start + a1)] = 1.0
    pk = np.max(np.abs(voice)) or 1.0
    voice = voice / pk * 0.85
    ramp = A.n_(0.35)
    speech = box_smooth(speech, ramp)
    first_chapter = next((s.start for s in scenes if s.kind in ("title", "chapter")), 0.0)
    if getattr(spec, "MUSIC", "") == "doc":
        mus = music_doc(total, first_chapter, getattr(spec, "BPM", 60))
    else:
        mus = music(total, first_chapter, getattr(spec, "BPM", 96))
    mus *= (1.0 - 0.55 * speech)[:, None]
    fx = np.zeros((N, 2))
    for s in scenes:
        for t0, kind in s.events:
            at = s.start + t0
            if isinstance(kind, tuple):
                x = at
                while x < s.start + kind[1]:
                    kk = (x - at) / max(0.01, kind[1] - t0)
                    A.place(fx, x, A.tick(int(x * 20) % 2 == 0), 0.05)
                    x += 1 / (22 - 14 * kk)
                continue
            if kind == "riser":
                at -= 0.9
            fn, g = SFX.get(kind, (None, 0))
            if fn:
                A.place(fx, at, fn(), g)
        if s.kind != "endcard" and s.i > 0:
            A.place(fx, s.start - 0.15, A.whoosh(0.35, True), 0.07)
    fx = A.verb(fx, 0.12)
    out = np.stack([voice, voice], 1) + mus * 0.55 + fx
    return out


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def loudnorm(src, dst, target=-14.0):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af, "-ar", str(SR), str(dst)], check=True)


# ------------------------------------------------------------------ subtitles, chapters, upload text
def ts(sec, comma=True):
    h, r = divmod(sec, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", "," if comma else ".")


def srt(scenes):
    cues = []
    for s in scenes:
        for a0, a1 in s.line_spans:
            ws = [w for w in s.words if a0 - 0.01 <= w["start"] <= a1 + 0.01]
            cur = []
            for w in ws:
                cur.append(w)
                txt = " ".join(x["text"] for x in cur)
                if len(cur) >= 8 or len(txt) > 40 or re.search(r"[.!?,;:]$", w["text"]) and len(cur) >= 3:
                    cues.append((s.start + cur[0]["start"], s.start + cur[-1]["end"] + 0.15, txt)); cur = []
            if cur:
                cues.append((s.start + cur[0]["start"], s.start + cur[-1]["end"] + 0.15, " ".join(x["text"] for x in cur)))
    out = []
    for i, (a, b, txt) in enumerate(cues, 1):
        if i < len(cues):
            b = min(b, cues[i][0] - 0.01)
        out.append(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n")
    return "\n".join(out)


def chapters(scenes):
    out = ["0:00 Intro"]
    for s in scenes:
        if s.kind == "chapter":
            m, sec = divmod(int(s.start), 60)
            out.append(f"{m}:{sec:02d} {s.p.get('chapter_name', s.p['title'].title())}")
    return out


def upload_txt(up, chaps):
    desc = up["description"].replace("{CHAPTERS}", "\n".join(chaps))
    return (f"TITLE\n{up['title']}\n\nDESCRIPTION\n{desc}\n\nTAGS\n{', '.join(up['tags'])}\n\n"
            f"PINNED COMMENT\n{up['pinned']}\n\n"
            "WHEN YOU UPLOAD\n- Altered or synthetic content: YES (AI voice).\n- Made for kids: No.\n"
            "- Subtitles: upload subtitles.srt (Subtitles -> Add language English -> Upload file -> With timing).\n"
            "- Thumbnail: upload thumbnail.jpg.\n- End screen: add 'Subscribe' + 'Best for viewer' on the empty box at the end.\n")


# ------------------------------------------------------------------ main
def make(folder, mode="full", vertical=False):
    global VERT, VS
    VERT = vertical
    spec = load_spec(folder)
    if getattr(spec, "NATIVE_1080", False):
        VS = 1
    out = OUT / spec.SLUG
    out.mkdir(parents=True, exist_ok=True)
    if mode in ("full", "thumb") and hasattr(spec, "thumbnail") and not VERT:
        surf = skia.Surface(1280, 720)
        spec.thumbnail(surf.getCanvas())
        surf.makeImageSnapshot().save(str(out / "thumbnail.png"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out / "thumbnail.png"), "-q:v", "2", str(out / "thumbnail.jpg")], check=True)
        (out / "thumbnail.png").unlink()
        say(f"thumbnail: {out / 'thumbnail.jpg'}")
        if mode == "thumb":
            return
    say("1/4  Voice...")
    scenes, total = build(spec)
    say(f"     {len(scenes)} scenes, {total / 60:.1f} min")
    (out / "plan.json").write_text(json.dumps([{"i": s.i, "kind": s.kind, "start": round(s.start, 2), "dur": round(s.dur, 2),
                                                "lines": s.lines} for s in scenes], indent=1), encoding="utf-8")
    if mode == "check":     # voice + every timing cue, no pictures: finds a wrong setting or a cue word that is never spoken
        probe_events(scenes, spec)
        say("OK")
        return
    if mode == "stills" and VERT:
        cols, tw, th = 6, 270, 480
        surf = skia.Surface(VW * VS, VH * VS)
        c = surf.getCanvas()
        thumbs = []
        for sc in scenes:
            draw_vertical(c, scenes, sc.start + max(0.5, sc.dur - 0.35), spec)
            thumbs.append(surf.makeImageSnapshot().resize(tw, th))
        rows = math.ceil(len(thumbs) / cols)
        big = skia.Surface(tw * cols, th * rows)
        bc = big.getCanvas(); bc.clear(skia.ColorBLACK)
        for i, im in enumerate(thumbs):
            bc.drawImage(im, (i % cols) * tw, (i // cols) * th)
        big.makeImageSnapshot().save(str(out / "sheet.png"))
        say(str(out / "sheet.png"))
        return
    if mode == "stills":
        cols = 6
        thumbs = []
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        for s in scenes:
            T = s.start + max(0.5, s.dur - 0.35)
            draw_frame(c, scenes, T, spec)
            thumbs.append(surf.makeImageSnapshot().resize(480, 270))
        rows = math.ceil(len(thumbs) / cols)
        big = skia.Surface(480 * cols, 270 * rows)
        bc = big.getCanvas(); bc.clear(skia.ColorBLACK)
        for i, im in enumerate(thumbs):
            bc.drawImage(im, (i % cols) * 480, (i // cols) * 270)
        big.makeImageSnapshot().save(str(out / "sheet.png"))
        say(str(out / "sheet.png"))
        return
    say("2/4  Pictures...")
    silent = out / "silent.mp4"
    render_video(scenes, total, spec, silent)
    say("3/4  Sound...")
    raw = out / "mix_raw.wav"
    write_wav(raw, mix_audio(scenes, total, spec))
    norm = out / "mix.wav"
    loudnorm(raw, norm)
    raw.unlink()
    say("4/4  Final video...")
    final = out / "final.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(norm), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(final)], check=True)
    norm.unlink()
    if VERT:   # cover frame for the upload (1080x1920)
        surf = skia.Surface(VW * VS, VH * VS)
        draw_vertical(surf.getCanvas(), scenes, min(total - 0.1, scenes[0].start + scenes[0].dur * 0.8), spec)
        surf.makeImageSnapshot().resize(VW, VH).save(str(out / "cover.png"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out / "cover.png"), "-q:v", "2", str(out / "cover.jpg")], check=True)
        (out / "cover.png").unlink()
    (out / "subtitles.srt").write_text(srt(scenes), encoding="utf-8")
    chaps = chapters(scenes)
    up = getattr(spec, "UPLOAD", None)
    if up:
        (out / "UPLOAD.txt").write_text(upload_txt(up, chaps), encoding="utf-8")
        (out / "metadata.json").write_text(json.dumps({**up, "chapters": chaps, "length_sec": round(total, 1)}, indent=1), encoding="utf-8")
    say(f"DONE: {final}  ({total / 60:.1f} min)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    f = Path(sys.argv[1]).resolve()
    mode = "stills" if "--stills" in sys.argv else "thumb" if "--thumb" in sys.argv else "check" if "--check" in sys.argv else "full"
    make(f, mode, vertical="--vertical" in sys.argv)
