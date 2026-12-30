"""What If Lab Shorts engine - viral style.

    python engine.py <short_folder>             # make the Short (real voice)
    python engine.py <short_folder> --stills    # contact sheet only (fast look)

A Short folder (next to this one) holds:
    spec.py      - script lines, shots, counters (HUD), sound events, upload text
    scenes.glsl  - vec3 sceneColor(vec2 uv, inout float expo)  using the shared lib.glsl

Style (from this month's viral What-If Shorts): hook title on the first line, one big live
counter on screen the whole time, small 1-3 word captions with the key word in yellow,
a punch-in zoom on every cut and on key words, 20-30 seconds, the end loops into the start.
"""
from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
APP = ROOT.parents[1]
sys.path.insert(0, str(ROOT))
import audio  # noqa: E402
import kokoro_voice  # noqa: E402

W, H, FPS = 1080, 1920, 30          # layout size: every spec draws in these units
# Output is rendered SCALE times bigger. 2 = 4K (2160x3840), which YouTube serves
# with its better encoder; set SHORTS_SCALE=1 for a quick 1080p test render.
SCALE = max(1, int(os.environ.get("SHORTS_SCALE", "2")))
OW, OH = W * SCALE, H * SCALE
SR = audio.SR
VOICE, RATE, PITCH = "en-US-GuyNeural", "+10%", "-2Hz"
# Free local voice (Kokoro). Used when its model files are in engine/models
# (download_models.py fetches them); SHORTS_VOICE=edge forces the online voice.
KOKORO_VOICE = os.environ.get("KOKORO_VOICE", "am_michael")
KOKORO_SPEED = float(os.environ.get("KOKORO_SPEED", "1.08"))
LEAD, GAP, CUT_EARLY, TAIL = 0.05, 0.08, 0.06, 0.35

FONT_BIG = str(APP / "fonts" / "Anton-Regular.ttf")
FONT_CAP = str(APP / "clip-factory" / "fonts" / "Montserrat-Black.ttf")
_inter = Path("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")
FONT_LAB = str(_inter) if _inter.exists() else str(APP / "clip-factory" / "fonts" / "Montserrat-ExtraBold.ttf")

YELLOW = (255, 212, 0)
WHITE = (255, 255, 255)
RED = (255, 72, 64)
CYAN = (80, 220, 255)

CACHE = ROOT / "cache"
TEX = ROOT / "tex"


def say(m):
    print(m, flush=True)


# ------------------------------------------------------------------ fonts / text helpers
_fonts: dict = {}


def font(path, size):
    key = (path, int(size))
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, int(size))
    return _fonts[key]


def _sc(v, s):
    if isinstance(v, (int, float)):
        return v * s
    return type(v)(_sc(x, s) for x in v)


class ScaledDraw:
    """ImageDraw that takes 1080x1920 layout units and draws SCALE times bigger."""

    def __init__(self, d, s):
        self._d, self._s = d, s

    def _font(self, f):
        return font(f.path, f.size * self._s) if f is not None and self._s != 1 else f

    def _kw(self, kw):
        for k in ("width", "radius", "stroke_width", "spacing"):
            if k in kw and kw[k] is not None:
                kw[k] = int(round(kw[k] * self._s))
        if "font" in kw:
            kw["font"] = self._font(kw["font"])
        return kw

    def text(self, xy, text, *a, **kw):
        return self._d.text(_sc(xy, self._s), text, *a, **self._kw(kw))

    def textlength(self, text, *a, **kw):
        return self._d.textlength(text, *a, **self._kw(kw)) / self._s

    def textbbox(self, xy, text, *a, **kw):
        return tuple(v / self._s for v in self._d.textbbox(_sc(xy, self._s), text, *a, **self._kw(kw)))

    def rounded_rectangle(self, xy, radius=0, *a, **kw):
        return self._d.rounded_rectangle(_sc(xy, self._s), radius * self._s, *a, **self._kw(kw))

    def __getattr__(self, name):           # ellipse, rectangle, line, polygon, arc, pieslice ...
        fn = getattr(self._d, name)
        if not callable(fn):
            return fn
        return lambda xy, *a, **kw: fn(_sc(xy, self._s), *a, **self._kw(kw))


