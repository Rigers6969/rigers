"""Maps Gone Wrong #3 - places that are bigger than they look, dropped at their true size (equal-area maps, Natural Earth outlines).
Checked: Brazil 8.5M km2, the lower 48 states 8.1M km2. Alaska with its islands about 3,600 km wide. Madagascar about 1,570 km long. Kazakhstan about 2,900 km wide."""
import json
from pathlib import Path

SLUG = "maps-gone-wrong-003-bigger-than-you-think"
NUM = 3
TITLE = ("BIGGER THAN", "YOU THINK")
TITLE_SIZE = 136
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="What if Alaska slid down onto America? It would reach from Florida to California.", shots=[1]),
    dict(text="Now drop Brazil. It's bigger than all 48 states under it.", shots=[2]),
    dict(text="Madagascar looks tiny? It reaches from Scotland to the south of France.", shots=[3]),
    dict(text="And Kazakhstan? From Paris, all the way to Russia.", shots=[4]),
    dict(text="Which one surprised you?", shots=[5]),
]
KEYS = ["alaska", "america", "florida", "california", "brazil", "bigger", "48", "madagascar", "scotland", "france", "kazakhstan", "paris", "russia", "surprised"]
PUNCH = ["alaska", "brazil", "tiny", "kazakhstan"]
RED, YEL, CYA, ORA, WHITE = (255, 59, 48), (255, 201, 40), (64, 214, 235), (255, 138, 48), (255, 255, 255)
M = json.loads((Path(__file__).resolve().parent / "map.json").read_text())
import math as _m
_a = _m.radians(19.7)                                # Alaska turned a little, like in the classic comparison
M["piece"]["alaska"] = [[(x * _m.cos(_a) - y * _m.sin(_a), x * _m.sin(_a) + y * _m.cos(_a)) for x, y in q] for q in M["piece"]["alaska"]]
_t = min((p for q in M["piece"]["alaska"] for p in q), key=lambda p: p[0])   # tip of the island chain
AK = (-2330 - _t[0], 230 - _t[1])                     # put that tip on southern California
# shot: map, view centre km, px per km at start/end, piece, where it lands (km), colour, the word it lands on, name, size line
SHOT = {1: ("us", (-100, 40), (.205, .222), "alaska", AK, CYA, "slid", "ALASKA", "3,600 KM WIDE"),
        2: ("us", (-100, 40), (.190, .205), "brazil", (-150, 40), (52, 199, 89), "brazil", "BRAZIL", "8.5 MILLION KM²"),
        3: ("eu", (-900, -300), (.32, .36), "madagascar", (-900, -320), RED, "madagascar", "MADAGASCAR", "1,570 KM LONG"),
        4: ("eu", (560, -160), (.235, .255), "kazakhstan", (560, -160), ORA, "kazakhstan", "KAZAKHSTAN", "2,900 KM WIDE")}
LAND, EDGE, SIDE, INK = (255, 241, 204), (201, 176, 120), (128, 98, 62), (10, 37, 64)


def params(k, shot, ctx):
    return [], []


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def land_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][6]) + 0.05, shot.start + 0.42)


def poly(d, r, f, fill, dx=0, dy=0, outline=None, width=0):
    pts = [(f(x, y)[0] + dx, f(x, y)[1] + dy) for x, y in r]
    if fill:
        d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + pts[:2], fill=outline, width=width, joint="curve")


def draw_under(d, k, shot, t, T, ctx):
    if shot.id == 5:
        return finale(d, t, shot)
    board(d, k, shot, t, T, ctx)
    if hud(k, shot, t, T, ctx) and k:                # dark plate, so the name reads on a pale map
        d.rounded_rectangle([200, 140, 880, 530], 36, fill=INK + (225,), outline=SHOT[shot.id][5] + (255,), width=5)


def board(d, k, shot, t, T, ctx):
    name, (cx, cy), (s0, s1), pc, (lx, ly), col, _, _, _ = SHOT[shot.id]
    s = s0 + (s1 - s0) * ease(t / shot.dur)
    f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
    vis = [r for _, r in M["base"][name] if any(-60 < f(*q)[0] < 1140 and -60 < f(*q)[1] < 1980 for q in r[::3])]
    for r in vis:
        poly(d, r, f, SIDE + (255,), dy=9)
    for r in vis:
        poly(d, r, f, LAND + (255,), outline=EDGE + (255,), width=2)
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


def finale(d, t, shot):
    import math
    for i, (pc, col, x, y, s, a) in enumerate([("alaska", CYA, 330, 740, .115, .1), ("brazil", (52, 199, 89), 760, 780, .085, -.2), ("madagascar", RED, 250, 1070, .16, .3),
                                               ("kazakhstan", ORA, 720, 1080, .15, -.1)]):
        u = ease((t - i * .09) / .35)
        if u <= 0:
            continue
        r_ = a + .22 * math.sin(t * 1.9 + i * 2)
        yy = y + 16 * math.sin(t * 2.6 + i) - 500 * (1 - u)
        c, n = math.cos(r_), math.sin(r_)
        f = lambda px, py: (x + (px * c - py * n) * s, yy + (px * n + py * c) * s)
        for r in M["piece"][pc]:
            poly(d, r, f, INK + (110,), dx=14, dy=24)
        for r in M["piece"][pc]:
            poly(d, r, f, tuple(int(q * .55) for q in col) + (255,), dy=9)
        for r in M["piece"][pc]:
            poly(d, r, f, col + (255,), outline=WHITE + (255,), width=4)


def hud(k, shot, t, T, ctx):
    if shot.id not in SHOT or T < land_t(shot, ctx) - .1:
        return None
    _, _, _, _, _, col, _, name, size = SHOT[shot.id]
    return dict(label="DROPPED AT REAL SIZE", value=name, color=YEL, vcolor=WHITE, sub=size, size=112 if len(name) > 9 else 132)


def fx(ctx):
    L = [land_t(s, ctx) for s in ctx.shots if s.id in SHOT]
    return {"shake": [(a, 1.0) for a in L], "flash": [(a, 0.18) for a in L]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id in SHOT:
            a = land_t(s, ctx)
            ev += [("whoosh", max(a - .42, 0)), ("boom", a, 0.9, 48)]
    return ev + [("shimmer", ctx.w("surprised"))]


UPLOAD = {
    "title": "These Places Are WAY Bigger Than You Think 🌍🤯",
    "description": ("What if Alaska slid down onto America? Alaska, Brazil, Madagascar and Kazakhstan, dropped at their real size.\n\n"
                    "Which one surprised you? Tell me what to drop next.\n\n"
                    "Everything is drawn at its true size on equal-area maps. Map data: Natural Earth.\n\n"
                    "#maps #geography #alaska #truesize #shorts"),
    "tags": ["maps", "geography", "true size", "alaska vs usa", "brazil vs usa", "madagascar size", "kazakhstan", "country size comparison", "map facts"],
    "pinned": "Which one surprised you, and what should we drop next? 👇",
}
