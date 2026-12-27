"""Maps Gone Wrong #5 - countries at true size (equal-area outlines, Natural Earth) laid flat over the Moon's disc.
Checked: Moon 3,474 km across, disc 9.5M km2, whole surface 37.9M km2. Australia about 4,000 km west to east. USA (48 states) about 4,500 km. China 9.6M km2. Asia 44.6M km2."""
import json
from pathlib import Path

SLUG = "maps-gone-wrong-005-on-the-moon"
NUM = 5
OPENING_TEMPLATE = "country-on-moon"
TITLE = ("WHAT IF AUSTRALIA", "HIT THE MOON?")
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="What if Australia landed on the Moon? It's wider than the whole Moon!", shots=[1]),
    dict(text="The United States? It hangs off both sides.", shots=[2]),
    dict(text="China? It's as big as the whole side you see.", shots=[3]),
    dict(text="And Asia is bigger than the entire Moon. Front and back.", shots=[4]),
    dict(text="So where should your country land next?", shots=[5]),
]
KEYS = ["australia", "moon", "wider", "united", "states", "hangs", "both", "china", "big", "whole", "asia", "bigger", "entire", "back", "next"]
PUNCH = ["landed", "hangs", "china", "bigger"]
RED, YEL, CYA, ORA, WHITE = (255, 59, 48), (255, 201, 40), (64, 214, 235), (255, 138, 48), (255, 255, 255)
GRN, INK = (52, 199, 89), (10, 14, 34)
M = json.loads((Path(__file__).resolve().parent / "map.json").read_text())
# shot: px per km at start/end, piece, where it lands (km), colour, the word it lands on, name, size line
SHOT = {1: ((.178, .196), "australia", (0, 60), ORA, "landed", "AUSTRALIA", "4,000 KM. THE MOON: 3,474 KM"),
        2: ((.172, .188), "usa", (0, 0), CYA, "hangs", "USA", "4,500 KM COAST TO COAST"),
        3: ((.158, .172), "china", (0, 0), RED, "china", "CHINA", "9.6 MILLION KM²"),
        4: ((.108, .090), "asia", (0, 900), GRN, "bigger", "ASIA", "45 MILLION KM². MOON: 38 MILLION")}


def params(k, shot, ctx):
    a, b = SHOT[shot.id][0] if shot.id in SHOT else (.150, .165)
    return [1737.4 * a, 1737.4 * b], []


def land_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][4]) + 0.05, shot.start + 0.42)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def poly(d, r, f, fill, dx=0, dy=0, outline=None, width=0):
    pts = [(f(x, y)[0] + dx, f(x, y)[1] + dy) for x, y in r]
    if fill:
        d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + pts[:2], fill=outline, width=width, joint="curve")


def draw_under(d, k, shot, t, T, ctx):
    if shot.id == 5:
        return finale(d, t, shot)
    (s0, s1), pc, (lx, ly), col, _, _, _ = SHOT[shot.id]
    cx = cy = 0
    s = s0 + (s1 - s0) * ease(t / shot.dur)
    f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
    lt = land_t(shot, ctx) - shot.start
    u = min(max((t - lt + 0.42) / 0.42, 0), 1)
    if u <= 0:
        return
    h = (1 - u * u)                                   # height above the map: falls faster and faster
    wob = 0.10 * max(0, 1 - (t - lt) / 0.5) * abs(__import__("math").sin((t - lt) * 16)) if u >= 1 else 0
    big = 1 + 1.5 * h + wob * 0.35
    g = lambda x, y: (540 + (lx - cx + x * big) * s, 860 + (ly - cy + y * big) * s - 520 * h)
    sh = lambda x, y: (540 + (lx - cx + x * (1 + .3 * h)) * s, 860 + (ly - cy + y * (1 + .3 * h)) * s)
    R = M["piece"][pc]
    for r in R:
        poly(d, r, sh, INK + (int(120 - 70 * h),), dx=16 + 40 * h, dy=26 + 40 * h)
    if u >= 1 and t - lt < 0.7:                      # shock ring
        q = (t - lt) / 0.7
        x, y = f(lx, ly)
        rr = 120 + 620 * (1 - (1 - q) ** 3)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, int(200 * (1 - q))), width=int(3 + 16 * (1 - q)))
    dark = tuple(int(c * .55) for c in col)
    for i in (16, 8):
        for r in R:
            poly(d, r, g, dark + (255,), dy=i)
    for r in R:
        poly(d, r, g, col + (255,), outline=WHITE + (255,), width=5)


    if u >= 1:                                       # where the Moon is, under the country
        import math
        rr, on = 1737.4 * s, int(255 * min((t - lt) / .3, 1))
        for i in range(48):
            a = math.tau * i / 48 + t * .25
            d.line([(540 + rr * math.cos(q), 860 + rr * math.sin(q)) for q in (a, a + .03, a + .065)], fill=WHITE + (on,), width=7)


def finale(d, t, shot):
    import math
    for i, (pc, col, a0) in enumerate([("australia", ORA, 0), ("usa", CYA, 1.57), ("china", RED, 3.14), ("asia", GRN, 4.71)]):
        u = ease((t - i * .09) / .4)
        a, r_ = a0 + t * .55, .25 * math.sin(t * 1.9 + i * 2)
        s = {"asia": .034, "china": .058}.get(pc, .066) * u
        x, y = 540 + 365 * math.cos(a), 860 + 390 * math.sin(a)
        c, n = math.cos(r_), math.sin(r_)
        f = lambda px, py: (x + (px * c - py * n) * s, y + (px * n + py * c) * s)
        if u <= 0:
            continue
        for r in M["piece"][pc]:
            poly(d, r, f, tuple(int(q * .5) for q in col) + (255,), dy=9)
        for r in M["piece"][pc]:
            poly(d, r, f, col + (255,), outline=WHITE + (255,), width=3)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR COUNTRY", size=112)
    if shot.id not in SHOT or T < land_t(shot, ctx) - .1:
        return None
    _, _, _, col, _, name, size = SHOT[shot.id]
    return dict(label="SHOWN AT REAL SIZE", value=name, color=YEL, vcolor=WHITE, sub=size, size=126)


def fx(ctx):
    L = [land_t(s, ctx) for s in ctx.shots if s.id in SHOT]
    return {"shake": [(a, 1.0) for a in L], "flash": [(a, 0.18) for a in L]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id in SHOT:
            a = land_t(s, ctx)
            ev += [("whoosh", max(a - .42, 0)), ("boom", a, 0.9, 48)]
    return ev + [("shimmer", ctx.w("next"))]


UPLOAD = {
    "title": "What If Australia Landed on the Moon? 🌕🇦🇺",
    "description": ("Australia is wider than the whole Moon. Here are Australia, the USA, China and Asia laid flat over it at their real size.\n\n"
                    "Which country should land next? Tell me in the comments.\n\n"
                    "Outlines are true size (equal-area). Map data: Natural Earth. Simulated pictures.\n\n"
                    "#maps #geography #moon #australia #shorts"),
    "tags": ["maps", "geography", "true size", "australia vs moon", "usa vs moon", "how big is the moon", "asia bigger than the moon", "size comparison", "map facts"],
    "pinned": "Which country should land on the Moon next? 👇",
}