def spaced(d, xy, text, f, fill, spacing=4, anchor="mm", stroke=0, stroke_fill=(0, 0, 0)):
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1], stroke_width=stroke, stroke_fill=stroke_fill)
        x += w + spacing
    return total


def tabular(d, cx, cy, text, f, fill, stroke=0, stroke_fill=(0, 0, 0, 255)):
    """Digits in fixed-width cells so a running counter doesn't wobble."""
    cell = max(d.textlength(c, font=f) for c in "0123456789")
    ws = [cell if ch.isdigit() else d.textlength(ch, font=f) for ch in text]
    x = cx - sum(ws) / 2
    for ch, w in zip(text, ws):
        d.text((x + w / 2, cy), ch, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill)
        x += w
    return sum(ws)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ voice
async def _tts(text, path):
    import edge_tts
    import edge_tts.network as net
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if proxy and os.path.exists("/root/.ccr/ca-bundle.crt"):  # cloud machine proxy (verification stays on)
        net.SSL_CTX.load_verify_locations("/root/.ccr/ca-bundle.crt")
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary", proxy=proxy)
    words = []
    with open(path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def tokens(text):
    return [w for w in text.split() if re.search(r"\w", w)]


def use_kokoro():
    return os.environ.get("SHORTS_VOICE", "edge") == "kokoro" and kokoro_voice.available()


def voice_line(text):
    """(audio, words) for one line, cached by text+voice. Word times relative to the trimmed start."""
    if use_kokoro():
        return kokoro_voice.line(text, KOKORO_VOICE, KOKORO_SPEED, SR, CACHE)
    CACHE.mkdir(exist_ok=True)
    h = hashlib.sha1(f"{VOICE}|{RATE}|{PITCH}|{text}".encode()).hexdigest()[:16]
    mp3, js = CACHE / f"v_{h}.mp3", CACHE / f"v_{h}.json"
    if not (mp3.exists() and js.exists()):
        for attempt in range(4):
            try:
                wb = asyncio.run(_tts(text, mp3))
                js.write_text(json.dumps(wb))
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 3:
                    raise
                say(f"  voice retry ({exc})")
    wb = json.loads(js.read_text())
    a = decode(mp3)
    idx = np.where(np.abs(a) > 0.012)[0]
    s0 = max(0, idx[0] - int(0.01 * SR)); s1 = min(len(a), idx[-1] + int(0.06 * SR))
    a = a[s0:s1]
    off = s0 / SR
    toks = tokens(text)
    words = []
    if len(wb) != len(toks) and sum(len(b["text"].split()) for b in wb) == len(toks):
        # the voice sometimes times two words as one ("12 hours"): share that time by word length
        split, i = [], 0
        for b in wb:
            parts = b["text"].split()
            mine = toks[i:i + len(parts)]; i += len(parts)
            tot = sum(len(x) + 1 for x in mine); x0 = b["start"]
            for w in mine:
                dd = (b["end"] - b["start"]) * (len(w) + 1) / tot
                split.append({"text": w, "start": x0, "end": x0 + dd}); x0 += dd
        wb = split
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


def core(w):
    return re.sub(r"[^\w']", "", w).lower()


# ------------------------------------------------------------------ plan
@dataclass
class Shot:
    id: int
    start: float
    end: float
    line: int
    P: list = field(default_factory=list)
    O: list = field(default_factory=list)

    @property
    def dur(self):
        return self.end - self.start


class Ctx:
    """What a spec sees: word times, line spans, shots."""

    def __init__(self, words, spans, shots, total):
        self.words, self.spans, self.shots, self.total = words, spans, shots, total
        self.zc = (1.0, (0.0, 0.0))

    def px(self, x, y):
        """Shader uv point -> pixel on the frame, following the camera punch/shake (for labels in spec.draw)."""
        z, (cx, cy) = self.zc
        return W / 2 + (x - cx) * z * H, H / 2 - (y - cy) * z * H

    def w(self, word, line=None, nth=0, which="start"):
        hits = [x for x in self.words if core(x["text"]) == core(word) and (line is None or x["line"] == line)]
        if not hits:
            raise KeyError(f"word '{word}' not found (line {line})")
        return hits[nth][which]

    def line(self, i):
        return self.spans[i]          # (start, end)

    def shot(self, i):
        return self.shots[i]


def load_spec(folder: Path):
    sp = importlib.util.spec_from_file_location("spec_" + folder.name.replace("-", "_"), folder / "spec.py")
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def build_plan(spec):
    global VOICE, RATE, PITCH
    if hasattr(spec, "VOICE"):
        VOICE = spec.VOICE
        RATE = getattr(spec, "RATE", RATE)
        PITCH = getattr(spec, "PITCH", PITCH)
        os.environ["SHORTS_VOICE"] = "edge"
    say("1/5  Voice...")
    parts, words, spans = [], [], []
    t = LEAD
    for i, ln in enumerate(spec.LINES):
        a, ws = voice_line(ln["text"])
        parts.append((t, a))
        for w in ws:
            words.append({"line": i, "text": w["text"], "start": t + w["start"], "end": t + w["end"]})
        spans.append((t, t + len(a) / SR))
        t += len(a) / SR + ln.get("gap", GAP)
    total = spans[-1][1] + getattr(spec, "TAIL", TAIL)
    total = round(total * FPS) / FPS
    # shots
    shots = []
    for i, ln in enumerate(spec.LINES):
        for j, sh in enumerate(ln["shots"]):
            sid, at = (sh, None) if isinstance(sh, int) else sh
            if i == 0 and j == 0:
                st = 0.0
            elif at is None:
                st = spans[i][0] - CUT_EARLY
            else:
                hits = [x for x in words if x["line"] == i and core(x["text"]) == core(at)]
                if not hits:
                    raise KeyError(f"cut word '{at}' not in line {i}")
                st = hits[0]["start"] - CUT_EARLY
            st = round(st * FPS) / FPS
            shots.append(Shot(sid, st, 0.0, i))
    for k, s in enumerate(shots):
        s.end = shots[k + 1].start if k + 1 < len(shots) else total
    ctx = Ctx(words, spans, shots, total)
    for k, s in enumerate(shots):
        P, O = spec.params(k, s, ctx) if hasattr(spec, "params") else ([], [])
        s.P, s.O = list(P), list(O)
    vo = np.zeros(int(total * SR) + SR)
    for at, a in parts:
        st = int(at * SR); vo[st:st + len(a)] += a
    vo = vo[: int(round(total * SR))]
    vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
    say(f"     {len(spec.LINES)} lines, {len(shots)} shots, {total:.2f}s")
    return ctx, vo


# ------------------------------------------------------------------ captions
NUMS = {"zero": "0", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
        "eight": "8", "nine": "9", "ten": "10", "twenty": "20", "thirty": "30", "hundred": "100"}


def caption_chunks(ctx, spec):
    """Groups of 1-3 words, broken at punctuation; each shown until the next starts."""
    keys = {core(k) for k in getattr(spec, "KEYS", [])}
    swap = dict(NUMS)
    swap.update({k.lower(): v for k, v in getattr(spec, "CAPS", {}).items()})
    chunks = []
    cur = []
    for i, w in enumerate(ctx.words):
        cur.append(w)
        nxt = ctx.words[i + 1] if i + 1 < len(ctx.words) else None
        ends = bool(re.search(r"[,.?!:;…]$|\.\.\.$", w["text"]))
        newline = nxt is not None and nxt["line"] != w["line"]
        chars = sum(len(x["text"]) for x in cur)
        if nxt is None or ends or newline or len(cur) >= 3 or chars >= 13:
            chunks.append(cur); cur = []
    out = []
    for k, ch in enumerate(chunks):
        st = ch[0]["start"]
        en = chunks[k + 1][0]["start"] if k + 1 < len(chunks) else ch[-1]["end"] + 0.3
        if k + 1 < len(chunks) and chunks[k + 1][0]["line"] != ch[0]["line"]:
            en = min(en, ch[-1]["end"] + 0.25)
        toks = []
        for x in ch:
            raw = re.sub(r"[.,;:!?…]+$", "", x["text"]).replace("...", "")
            c = core(raw)
            disp = swap.get(c, raw)
            hot = c in keys or bool(re.search(r"\d", disp))
            toks.append((disp, hot))
        out.append({"start": st, "end": en, "toks": toks, "line": ch[0]["line"]})
    return out


def draw_caption(d, chunk, T):
    age = T - chunk["start"]
    pop = 1 + 0.16 * (1 - ease_out(age / 0.09))
    f = font(FONT_CAP, 82 * pop)
    sp = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w, _ in chunk["toks"]]
    total = sum(widths) + sp * (len(widths) - 1)
    if total > 900:   # shrink very long chunks
        f = font(FONT_CAP, 82 * pop * 900 / total)
        sp = d.textlength(" ", font=f)
        widths = [d.textlength(w, font=f) for w, _ in chunk["toks"]]
        total = sum(widths) + sp * (len(widths) - 1)
    x = W / 2 - total / 2
    y = 1235
    for (w, hot), ww in zip(chunk["toks"], widths):
        d.text((x + 5, y + 7), w, font=f, fill=(0, 0, 0, 150), anchor="lm")
        d.text((x, y), w, font=f, fill=(YELLOW if hot else WHITE) + (255,), anchor="lm", stroke_width=8,
               stroke_fill=(0, 0, 0, 255))
        x += ww + sp


