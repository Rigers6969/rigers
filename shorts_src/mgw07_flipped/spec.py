"""Maps Gone Wrong #7 - countries turned upside down around their southern (or northern) tip. Each map is centred on the hinge, where a turn is exact on the globe.
Computed: Norway about Lindesnes, North Cape lands at 43.7N 1.2W (south-west France). Japan (main islands) about south Kyushu, Hokkaido lands across Luzon (about 16N).
Great Britain about the Lizard, John o'Groats lands at 41.3N 6.7W (Portugal). Chile about Arica, Cape Horn lands at 19.2N 72.1W (Haiti)."""
import json
import math
from pathlib import Path

SLUG = "maps-gone-wrong-007-flipped"
NUM = 7
OPENING_TEMPLATE = "country-flips-over"
TITLE = ("WHAT IF COUNTRIES", "FLIPPED OVER?")
TITLE_SIZE = 116
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="What if Norway flipped upside down? Its top would land in France!", shots=[1]),
    dict(text="Flip Japan, and it crashes into the Philippines.", shots=[2]),
    dict(text="Flip Britain, and Scotland ends up in Portugal.", shots=[3]),
    dict(text="And Chile? It flips all the way to Haiti.", shots=[4]),
    dict(text="So which country should we flip next?", shots=[5]),
]
KEYS = ["norway", "flipped", "upside", "down", "france", "japan", "crashes", "philippines", "britain", "scotland", "portugal", "chile", "haiti", "flip", "next"]
PUNCH = ["france", "crashes", "portugal", "haiti"]
RED, YEL, CYA, ORA, WHITE = (255, 59, 48), (255, 201, 40), (64, 214, 235), (255, 138, 48), (255, 255, 255)
GRN, INK = (52, 199, 89), (10, 37, 64)
LAND, EDGE, SIDE = (255, 241, 204), (201, 176, 120), (128, 98, 62)
M = json.loads((Path(__file__).resolve().parent / "map.json").read_text())
# shot: country, px per km, screen y of the hinge, start word, landing word, turn (+1 = clockwise), colour, name, size line
SHOT = {1: ("norway", .215, 745, "flipped", "france", 1, RED, "NORWAY", "ITS TOP LANDS IN FRANCE"),
        2: ("japan", .215, 765, "flip", "crashes", 1, ORA, "JAPAN", "LANDS ON THE PHILIPPINES"),
        3: ("britain", .36, 770, "flip", "portugal", -1, CYA, "BRITAIN", "SCOTLAND IS IN PORTUGAL"),
        4: ("chile", .108, 1035, "chile", "haiti", 1, GRN, "CHILE", "4,300 KM, ALL THE WAY TO HAITI")}


def params(k, shot, ctx):
    return [], []


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def land_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][4]) + 0.05, shot.start + 0.8)


def poly(d, r, f, fill, dx=0, dy=0, outline=None, width=0):
    pts = [(f(x, y)[0] + dx, f(x, y)[1] + dy) for x, y in r]
    if fill:
        d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + pts[:2], fill=outline, width=width, joint="curve")


def country(d, pc, f, col, big=9, width=4):
    for r in M[pc]["ring"]:
        poly(d, r, f, INK + (110,), dx=12, dy=22)
    for r in M[pc]["ring"]:
        poly(d, r, f, tuple(int(q * .55) for q in col) + (255,), dy=big)
    for r in M[pc]["ring"]:
        poly(d, r, f, col + (255,), outline=WHITE + (255,), width=width)


def draw_under(d, k, shot, t, T, ctx):
    if shot.id == 5:
        for i, (pc, col, x, y, s) in enumerate([("norway", RED, 250, 960, .24), ("japan", ORA, 470, 980, .20), ("britain", CYA, 760, 930, .30), ("chile", GRN, 900, 1230, .085)]):
            a = 2 * math.pi * ease((t - .15 - i * .22) / .9) * (1 if i % 2 else -1) + .1 * math.sin(t * 2 + i)
            c, n = math.cos(a), math.sin(a)
            ox, oy = M[pc]["top"][0] / 2, M[pc]["top"][1] / 2
            country(d, pc, lambda px, py: (x + ((px - ox) * c - (py - oy) * n) * s, y - 60 + ((px - ox) * n + (py - oy) * c) * s), col, 7, 3)
    else:
        board(d, shot, t, ctx)
    if hud(k, shot, t, T, ctx) and k:                # dark plate, so the name reads on a pale map
        d.rounded_rectangle([200, 140, 880, 530], 36, fill=INK + (225,), outline=(SHOT[shot.id][6] if shot.id in SHOT else YEL) + (255,), width=5)


