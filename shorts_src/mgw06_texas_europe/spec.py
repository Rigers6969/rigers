"""Maps Gone Wrong #6 - US states dropped on Europe at true size (equal-area maps; outlines Natural Earth and US Census).
Checked (km2): Texas 696,000, France in Europe 551,000. California 424,000, Italy 302,000. Montana 381,000, Germany 358,000. Florida 170,000 (139,000 land), England 130,000."""
import json
from pathlib import Path

SLUG = "maps-gone-wrong-006-texas-europe"
NUM = 6
OPENING_TEMPLATE = "state-on-europe"
TITLE = ("WHAT IF TEXAS", "LANDED ON EUROPE?")
TITLE_SIZE = 120
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="What if Texas landed on Europe? It's bigger than all of France!", shots=[1]),
    dict(text="California? It would crush Italy, with room to spare.", shots=[2]),
    dict(text="Montana. Nobody talks about it, but it's bigger than Germany.", shots=[3]),
    dict(text="And Florida is bigger than England.", shots=[4]),
    dict(text="So which state should land next?", shots=[5]),
]
KEYS = ["texas", "europe", "bigger", "france", "california", "crush", "italy", "montana", "nobody", "germany", "florida", "england", "state", "next"]
PUNCH = ["landed", "crush", "germany", "florida"]
RED, YEL, CYA, ORA, WHITE = (255, 59, 48), (255, 201, 40), (64, 214, 235), (255, 138, 48), (255, 255, 255)
M = json.loads((Path(__file__).resolve().parent / "map.json").read_text())
GRN, ICE = (52, 199, 89), (214, 240, 255)
# shot: map, view centre km, px per km at start/end, piece, where it lands (km), colour, the word it lands on, name, size line
SHOT = {1: ("eu", (-300, 230), (.36, .39), "texas", (-420, 270), RED, "landed", "TEXAS", "BIGGER THAN FRANCE"),
        2: ("eu", (330, 640), (.42, .45), "california", (360, 660), ORA, "crush", "CALIFORNIA", "BIGGER THAN ITALY"),
        3: ("eu", (190, -180), (.46, .50), "montana", (165, -200), CYA, "montana", "MONTANA", "BIGGER THAN GERMANY"),
        4: ("eu", (-560, -400), (.50, .54), "florida", (-600, -420), GRN, "florida", "FLORIDA", "BIGGER THAN ENGLAND")}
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
        finale(d, t, shot)
    else:
        board(d, k, shot, t, T, ctx)
    if hud(k, shot, t, T, ctx) and k:                # dark plate, so the name reads on a pale map
        d.rounded_rectangle([200, 140, 880, 530], 36, fill=INK + (225,), outline=(SHOT[shot.id][5] if shot.id in SHOT else YEL) + (255,), width=5)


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
    for i, (pc, col, x, y, s, a) in enumerate([("texas", RED, 330, 740, .33, -.05), ("montana", CYA, 800, 700, .34, .1), ("california", ORA, 300, 1090, .27, .1),
                                               ("florida", GRN, 780, 1010, .40, -.1)]):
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
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR STATE", size=112)
    if shot.id not in SHOT or T < land_t(shot, ctx) - .1:
        return None
    _, _, _, _, _, col, _, name, size = SHOT[shot.id]
    return dict(label="DROPPED AT REAL SIZE", value=name, color=YEL, vcolor=WHITE, sub=size, size=92 if len(name) > 11 else 112 if len(name) > 9 else 132)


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
    "title": "What If Texas Landed on Europe? 🤠🌍",
    "description": ("Texas is bigger than France, California is bigger than Italy, Montana is bigger than Germany and Florida is bigger than England. Here they are, dropped at their real size.\n\n"
                    "Which state should land next? Tell me in the comments.\n\n"
                    "True size on an equal-area map. Map data: Natural Earth, US Census. France means France in Europe.\n\n"
                    "#maps #geography #texas #usa #shorts"),
    "tags": ["maps", "geography", "true size", "texas vs europe", "texas vs france", "california vs italy", "montana vs germany", "us states", "map facts"],
    "pinned": "Which state should land next, and where? 👇",
}