# ------------------------------------------------------------------ HUD + title
def draw_title(d, spec, T, a=1.0):
    l1, l2 = spec.TITLE
    pop = 1 + 0.22 * (1 - ease_out(T / 0.22))
    A = int(255 * a)
    size = getattr(spec, "TITLE_SIZE", 112)
    for i, (txt, col) in enumerate(((l1, WHITE), (l2, YELLOW))):
        f = font(FONT_BIG, size * pop)
        y = 300 + i * size * 1.08 * pop
        d.text((W / 2 + 6, y + 8), txt, font=f, fill=(0, 0, 0, int(A * .55)), anchor="mm")
        d.text((W / 2, y), txt, font=f, fill=col + (A,), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, A))


def draw_hud(d, spec, hud, T, a=1.0):
    """hud: dict(label, value, color=, bar=0..1, sub=)."""
    A = int(255 * a)
    # sim label with a blinking red "recording" dot
    lab = getattr(spec, "HUD_LABEL", None) or f"SIM {spec.NUM:03d}  ·  {spec.HUD}"
    f = font(FONT_LAB, 27)
    wlab = spaced(d, (W / 2 + 16, 178), lab, f, (255, 255, 255, int(A * .78)), spacing=4)
    if int(T * 2) % 2 == 0:
        cx = W / 2 - wlab / 2 - 10
        d.ellipse([cx - 9, 169, cx + 9, 187], fill=RED + (A,))
    if not hud:
        return
    col = hud.get("color", YELLOW)
    spaced(d, (W / 2, 248), hud["label"], font(FONT_LAB, 36), col + (A,), spacing=5, stroke=3, stroke_fill=(0, 0, 0, int(A * .7)))
    fv = font(FONT_BIG, hud.get("size", 150))
    tabular(d, W / 2 + 5, 372 + 7, hud["value"], fv, (0, 0, 0, int(A * .5)))
    tabular(d, W / 2, 372, hud["value"], fv, hud.get("vcolor", WHITE) + (A,), stroke=6, stroke_fill=(0, 0, 0, A))
    if hud.get("bar") is not None:
        b = min(max(hud["bar"], 0), 1)
        x0, x1, y0 = W / 2 - 290, W / 2 + 290, 478
        d.rounded_rectangle([x0, y0, x1, y0 + 22], 11, fill=(0, 0, 0, int(A * .55)), outline=(255, 255, 255, int(A * .7)), width=3)
        if b > 0.005:
            d.rounded_rectangle([x0 + 5, y0 + 5, x0 + 5 + (x1 - x0 - 10) * b, y0 + 17], 6, fill=col + (A,))
    if hud.get("sub"):
        spaced(d, (W / 2, 478 + (52 if hud.get("bar") is not None else 8)), hud["sub"], font(FONT_LAB, 30),
               (255, 255, 255, int(A * .9)), spacing=4, stroke=3, stroke_fill=(0, 0, 0, int(A * .7)))