def board(d, shot, t, ctx):
    pc, s, y0, _, _, turn, col, _, _ = SHOT[shot.id]
    s *= .97 + .05 * ease(t / shot.dur)
    f = lambda x, y: (540 + x * s, y0 + y * s)
    vis = [r for r in M[pc]["base"] if any(-80 < f(*q)[0] < 1160 and -80 < f(*q)[1] < 2000 for q in r[::3])]
    for r in vis:
        poly(d, r, f, SIDE + (255,), dy=9)
    for r in vis:
        poly(d, r, f, LAND + (255,), outline=EDGE + (255,), width=2)
    lt = land_t(shot, ctx) - shot.start
    u = min(max((t - lt + .75) / .75, 0), 1)
    a = turn * math.pi * (u * u * u if u < 1 else 1 - .05 * math.exp(-(t - lt) * 5) * math.cos((t - lt) * 22))
    if u <= 0:
        a = -turn * .035 * (1 - math.cos(t * 9)) * min(t * 2, 1)          # it wobbles before it goes
    for i in range(7 if 0 < u < 1 else 0):                                   # motion trail
        b = a - turn * .09 * (i + 1) * u
        c, n = math.cos(b), math.sin(b)
        for r in M[pc]["ring"][:40]:
            poly(d, r, lambda x, y: f(x * c - y * n, x * n + y * c), col + (int(60 - 8 * i),))
    for r in M[pc]["ring"]:                                                  # where it was
        poly(d, r, f, INK + (70,), outline=WHITE + (170,), width=3)
    c, n = math.cos(a), math.sin(a)
    country(d, pc, lambda x, y: f(x * c - y * n, x * n + y * c), col, 10, 4)
    x, y = f(0, 0)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=YEL + (255,), outline=INK + (255,), width=4)
    if u >= 1:                                                               # the old top, marked where it lands
        tx, ty = f(-M[pc]["top"][0], -M[pc]["top"][1])
        q = (t - lt) % .9 / .9
        rr = 20 + 90 * q
        d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], outline=YEL + (int(255 * (1 - q)),), width=9)
        d.ellipse([tx - 14, ty - 14, tx + 14, ty + 14], fill=RED + (255,), outline=WHITE + (255,), width=4)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR COUNTRY", size=112)
    if shot.id not in SHOT or T < land_t(shot, ctx) - .1:
        return None
    return dict(label="FLIPPED UPSIDE DOWN", value=SHOT[shot.id][7], color=YEL, vcolor=WHITE, sub=SHOT[shot.id][8], size=132)


def fx(ctx):
    L = [land_t(s, ctx) for s in ctx.shots if s.id in SHOT]
    return {"shake": [(a, 1.0) for a in L], "flash": [(a, 0.15) for a in L]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id in SHOT:
            a = land_t(s, ctx)
            ev += [("whoosh", max(a - .7, 0)), ("whoosh", max(a - .35, 0)), ("boom", a, 0.9, 48)]
    return ev + [("shimmer", ctx.w("next"))]


UPLOAD = {
    "title": "What If Countries Flipped Upside Down? 🙃🌍",
    "description": ("Norway's top would land in France, Japan would hit the Philippines, Scotland would end up in Portugal and Chile would reach Haiti.\n\n"
                    "Which country should we flip next? Tell me in the comments.\n\n"
                    "Each country turns around its own tip, at true size on an equal-area map. Japan shows its main islands. Map data: Natural Earth.\n\n"
                    "#maps #geography #norway #japan #shorts"),
    "tags": ["maps", "geography", "countries upside down", "norway map", "japan and philippines", "chile", "great britain", "true size", "map facts"],
    "pinned": "Which country should we flip next? 👇",
}
