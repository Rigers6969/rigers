"""Render the scenes of 'What if every star disappeared for 5 seconds?' with the GLSL shader.

    python render.py plan.json out_dir            # every scene -> out_dir/sNN.mp4
    python render.py plan.json out_dir --stills   # one contact sheet of frames, to look at quickly

plan.json: {"scenes": [{"id": 1, "dur": 3.1, "P": [..]}, ...]}  (P = event times in scene-local seconds)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
ANTON = str(HERE.parents[1] / "fonts" / "Anton-Regular.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_X = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
GOLD = (243, 196, 72)

VS = """#version 330
in vec2 in_pos;
void main(){ gl_Position = vec4(in_pos, 0., 1.); }"""


def to_px(x, y):
    """shader uv (centered, height units, y up) -> image pixels."""
    return W / 2 + x * H, H / 2 - y * H


_fonts: dict = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def spaced(d, xy, text, f, fill, spacing=4, anchor="mm"):
    """Text with letter spacing, anchored at its middle."""
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += w + spacing
    return total


def glow_layer(draw_fn, blur=6, strength=1.0):
    """Draw on a transparent layer, add a soft glow under it."""
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(base))
    glow = base.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1.0:
        a = np.array(glow)
        a[..., 3] = np.clip(a[..., 3] * strength, 0, 255).astype(np.uint8)
        glow = Image.fromarray(a)
    out = Image.alpha_composite(glow, base)
    return out


def fade(x, a, b):
    return float(np.clip((x - a) / max(b - a, 1e-6), 0, 1))


def label(d, x, y, title, sub=None, alpha=1.0, color=(255, 255, 255)):
    a = int(255 * alpha)
    spaced(d, (x, y), title, font(INTER_X, 40), color + (a,), spacing=6)
    if sub:
        spaced(d, (x, y + 50), sub, font(INTER, 28), (200, 215, 255, int(a * .85)), spacing=3)


def reticle(d, cx, cy, r, alpha, color=(255, 255, 255)):
    a = int(255 * alpha)
    for k in range(4):  # four corner arcs
        start = 45 + 90 * k - 28
        d.arc([cx - r, cy - r, cx + r, cy + r], start, start + 56, fill=color + (a,), width=4)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([cx + dx * (r + 10), cy + dy * (r + 10), cx + dx * (r + 34), cy + dy * (r + 34)], fill=color + (a,), width=4)


def counter(d, cy, text, alpha=1.0, size=120, color=GOLD, small=None, cx=None):
    a = int(255 * alpha)
    cx = W / 2 if cx is None else cx
    f = font(ANTON, size)
    d.text((cx + 4, cy + 5), text, font=f, fill=(0, 0, 0, int(a * .6)), anchor="mm")
    d.text((cx, cy), text, font=f, fill=color + (a,), anchor="mm")
    if small:
        spaced(d, (cx, cy - size * .66), small, font(INTER_X, 30), (255, 255, 255, int(a * .9)), spacing=5)


TITLE = ("WHAT IF EVERY STAR", "DISAPPEARED FOR 5 SECONDS?")


def title_box(d, alpha=1.0, pop=1.0):
    """The question as the channel's gold title box (two lines), top of the frame."""
    f = font(ANTON, int(74 * pop))
    a = int(255 * alpha)
    widths = [d.textlength(s, font=f) for s in TITLE]
    bw, lh = max(widths) + 80, int(92 * pop)
    x0, y0 = (W - bw) / 2, 190 - (pop - 1) * 60
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + bw + 6, y0 + lh * 2 + 44 + 8], 28, fill=(0, 0, 0, int(a * .45)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + lh * 2 + 44], 28, fill=GOLD + (a,))
    for i, s in enumerate(TITLE):
        d.text((W / 2, y0 + 22 + lh * (i + .5) + 4), s, font=f, fill=(10, 10, 14, a), anchor="mm")