# ------------------------------------------------------------------ renderer
VS = """#version 330
in vec2 in_pos;
void main(){ gl_Position = vec4(in_pos, 0., 1.); }"""

TEXTURES = "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/"


def get_textures():
    import urllib.request
    TEX.mkdir(exist_ok=True)
    for name in ("earth_atmos_2048.jpg", "earth_lights_2048.png", "earth_clouds_1024.png", "moon_1024.jpg"):
        if not (TEX / name).exists():
            urllib.request.urlretrieve(TEXTURES + name, TEX / name)
    cl = TEX / "clouds_alpha.png"
    if not cl.exists():
        Image.open(TEX / "earth_clouds_1024.png").convert("RGBA").split()[3].save(cl)


def load_tex(ctx, path, mode="RGB"):
    im = Image.open(path).convert(mode).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    tex = ctx.texture(im.size, len(mode), im.tobytes())
    tex.build_mipmaps()
    tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    tex.repeat_x, tex.repeat_y = True, False
    return tex


def shader_source(folder: Path):
    return (ROOT / "lib.glsl").read_text() + "\n" + (folder / "scenes.glsl").read_text() + "\n" + (ROOT / "post.glsl").read_text()


class Renderer:
    def __init__(self, folder: Path):
        get_textures()
        try:
            self.ctx = moderngl.create_standalone_context(backend="egl")   # Linux without a screen
        except Exception:
            self.ctx = moderngl.create_standalone_context()                # Windows / macOS
        self.prog = self.ctx.program(vertex_shader=VS, fragment_shader=shader_source(folder))
        vbo = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self.vao = self.ctx.vertex_array(self.prog, [(vbo, "2f", "in_pos")])
        self.fbo = self.ctx.simple_framebuffer((OW, OH), components=4)
        self.tex = [load_tex(self.ctx, TEX / "earth_atmos_2048.jpg"), load_tex(self.ctx, TEX / "earth_lights_2048.png"),
                    load_tex(self.ctx, TEX / "clouds_alpha.png", "L"), load_tex(self.ctx, TEX / "moon_1024.jpg")]
        self.prog["R"].value = (OW, OH)
        for name, unit in (("earthTex", 0), ("lightsTex", 1), ("cloudTex", 2), ("moonTex", 3)):
            if name in self.prog:
                self.prog[name].value = unit

    def _set(self, name, val):
        if name in self.prog:
            u = self.prog[name]
            if name in ("P", "O"):
                n = u.array_length
                vals = [float(x) for x in (list(val) + [0.0] * 8)[:n]]
                u.value = vals[0] if n == 1 else tuple(vals)   # the compiler may shrink an array to 1
            else:
                u.value = val

    def frame(self, shot, t, T, zoom, cam):
        self.fbo.use()
        for i, tx in enumerate(self.tex):
            tx.use(i)
        self._set("S", shot.id); self._set("t", t); self._set("D", shot.dur); self._set("G", T)
        self._set("Z", zoom); self._set("CAM", cam); self._set("P", shot.P); self._set("O", shot.O)
        self.vao.render(moderngl.TRIANGLES)
        return np.frombuffer(self.fbo.read(components=3), np.uint8).reshape(OH, OW, 3)[::-1]


