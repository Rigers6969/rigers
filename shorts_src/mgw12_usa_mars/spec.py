"""Maps Gone Wrong #12 - countries at true size (equal-area outlines, Natural Earth) laid flat over the disc of Mars.
Checked: Mars 6,779 km across, disc 36.1M km2, whole surface 144.4M km2. USA (48 states) about 4,500 km. Africa 30.4M km2, about 8,000 km from top to bottom. Asia 44.6M km2. All land on Earth 149M km2."""
import json
from pathlib import Path

SLUG = "maps-gone-wrong-012-usa-mars"
NUM = 12
OPENING_TEMPLATE = "country-on-mars"
TITLE = ("WHAT IF THE USA", "LANDED ON MARS?")
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="What if the USA landed on Mars? It covers two thirds of the way across!", shots=[1]),
    dict(text="Africa? It sticks out at the top and the bottom.", shots=[2]),
    dict(text="Asia buries the whole side you see.", shots=[3]),
    dict(text="And all the land on Earth together? Mars has almost exactly that much ground.", shots=[4]),
    dict(text="So where should your country land next?", shots=[5]),
]
KEYS = ["usa", "mars", "two", "thirds", "across", "africa", "sticks", "top", "bottom", "asia", "buries", "whole", "all", "land", "earth", "exactly", "ground", "next"]
PUNCH = ["landed", "sticks", "buries", "exactly"]
RED, YEL, CYA, ORA, WHITE = (255, 59, 48), (255, 201, 40), (64, 214, 235), (255, 138, 48), (255, 255, 255)
GRN, PUR, INK = (52, 199, 89), (175, 110, 255), (10, 14, 34)
M = json.loads((Path(__file__).resolve().parent / "map.json").read_text())
# shot: px per km at start/end, piece, where it lands (km), colour, the word it lands on, name, size line
SHOT = {1: ((.105, .116), "usa", (0, 60), CYA, "landed", "USA", "4,500 KM. MARS: 6,779 KM"),
        2: ((.098, .107), "africa", (0, 0), GRN, "africa", "AFRICA", "8,000 KM TOP TO BOTTOM"),
        3: ((.088, .080), "asia", (0, 500), ORA, "asia", "ASIA", "45 MILLION KM²"),
        4: ((.070, .070), None, (0, 0), YEL, "exactly", "ALMOST EQUAL", "MARS 144, LAND 149 MILLION KM²")}
# shot 4: every continent falls, one after the other: piece, colour, place (km), turn
HEAP = [("antarctica", WHITE, (-400, 5400), 0), ("asia", ORA, (3000, -1500), 0), ("north", RED, (-3600, -2700), 0), ("south", PUR, (-4000, 3300), 0), ("africa", GRN, (2900, 3700), 0), ("europe", YEL, (-150, 100), 0), ("australia", CYA, (-600, 2600), 0)]


def params(k, shot, ctx):
    a, b = SHOT[shot.id][0] if shot.id in SHOT else (.075, .082)
    return [3389.5 * a, 3389.5 * b], []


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
    scene(d, k, shot, t, T, ctx)
    if k and hud(k, shot, t, T, ctx):                # dark plate, so the name reads over the map
        d.rounded_rectangle([170, 140, 910, 530], 36, fill=INK + (215,), outline=(255, 120, 60, 255), width=5)


def scene(d, k, shot, t, T, ctx):
    if shot.id == 5:
        return finale(d, t, shot)
    (s0, s1), pc, (lx, ly), col, _, _, _ = SHOT[shot.id]
    if pc is None:
        return heap(d, t, shot, s0)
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


    if u >= 1:                                       # where Mars is, under the country
        import math
        rr, on = 3389.5 * s, int(255 * min((t - lt) / .3, 1))
        for i in range(48):
            a = math.tau * i / 48 + t * .25
            d.line([(540 + rr * math.cos(q), 860 + rr * math.sin(q)) for q in (a, a + .03, a + .065)], fill=WHITE + (on,), width=7)


def heap(d, t, shot, s):
    gap = (shot.dur * .62) / len(HEAP)
    for i, (pc, col, (x, y), _) in enumerate(HEAP):
        u = min(max((t - .1 - i * gap) / .3, 0), 1)
        if u <= 0:
            continue
        h = 1 - u * u
        f = lambda px, py: (540 + (x + px * (1 + h)) * s, 860 + (y + py * (1 + h)) * s - 500 * h)
        for r in M["piece"][pc]:
            poly(d, r, f, tuple(int(q * .5) for q in col) + (255,), dy=10)
        for r in M["piece"][pc]:
            poly(d, r, f, col + (255,), outline=INK + (255,), width=3)


def finale(d, t, shot):
    import math
    for i, (pc, col, a0) in enumerate([("australia", RED, 0), ("usa", CYA, 1.57), ("africa", GRN, 3.14), ("asia", ORA, 4.71)]):
        u = ease((t - i * .09) / .4)
        a, r_ = a0 + t * .55, .25 * math.sin(t * 1.9 + i * 2)
        s = {"asia": .032, "africa": .040}.get(pc, .066) * u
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
    "title": "What If the USA Landed on Mars? 🔴🇺🇸",
    "description": "The USA reaches two thirds of the way across Mars, Africa sticks out at the top and the bottom, and Asia covers the whole side you see. All the land on Earth is almost exactly as big as Mars.\n\nWhich country should land next? Tell me in the comments.\n\nOutlines are true size (equal-area), laid flat over the planet. Map data: Natural Earth. Simulated pictures.\n\n#maps #geography #mars #usa #shorts",
    "tags": ["maps", "geography", "true size", "usa vs mars", "how big is mars", "africa vs mars", "mars compared to earth", "size comparison", "map facts"],
    "pinned": "Which country should land on Mars next? 👇",
}