def overlay(sid, t, dur, P):
    """The text layer for scene sid at local time t (RGBA image) or None."""
    if sid == 1:
        def draw(d):
            title_box(d)
        return glow_layer(draw, 10, .5)
    if sid == 12:
        a = fade(t, 0.0, .18)
        def draw(d):
            title_box(d, a, 1 + .06 * (1 - a))
        return glow_layer(draw, 10, .5)
    if sid == 3:
        u = min(1, t / dur * 1.08)
        u = u * u * (3 - 2 * u)
        a = fade(t, .15, .5)
        def draw(d):
            sx, sy = to_px(-.1, .17)
            label(d, sx + 260, sy - 20, "A STAR", alpha=a)
            ex, ey = to_px(.08, -.24)
            label(d, ex - 290, ey - 20, "YOU", alpha=a)
            counter(d, 430, f"{4.4 * u:.1f} YEARS", alpha=a, size=120, small="LIGHT TRAVEL TIME")
        return glow_layer(draw, 8, .8)
    if sid == 4:
        a = fade(t, .1, .4)
        year = 2026.97 + 4.37 * fade(t, .2, P[0])  # today (Dec 2026) + 4.37 light-years
        gone = P[0] <= t <= P[0] + P[1]
        def draw(d):
            cx, cy = to_px(0, .14)
            col = (255, 90, 80) if gone else (255, 255, 255)
            reticle(d, cx, cy, 95, a, col)
            label(d, cx, 1170, "ALPHA CENTAURI", "4.4 LIGHT-YEARS AWAY", alpha=a, color=col)
            counter(d, 430, f"YEAR {int(year)}", alpha=a, size=120, small="BLINKS OUT IN")
        return glow_layer(draw, 8, .8)
    if sid == 5:
        a = fade(t, .1, .4)
        prog = fade(t, .1, P[0])
        year = 2026.97 + 430 * (prog ** 1.6)
        gone = P[0] <= t <= P[0] + P[1]
        def draw(d):
            cx, cy = to_px(0, .14)
            col = (255, 90, 80) if gone else (255, 255, 255)
            reticle(d, cx, cy, 80, a, col)
            label(d, cx, 1170, "POLARIS", "THE NORTH STAR", alpha=a, color=col)
            counter(d, 430, f"YEAR {int(year)}", alpha=a, size=120, small="BLINKS OUT IN")
        return glow_layer(draw, 8, .8)
    if sid == 6:
        a = fade(t, .05, .3)
        prog = fade(t, .0, dur * .92)
        year = 2500 + (18000 - 2500) * (prog ** 2.2)
        def draw(d):
            counter(d, 430, f"YEAR {int(year):,}", alpha=a, size=120, small="STILL BLINKING")
        return glow_layer(draw, 8, .8)
    if sid == 8:
        a = fade(t, .05, .3)
        ts = 500 * fade(t, .15, P[0]) ** 1.25  # 0 -> 500 s (8:20)
        m, s = divmod(int(round(ts)), 60)
        done = t >= P[0]
        def draw(d):
            counter(d, 1270, f"{m:02d}:{s:02d}", alpha=a, size=170, color=(255, 90, 80) if done else GOLD,
                    small="THE SUN BLINKS OUT" if done else "SUNLIGHT STILL ARRIVING")
        return glow_layer(draw, 8, .8)
    if sid == 9:
        a = fade(t, .05, .3)
        dark = t >= P[0]
        def draw(d):
            counter(d, 430, "12:00 PM", alpha=a, size=120, color=(255, 255, 255) if not dark else (255, 90, 80),
                    small="NOON")
        return glow_layer(draw, 8, .8)
    if sid == 10:
        n = P[0]
        if t >= n:
            return None
        k = 5 - int(t / n * 5)
        frac = (t / n * 5) % 1
        def draw(d):
            f = font(ANTON, int(300 - 60 * frac))
            d.text((W / 2, 520), str(max(k, 1)), font=f, fill=(255, 255, 255, int(255 * (1 - .4 * frac))), anchor="mm")
        return glow_layer(draw, 10, 1.0)
    if sid == 11:
        a = fade(t, .2, .6)
        def draw(d):
            spaced(d, (W / 2, 680), "8 MIN 20 SEC", font(ANTON, 96), GOLD + (int(255 * a),), spacing=6)
            ex, ey = to_px(0, -.25)
            label(d, 215, ey - 20, "YOU ARE", alpha=a)
            label(d, 215, ey + 30, "HERE", alpha=a)
        return glow_layer(draw, 8, .8)
    return None


TEXTURES = "https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/"