# ------------------------------------------------------------------ the frame
class Look:
    """Camera punches, shake, flashes, title, HUD and captions for one Short."""

    def __init__(self, spec, ctx):
        self.spec, self.ctx = spec, ctx
        self.caps = caption_chunks(ctx, spec)
        self.cuts = [s.start for s in ctx.shots]
        punch_words = {core(p) for p in getattr(spec, "PUNCH", [])}
        self.punch_t = [w["start"] for w in ctx.words if core(w["text"]) in punch_words]
        self.fx = spec.fx(ctx) if hasattr(spec, "fx") else {}
        self.title_end = ctx.spans[0][1] + 0.35
        self.loop_at = ctx.spans[-1][1] + 0.05 if getattr(spec, "LOOP_TITLE", False) else None

    def camera(self, T, shot):
        z = 1.0
        last = max([c for c in self.cuts if c <= T + 1e-6], default=0.0)
        if last > 0:
            z += 0.09 * (1 - ease_out((T - last) / 0.22))
        for p in self.punch_t:
            if 0 <= T - p < 0.6:
                z += 0.05 * (1 - ease_out((T - p) / 0.55))
        cam = [0.0, 0.0]
        for (t0, amp) in self.fx.get("shake", []):
            if 0 <= T - t0 < 0.6:
                k = amp * np.exp(-(T - t0) / 0.18)
                cam[0] += k * np.sin(T * 93.1) * 0.02; cam[1] += k * np.cos(T * 71.7) * 0.02
        self.ctx.zc = (z, tuple(cam))
        return z, tuple(cam)

    def overlay(self, img, shot, k, t, T):
        lay = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
        d = ScaledDraw(ImageDraw.Draw(lay), SCALE)
        if hasattr(self.spec, "draw_under"):      # pictures that belong below the title, numbers and captions
            self.spec.draw_under(d, k, shot, t, T, self.ctx)
        if T < self.title_end:
            draw_title(d, self.spec, T, 1 - ease((T - self.title_end + 0.15) / 0.15))
        elif self.loop_at is not None and T >= self.loop_at:
            # loop ending: the hook title comes back so the replay feels seamless
            draw_title(d, self.spec, 99.0, ease((T - self.loop_at) / 0.12))
        else:
            hud = self.spec.hud(k, shot, t, T, self.ctx) if hasattr(self.spec, "hud") else None
            draw_hud(d, self.spec, hud, T, ease((T - self.title_end) / 0.2))
        for c in self.caps:
            if c["start"] <= T < c["end"]:
                draw_caption(d, c, T)
                break
        extra = getattr(self.spec, "draw", None)
        if extra:
            extra(d, k, shot, t, T, self.ctx)
        box = lay.getbbox()
        out = img
        if box:
            x0, y0, x1, y1 = box
            o = np.asarray(lay.crop(box), dtype=np.float32)
            a = o[..., 3:4] / 255.0
            out = img.copy()
            out[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - a) + o[..., :3] * a).astype(np.uint8)
        fl = 0.0
        for (t0, s) in self.fx.get("flash", []):
            if 0 <= T - t0 < 0.5:
                fl = max(fl, s * np.exp(-(T - t0) / 0.1))
        if fl > 0.01:
            out = (out + (255 - out.astype(np.float32)) * fl).astype(np.uint8)
        return np.ascontiguousarray(out)


