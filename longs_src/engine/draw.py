"""Drawing helpers for the long-video explainer engine (Skia, 1920x1080): colours, text, shapes, arrows, icons."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import skia

W, H = 1920, 1080
ROOT = Path(__file__).resolve().parents[1]
APP = ROOT.parent
FONTS = {
    "anton": APP / "fonts" / "Anton-Regular.ttf",
    "condensed": APP / "fonts" / "Anton-Regular.ttf",   # always Anton, even when a theme remaps "anton"
    "black": ROOT / "fonts" / "Inter-Black.otf",
    "xb": ROOT / "fonts" / "Inter-ExtraBold.otf",
    "bold": ROOT / "fonts" / "Inter-Bold.otf",
    "semi": ROOT / "fonts" / "Inter-SemiBold.otf",
    "serif": ROOT / "fonts" / "DMSerifDisplay-Regular.ttf",
    "serif_i": ROOT / "fonts" / "DMSerifDisplay-Italic.ttf",
}

# ---------------------------------------------------------------- palette
PAPER = "#F4F1EA"
INK = "#191D28"
MUTED = "#6B7180"
LINE = "#DDD8CC"
RED = "#E0312B"
BLUE = "#1F5FBF"
GREEN = "#17A05A"
GOLD = "#F2B632"
ORANGE = "#F07D22"
NIGHT = "#0D1118"
WHITE = "#FFFFFF"
CARD = WHITE              # colour of card(); a theme can change it (archive: old paper)
ARCH_DARK = "#120E0A"     # archive theme backgrounds
ARCH_LIGHT = "#E6D9BE"
PANEL_DARK = "#1A2233"    # filled shapes on dark scenes (archive: dark brown)
GRID_DARK = "#2A3346"     # unlit people in the people grid on dark scenes


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x, s=1.7):
    x = clamp(x)
    x -= 1
    return 1 + x * x * ((s + 1) * x + s)


def mix(a, b, k):
    return a + (b - a) * k


@lru_cache(None)
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def C(h, a=1.0):
    if isinstance(h, tuple):
        r, g, b = h[:3]
        return skia.Color4f(r, g, b, a)
    r, g, b = _rgb(h)
    return skia.Color4f(r, g, b, a)


def blend(h1, h2, k):
    a, b = _rgb(h1), _rgb(h2)
    return "#" + "".join(f"{int(round((x + (y - x) * clamp(k)) * 255)):02x}" for x, y in zip(a, b))


def paint(col, a=1.0, stroke=0.0, cap=True):
    p = skia.Paint(AntiAlias=True, Color4f=C(col, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


@lru_cache(None)
def face(name):
    return skia.Typeface.MakeFromFile(str(FONTS[name]))


@lru_cache(None)
def font(name, size):
    f = skia.Font(face(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def text_w(s, fn, size, track=0.0):
    f = font(fn, size)
    if not track:
        return f.measureText(s)
    return sum(f.measureText(ch) for ch in s) + track * max(0, len(s) - 1)


def text(c, s, x, y, fn="black", size=40, col=INK, a=1.0, align="c", track=0.0, shadow=0.0):
    """Draw text vertically centred on y. align: l / c / r."""
    if a <= 0.003 or not s:
        return 0
    f = font(fn, size)
    m = f.getMetrics()
    base = y - (m.fAscent + m.fDescent) / 2
    w = text_w(s, fn, size, track)
    x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
    p = paint(col, a)
    if shadow:
        sp = paint("#000000", a * 0.35)
        sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, shadow))
        _draw(c, s, x0, base + shadow * 0.6, f, sp, track)
    _draw(c, s, x0, base, f, p, track)
    return w


def _draw(c, s, x0, base, f, p, track):
    if not track:
        c.drawString(s, x0, base, f, p)
        return
    x = x0
    for ch in s:
        c.drawString(ch, x, base, f, p)
        x += f.measureText(ch) + track


def wrap(s, fn, size, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, fn, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def rrect(c, x, y, w, h, r, col, a=1.0, stroke=0.0):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), paint(col, a, stroke))


def shadow_rrect(c, x, y, w, h, r, a=1.0, blur=18, dy=10, col="#000000", strength=0.18):
    p = paint(col, strength * a)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + dy, w, h), r, r), p)


def card(c, x, y, w, h, a=1.0, r=26, col=None, border=None):
    """White card with a soft shadow (x, y = top-left)."""
    col = col or CARD
    shadow_rrect(c, x, y, w, h, r, a)
    rrect(c, x, y, w, h, r, col, a)
    if border:
        rrect(c, x, y, w, h, r, border, a, 3)


def circle(c, x, y, r, col, a=1.0, stroke=0.0):
    c.drawCircle(x, y, r, paint(col, a, stroke))


def line(c, x0, y0, x1, y1, col, w=4, a=1.0):
    c.drawLine(x0, y0, x1, y1, paint(col, a, w))


def arrow(c, x0, y0, x1, y1, k=1.0, col=INK, w=8, a=1.0, head=26, dash=0, curve=0.0):
    """Arrow drawn from (x0,y0) towards (x1,y1); k = how much is drawn (0..1). curve bends it sideways."""
    if k <= 0 or a <= 0:
        return
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L * curve * L, my + dx / L * curve * L

    def q(t):
        return ((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)

    n = 40
    pts = [q(k * i / n) for i in range(n + 1)]
    path = skia.Path()
    path.moveTo(*pts[0])
    for p_ in pts[1:]:
        path.lineTo(*p_)
    pp = paint(col, a, w)
    if dash:
        pp.setPathEffect(skia.DashPathEffect.Make([dash, dash * 0.8], 0))
    c.drawPath(path, pp)
    ex, ey = pts[-1]
    px_, py_ = pts[-3]
    ang = math.atan2(ey - py_, ex - px_)
    hs = head * min(1, k * 3)
    hp = skia.Path()
    hp.moveTo(ex + math.cos(ang) * hs * 0.35, ey + math.sin(ang) * hs * 0.35)
    hp.lineTo(ex + math.cos(ang + 2.5) * hs, ey + math.sin(ang + 2.5) * hs)
    hp.lineTo(ex + math.cos(ang - 2.5) * hs, ey + math.sin(ang - 2.5) * hs)
    hp.close()
    c.drawPath(hp, paint(col, a))


def pill(c, x, y, s, fn="black", size=30, bg=INK, fg=WHITE, a=1.0, pad=22, track=2.0, align="c"):
    w = text_w(s, fn, size, track) + pad * 2
    h = size * 1.7
    x0 = x - w / 2 if align == "c" else x if align == "l" else x - w
    rrect(c, x0, y - h / 2, w, h, h / 2, bg, a)
    text(c, s, x0 + w / 2, y, fn, size, fg, a, track=track)
    return w


def highlight_text(c, s, x, y, fn, size, col, hl, a=1.0, align="c", hl_k=1.0, track=0.0):
    """Text where words in `hl` get a marker-pen box behind them (hl_k = how far the marker is drawn)."""
    words = s.split()
    sp = text_w(" ", fn, size)
    widths = [text_w(w, fn, size, track) for w in words]
    total = sum(widths) + sp * (len(words) - 1)
    keys = ["".join(ch for ch in w.lower() if ch.isalnum() or ch in "$%¢") for w in words]
    gap = size * 0.16
    total += gap * 2 * sum(1 for k_ in keys if k_ in hl)
    x0 = x - total / 2 if align == "c" else x if align == "l" else x - total
    xx = x0
    for w, ww, key in zip(words, widths, keys):
        if key in hl:
            xx += gap
        if key in hl and hl_k > 0:
            hcol = hl[key]
            rrect(c, xx - 10, y - size * 0.55, (ww + 20) * hl_k, size * 1.1, 10, hcol, a * 0.95)
            text(c, w, xx, y, fn, size, WHITE if hcol not in (GOLD,) else INK, a, "l", track)
        else:
            text(c, w, xx, y, fn, size, col, a, "l", track)
        xx += ww + sp + (gap if key in hl else 0)
    return total


# ---------------------------------------------------------------- backgrounds

def bg_light(c, T, cam=None):
    c.clear(C(PAPER))
    p = paint(LINE, 0.55)
    off = (T * 6) % 60
    for x in range(-60, W + 60, 60):
        for y in range(-60, H + 60, 60):
            c.drawCircle(x + off, y + off * 0.5, 2.2, p)
    g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * 0.75,
                                       [C(PAPER, 0.0), C("#E8E3D8", 0.85)])
    vp = skia.Paint(Shader=g)
    c.drawRect(skia.Rect.MakeWH(W, H), vp)


def bg_dark(c, T, spot=(W / 2, H * 0.45), col="#1C2740"):
    c.clear(C(NIGHT))
    g = skia.GradientShader.MakeRadial(skia.Point(*spot), 900, [C(col, 1.0), C(NIGHT, 0.0)])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    p = paint("#FFFFFF", 0.05)
    off = (T * 8) % 80
    for x in range(-80, W + 80, 80):
        c.drawLine(x + off, 0, x + off, H, p)
    for y in range(-80, H + 80, 80):
        c.drawLine(0, y + off * .4, W, y + off * .4, p)


# ---------------------------------------------------------------- archive theme (documentaries): old film / old paper

_CACHE = {}


def _img(key, make):
    if key not in _CACHE:
        _CACHE[key] = make()
    return _CACHE[key]


def _from_rgba(arr):
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


def _grain(i):
    """Full-size film grain (pre-made, so each frame only pastes it): light and dark specks with low alpha."""
    def make():
        import numpy as np
        n = np.random.default_rng(100 + i).normal(0, 1, (H, W))
        a = np.clip(np.abs(n) * 6, 0, 22).astype(np.uint8)
        v = np.where(n > 0, 255, 0).astype(np.uint16)
        pm = (v * a // 255).astype(np.uint8)
        return _from_rgba(np.dstack([pm, pm, pm, a]))
    return _img(("grain", i), make)


def _baked(key, draw_fn):
    def make():
        surf = skia.Surface(W, H)
        draw_fn(surf.getCanvas())
        return surf.makeImageSnapshot()
    return _img(key, make)


def bg_archive(c, T, dark=True):
    def base(cc):
        if dark:
            cc.clear(C(ARCH_DARK))
            g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * 0.46), 1000, [C("#3C2C1D", 0.95), C(ARCH_DARK, 0.0)])
        else:
            cc.clear(C(ARCH_LIGHT))
            g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * 0.46), 1050, [C("#F3EADA", 0.95), C(ARCH_LIGHT, 0.0)])
        cc.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    c.drawImage(_baked(("bg", dark), base), 0, 0)
    for i in range(18):   # slow floating dust motes
        x = (i * 397.3 + T * (9 + i % 5 * 3)) % (W + 200) - 100
        y = (i * 211.7 + math.sin(T * 0.3 + i) * 40) % H
        circle(c, x, y, 2 + (i % 3), "#F6E7C8" if dark else "#7A6240", 0.10 if dark else 0.08)


def archive_fx(c, T, dark=True):
    """Film grain, a soft vignette, flicker and the odd speck / scratch - drawn over the whole frame."""
    import random
    f = int(T * 30)
    c.drawImage(_grain(0), 0, 0)   # one still grain layer: looks like film, costs almost nothing to encode

    def vig(cc):
        cc.clear(skia.Color4f(0, 0, 0, 0))
        v = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * 0.62,
                                           [C("#000000", 0.0), C("#000000", 0.0), C("#1A0F05", 0.62 if dark else 0.38)],
                                           [0, 0.55, 1])
        cc.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=v))
    c.drawImage(_baked(("vig", dark), vig), 0, 0)
    rnd = random.Random(f * 7919)
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#000000", 0.02 + 0.02 * rnd.random()))
    for _ in range(rnd.randint(0, 3)):
        circle(c, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.2, 3.5), "#000000" if rnd.random() < 0.6 else "#FFF4DC",
               rnd.uniform(0.15, 0.4))
    if rnd.random() < 0.12:
        x = rnd.uniform(100, W - 100)
        line(c, x, 0, x + rnd.uniform(-20, 20), H, "#FFF4DC" if dark else "#3A2A18", 1.2, 0.10)


# ---------------------------------------------------------------- icons (centred at x, y; s = size in px)

def icon(c, name, x, y, s, a=1.0, col=None, **kw):
    if a <= 0.003:
        return
    c.save()
    c.translate(x, y)
    c.scale(s / 100, s / 100)
    if a < 0.999:
        c.saveLayerAlpha(skia.Rect.MakeXYWH(-80, -80, 160, 160), int(255 * a))
    ICONS[name](c, col, **kw)
    if a < 0.999:
        c.restore()
    c.restore()


def _shadow_ellipse(c, y=46, w=80, a=0.16):
    p = paint("#000000", a)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4))
    c.drawOval(skia.Rect.MakeXYWH(-w / 2, y - 5, w, 10), p)


def i_card(c, col=None, label="MEMBER", tier=None):
    col = col or BLUE
    _shadow_ellipse(c, 38, 90, 0.12)
    rrect(c, -48, -30, 96, 61, 7, col)
    g = skia.GradientShader.MakeLinear([skia.Point(-48, -30), skia.Point(48, 31)], [C("#FFFFFF", 0.22), C("#FFFFFF", 0.0)])
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-48, -30, 96, 61), 7, 7), skia.Paint(Shader=g, AntiAlias=True))
    rrect(c, -48, -19, 96, 9, 0, RED if col != RED else BLUE)
    rrect(c, -38, -4, 16, 12, 3, GOLD)
    line(c, -38, 2, -22, 2, "#B88A1E", 1)
    text(c, label, -38, 19, "black", 8.5, WHITE, align="l", track=1.0)
    if tier:
        text(c, tier, -38, -24.5, "black", 6.5, WHITE, 0.95, align="l", track=0.8)
    for r_ in (5, 9, 13):
        c.drawArc(skia.Rect.MakeXYWH(28 - r_, -2 - r_, r_ * 2, r_ * 2), -40, 80, False, paint(WHITE, 0.8, 1.6))


def i_hotdog(c, col=None):
    _shadow_ellipse(c, 30, 96)
    c.save(); c.rotate(-8)
    rrect(c, -46, -6, 92, 30, 15, "#E2A55A")
    rrect(c, -46, -6, 92, 12, 6, "#F0C07E")
    rrect(c, -52, -14, 104, 20, 10, "#B4442C")
    rrect(c, -46, -12, 92, 6, 3, "#D46A4C")
    path = skia.Path(); path.moveTo(-40, -6)
    for i in range(9):
        path.lineTo(-40 + i * 10 + 5, -9 if i % 2 == 0 else -3)
    c.drawPath(path, paint(GOLD, 1, 3.2))
    rrect(c, -44, 8, 88, 18, 9, "#D99447")
    c.restore()


def i_chicken(c, col=None):
    _shadow_ellipse(c, 38, 100)
    rrect(c, -48, 14, 96, 24, 8, "#2B2F38")                      # black tray
    c.drawOval(skia.Rect.MakeXYWH(-38, -26, 76, 52), paint("#C9772F"))
    c.drawOval(skia.Rect.MakeXYWH(-30, -24, 52, 30), paint("#E0954A"))
    c.drawOval(skia.Rect.MakeXYWH(-22, -20, 22, 10), paint("#F4C07A", 0.8))
    for sx in (-1, 1):
        c.save(); c.scale(sx, 1)
        c.drawOval(skia.Rect.MakeXYWH(22, -2, 26, 18), paint("#B8682A"))
        circle(c, 49, 4, 5, "#F6EAD6")
        c.restore()
    c.drawRoundRect(skia.Rect.MakeXYWH(-50, -40, 100, 66), 30, 30, paint(WHITE, 0.25, 2.5))  # clear dome


def i_cart(c, col=None):
    col = col or INK
    _shadow_ellipse(c, 44, 80)
    p = skia.Path()
    p.moveTo(-46, -30); p.lineTo(-34, -30); p.lineTo(-22, 18); p.lineTo(32, 18); p.lineTo(42, -16); p.lineTo(-30, -16)
    c.drawPath(p, paint(col, 1, 6))
    for x in (-14, 0, 14, 28):
        line(c, x, -14, x - 2, 16, col, 3)
    line(c, -26, 2, 38, 2, col, 3)
    circle(c, -16, 32, 7, col); circle(c, 26, 32, 7, col)
    circle(c, -16, 32, 3, PAPER); circle(c, 26, 32, 3, PAPER)


def i_warehouse(c, col=None):
    col = col or BLUE
    _shadow_ellipse(c, 44, 110)
    p = skia.Path(); p.moveTo(-50, -6); p.lineTo(0, -34); p.lineTo(50, -6); p.lineTo(50, 42); p.lineTo(-50, 42); p.close()
    c.drawPath(p, paint("#E9E5DC"))
    c.drawPath(p, paint(INK, 1, 3))
    rrect(c, -50, -8, 100, 12, 0, col)
    text(c, "WAREHOUSE", 0, -2, "black", 7.5, WHITE, track=1.2)
    rrect(c, -22, 12, 44, 30, 2, "#9AA3B2")
    for y in range(16, 42, 6):
        line(c, -20, y, 20, y, "#7E8796", 1.4)
    rrect(c, -44, 12, 14, 12, 2, "#C9D6EA"); rrect(c, 30, 12, 14, 12, 2, "#C9D6EA")


def i_truck(c, col=None):
    col = col or RED
    _shadow_ellipse(c, 34, 110)
    rrect(c, -52, -30, 68, 52, 4, WHITE); rrect(c, -52, -30, 68, 52, 4, INK, 1, 3)
    rrect(c, -52, -6, 68, 8, 0, col)
    p = skia.Path(); p.moveTo(18, -14); p.lineTo(38, -14); p.lineTo(52, 4); p.lineTo(52, 22); p.lineTo(18, 22); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 3))
    rrect(c, 24, -9, 14, 12, 2, "#CFE3FF")
    for x in (-36, 0, 38):
        circle(c, x, 26, 9, INK); circle(c, x, 26, 3.5, "#B8BEC8")


def i_person(c, col=None):
    col = col or INK
    circle(c, 0, -22, 15, col)
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-26, -2, 52, 44), 22, 22))
    c.drawPath(p, paint(col))


def i_boxes(c, col=None):
    _shadow_ellipse(c, 44, 110)
    rrect(c, -50, 32, 100, 10, 2, "#B58A55"); line(c, -30, 42, -30, 46, "#8C6A3E", 6); line(c, 30, 42, 30, 46, "#8C6A3E", 6)
    for (x, y, w, h) in ((-46, -2, 44, 34), (2, -2, 44, 34), (-24, -38, 46, 36)):
        rrect(c, x, y, w, h, 3, "#D9A866"); rrect(c, x, y, w, h, 3, "#9C7240", 1, 2)
        rrect(c, x + w / 2 - 5, y, 10, h, 0, "#C79250", 0.8)


def i_coin(c, col=None, sym="$"):
    col = col or GOLD
    _shadow_ellipse(c, 44, 70)
    circle(c, 0, 0, 40, "#C8901C"); circle(c, 0, -3, 40, col); circle(c, 0, -3, 31, "#FFD36A", 0.6, 3)
    text(c, sym, 0, -3, "black", 40, "#9B6A0E")


def i_tag(c, col=None, price=""):
    col = col or GOLD
    p = skia.Path(); p.moveTo(-50, -26); p.lineTo(30, -26); p.lineTo(52, 0); p.lineTo(30, 26); p.lineTo(-50, 26); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 2.5))
    circle(c, 34, 0, 5, PAPER); circle(c, 34, 0, 5, INK, 1, 2)
    if price:
        text(c, price, -10, 1, "anton", 34, INK)


def i_tv(c, col=None):
    _shadow_ellipse(c, 44, 70)
    rrect(c, -52, -36, 104, 66, 5, INK)
    g = skia.GradientShader.MakeLinear([skia.Point(-46, -30), skia.Point(46, 24)], [C("#3A6FD8"), C("#8E44AD")])
    c.drawRect(skia.Rect.MakeXYWH(-46, -30, 92, 54), skia.Paint(Shader=g, AntiAlias=True))
    line(c, -10, 30, -18, 42, INK, 5); line(c, 10, 30, 18, 42, INK, 5)


def i_shirt(c, col=None):
    col = col or RED
    _shadow_ellipse(c, 44, 70)
    p = skia.Path()
    p.moveTo(-16, -36); p.lineTo(-48, -20); p.lineTo(-38, 0); p.lineTo(-28, -6); p.lineTo(-28, 40); p.lineTo(28, 40)
    p.lineTo(28, -6); p.lineTo(38, 0); p.lineTo(48, -20); p.lineTo(16, -36); p.quadTo(0, -20, -16, -36); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 2.5))


def i_snack(c, col=None):
    col = col or ORANGE
    _shadow_ellipse(c, 44, 60)
    p = skia.Path()
    p.moveTo(-30, -40); p.lineTo(30, -40); p.lineTo(26, -30); p.quadTo(36, 0, 26, 32); p.lineTo(30, 42)
    p.lineTo(-30, 42); p.lineTo(-26, 32); p.quadTo(-36, 0, -26, -30); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 2.5))
    circle(c, 0, 2, 14, GOLD)
    text(c, "CHIPS", 0, 26, "black", 9, WHITE, track=1)


def i_factory(c, col=None):
    col = col or MUTED
    _shadow_ellipse(c, 44, 110)
    p = skia.Path(); p.moveTo(-50, 42); p.lineTo(-50, -4); p.lineTo(-24, -20); p.lineTo(-24, -4); p.lineTo(2, -20)
    p.lineTo(2, -4); p.lineTo(28, -20); p.lineTo(28, 42); p.close()
    c.drawPath(p, paint("#E3DED3")); c.drawPath(p, paint(INK, 1, 3))
    rrect(c, 32, -40, 14, 82, 2, col); rrect(c, 32, -40, 14, 82, 2, INK, 1, 3)
    for x in (-40, -18, 4):
        rrect(c, x, 10, 14, 12, 2, "#9FB4D4")
    circle(c, 46, -52, 7, "#BFC5CF", 0.8); circle(c, 56, -62, 9, "#BFC5CF", 0.6)


def i_bubble(c, col=None, word="CHEAP!"):
    col = col or WHITE
    c.drawOval(skia.Rect.MakeXYWH(-50, -36, 100, 60), paint(col))
    c.drawOval(skia.Rect.MakeXYWH(-50, -36, 100, 60), paint(INK, 1, 3))
    circle(c, -26, 34, 7, col); circle(c, -26, 34, 7, INK, 1, 2.5)
    circle(c, -36, 46, 4, col); circle(c, -36, 46, 4, INK, 1, 2)
    text(c, word, 0, -6, "black", 20, RED)


def i_calendar(c, col=None):
    col = col or RED
    _shadow_ellipse(c, 44, 80)
    rrect(c, -40, -34, 80, 74, 6, WHITE); rrect(c, -40, -34, 80, 74, 6, INK, 1, 3)
    rrect(c, -40, -34, 80, 20, 6, col)
    for x in (-22, 22):
        rrect(c, x - 3, -42, 6, 14, 3, INK)
    for i in range(3):
        for j in range(4):
            rrect(c, -30 + j * 16, -6 + i * 14, 10, 8, 2, "#CCD2DC")


def i_dollar(c, col=None):
    col = col or GREEN
    _shadow_ellipse(c, 34, 100)
    rrect(c, -50, -26, 100, 54, 5, col); rrect(c, -44, -20, 88, 42, 4, "#FFFFFF", 0.35, 2)
    circle(c, 0, 1, 15, "#FFFFFF", 0.25)
    text(c, "$", 0, 1, "black", 26, WHITE)


def i_gas(c, col=None):
    col = col or RED
    _shadow_ellipse(c, 46, 80)
    rrect(c, -34, -40, 50, 84, 6, col); rrect(c, -34, -40, 50, 84, 6, INK, 1, 3)
    rrect(c, -26, -32, 34, 22, 3, "#DDEBFF"); rrect(c, -26, -32, 34, 22, 3, INK, 1, 2)
    text(c, "$", -9, -21, "black", 14, INK)
    rrect(c, -40, 38, 62, 8, 3, INK)
    p = skia.Path(); p.moveTo(16, -18); p.quadTo(40, -18, 40, 6); p.lineTo(40, 24); p.quadTo(40, 34, 30, 30)
    c.drawPath(p, paint(INK, 1, 4))
    rrect(c, 24, 22, 12, 16, 3, INK)


def i_store(c, col=None):
    i_warehouse(c, col)


ICONS = {
    "card": i_card, "hotdog": i_hotdog, "chicken": i_chicken, "cart": i_cart, "warehouse": i_warehouse,
    "truck": i_truck, "person": i_person, "boxes": i_boxes, "coin": i_coin, "tag": i_tag, "tv": i_tv,
    "shirt": i_shirt, "snack": i_snack, "factory": i_factory, "bubble": i_bubble, "calendar": i_calendar,
    "dollar": i_dollar, "store": i_store, "gas": i_gas,
}