def get_textures(folder: Path):
    """Earth day / night-lights / cloud maps (NASA imagery, as shipped with the three.js examples)."""
    import urllib.request
    folder.mkdir(exist_ok=True)
    for name in ("earth_atmos_2048.jpg", "earth_lights_2048.png", "earth_clouds_1024.png"):
        if not (folder / name).exists():
            urllib.request.urlretrieve(TEXTURES + name, folder / name)


def load_tex(ctx, path, mode="RGB"):
    im = Image.open(path).convert(mode).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    tex = ctx.texture(im.size, len(mode), im.tobytes())
    tex.build_mipmaps()
    tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    tex.repeat_x, tex.repeat_y = True, False
    return tex


class Renderer:
    def __init__(self):
        self.ctx = moderngl.create_standalone_context(backend="egl")
        self.prog = self.ctx.program(vertex_shader=VS, fragment_shader=(HERE / "shader.glsl").read_text())
        vbo = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self.vao = self.ctx.vertex_array(self.prog, [(vbo, "2f", "in_pos")])
        self.fbo = self.ctx.simple_framebuffer((W, H), components=4)
        tex = HERE / "tex"
        get_textures(tex)
        # the shader samples with v = 0 at the top (north): flip the images so row 0 is the north pole in GL
        self.t0 = load_tex(self.ctx, tex / "earth_atmos_2048.jpg")
        self.t1 = load_tex(self.ctx, tex / "earth_lights_2048.png")
        clouds = tex / "clouds_alpha.png"  # the cloud picture keeps its clouds in the transparency
        if not clouds.exists():
            Image.open(tex / "earth_clouds_1024.png").convert("RGBA").split()[3].save(clouds)
        self.t2 = load_tex(self.ctx, clouds, "L")
        self.prog["R"].value = (W, H)
        for name, unit in (("earthTex", 0), ("lightsTex", 1), ("cloudTex", 2)):
            if name in self.prog:
                self.prog[name].value = unit

    def frame(self, sid, t, dur, g, P):
        self.fbo.use()
        self.t0.use(0); self.t1.use(1); self.t2.use(2)
        pr = self.prog
        pr["S"].value = sid
        pr["t"].value = t
        pr["D"].value = dur
        pr["G"].value = g
        if "P" in pr:
            n = pr["P"].array_length
            pr["P"].value = tuple((list(P) + [0.0] * 8)[:n])
        self.vao.render(moderngl.TRIANGLES)
        img = np.frombuffer(self.fbo.read(components=3), np.uint8).reshape(H, W, 3)[::-1]
        ov = overlay(sid, t, dur, P)
        if ov is not None:
            o = np.asarray(ov, dtype=np.float32)
            a = o[..., 3:4] / 255.0
            img = (img * (1 - a) + o[..., :3] * a).astype(np.uint8)
        return np.ascontiguousarray(img)


def main():
    plan = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    stills = "--stills" in sys.argv
    only = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--only=")]
    r = Renderer()
    g0 = 0.0
    sheet = []
    for sc in plan["scenes"]:
        sid, dur, P = sc["id"], sc["dur"], sc.get("P", [])
        if only and sid not in only:
            g0 += dur
            continue
        if stills:
            for f in (0.05, 0.5, 0.95):
                t = dur * f
                sheet.append(Image.fromarray(r.frame(sid, t, dur, g0 + t, P)).resize((270, 480)))
        else:
            n = max(1, round(dur * FPS))
            enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                    "-crf", "14", "-pix_fmt", "yuv420p", str(out / f"s{sid:02d}.mp4")], stdin=subprocess.PIPE)
            for k in range(n):
                t = k / FPS
                enc.stdin.write(r.frame(sid, t, dur, g0 + t, P).tobytes())
            enc.stdin.close()
            enc.wait()
            print(f"scene {sid}: {n} frames", flush=True)
        g0 += dur
    if stills:
        cols = 9
        rows = (len(sheet) + cols - 1) // cols
        im = Image.new("RGB", (cols * 270, rows * 480))
        for i, s in enumerate(sheet):
            im.paste(s, ((i % cols) * 270, (i // cols) * 480))
        im.save(out / "sheet.jpg", quality=88)
        print(out / "sheet.jpg")


if __name__ == "__main__":
    main()