def shot_at(ctx, T):
    k = 0
    while k + 1 < len(ctx.shots) and T >= ctx.shots[k + 1].start - 1e-6:
        k += 1
    return k, ctx.shots[k]


def render(folder, spec, ctx, path):
    r = Renderer(folder)
    look = Look(spec, ctx)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16" if SCALE == 1 else "19",
                            "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    n = int(round(ctx.total * FPS))
    for f in range(n):
        T = f / FPS
        k, s = shot_at(ctx, T)
        z, cam = look.camera(T, s)
        img = r.frame(s, T - s.start, T, z, cam)
        enc.stdin.write(look.overlay(img, s, k, T - s.start, T).tobytes())
        if f % 150 == 0:
            say(f"     frame {f}/{n}")
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("video encoder failed")


def stills(folder, spec, ctx, out):
    r = Renderer(folder)
    look = Look(spec, ctx)
    sheet = []
    for k, s in enumerate(ctx.shots):
        for fr in (0.08, 0.5, 0.92):
            T = s.start + s.dur * fr
            z, cam = look.camera(T, s)
            img = look.overlay(r.frame(s, T - s.start, T, z, cam), s, k, T - s.start, T)
            sheet.append(Image.fromarray(img).resize((270, 480)))
    cols = 9
    rows = (len(sheet) + cols - 1) // cols
    im = Image.new("RGB", (cols * 270, rows * 480))
    for i, s in enumerate(sheet):
        im.paste(s, ((i % cols) * 270, (i // cols) * 480))
    im.save(out, quality=88)
    say(str(out))


# ------------------------------------------------------------------ sound + finish
def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2 if x.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def loudnorm_args(wav):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    return (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
            f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")


def make(folder: Path, only_stills=False):
    spec = load_spec(folder)
    out = APP / "content" / spec.SLUG
    out.mkdir(parents=True, exist_ok=True)
    ctx, vo = build_plan(spec)
    (out / "plan.json").write_text(json.dumps({"total": ctx.total, "shots": [s.__dict__ for s in ctx.shots],
                                               "words": ctx.words}, indent=1))
    if only_stills:
        stills(folder, spec, ctx, out / "sheet.jpg")
        return out / "sheet.jpg"
    say("2/5  Pictures...")
    silent = out / "silent.mp4"
    key = hashlib.sha1((json.dumps([s.__dict__ for s in ctx.shots]) + json.dumps(ctx.words) + shader_source(folder)
                        + (folder / "spec.py").read_text() + Path(__file__).read_text() + str(SCALE)).encode()).hexdigest()
    keyf = out / "silent.key"
    if silent.exists() and keyf.exists() and keyf.read_text() == key:
        say("     (unchanged - reusing the last render)")
    else:
        render(folder, spec, ctx, silent)
        keyf.write_text(key)
    say("3/5  Music and sound effects...")
    n = int(round(ctx.total * SR))
    ev = spec.sound(ctx) if hasattr(spec, "sound") else []
    mus = audio.score(ctx.total, [s.start for s in ctx.shots], ev, getattr(spec, "MOOD", "dark"))[:n]
    vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    envv = np.convolve(np.abs(vo), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    duck = 1 - 0.6 * np.clip(envv / (envv.max() * .25 + 1e-9), 0, 1)
    mix = np.stack([vo, vo], 1) + mus * duck[:, None] * 0.5
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
    wav = out / "mix.wav"
    write_wav(wav, mix)
    say("4/5  Loudness (-14 LUFS) and final file...")
    final = out / "final.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-af", loudnorm_args(wav),
                    "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(final)], check=True)
    wav.unlink()
    say("5/5  Cover and upload text...")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(getattr(spec, "COVER_AT", 0.7)), "-i", str(final),
                    "-frames:v", "1", "-vf", f"scale={W}:{H}", "-q:v", "2", str(out / "cover.jpg")], check=True)
    up = spec.UPLOAD
    (out / "metadata.json").write_text(json.dumps({"youtube": up}, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "UPLOAD.txt").write_text(upload_txt(up), encoding="utf-8")
    say(f"\nDONE: {final}  ({ctx.total:.1f}s)")
    return final


def upload_txt(up):
    return (f"TITLE\n{up['title']}\n\nDESCRIPTION\n{up['description']}\n\nTAGS\n{', '.join(up['tags'])}\n\n"
            f"PINNED COMMENT\n{up['pinned']}\n\nWHEN YOU UPLOAD\n- Altered or synthetic content: YES (AI voice, simulated scenes).\n"
            "- Made for kids: No.\n")


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    make(folder, only_stills="--stills" in sys.argv)
