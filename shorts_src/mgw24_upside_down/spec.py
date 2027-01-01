"""Maps Gone Wrong #24 - the world with south on top. Checked: north on top is only a habit; al-Idrisi's world map (1154, for King Roger II of Sicily) has south on top; the original Apollo 17 Blue Marble photo had south on top."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, land, plate, poly, size

SLUG = "maps-gone-wrong-024-upside-down"
NUM = 24
OPENING_TEMPLATE = "world-turns-over"
TITLE = ('WHAT IF THE WORLD', 'WAS UPSIDE DOWN?')
TITLE_SIZE = 110
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if we turned the world map upside down? It's not even wrong!", shots=[1]),
    dict(text='Australia is now on top of the world.', shots=[2]),
    dict(text='And Florida sticks up, like a thumb.', shots=[3]),
    dict(text='900 years ago, one of the best maps on Earth really had south on top!', shots=[4]),
    dict(text='So which way up is your country?', shots=[5]),
]
KEYS = ['turned', 'world', 'map', 'upside', 'down', 'not', 'wrong', 'australia', 'top', 'florida', 'sticks', 'up', 'thumb', '900', 'years', 'ago', 'best', 'maps', 'earth', 'south', 'which', 'way', 'country']
PUNCH = ['upside', 'australia', 'thumb', 'south']
# shot: map, centre km, zoom from-to, word, colour, value, small line, pins (name, x km, y km, colour)
SHOT = {1: ("w", (0, 0), (.078, .088), "upside", CYA, "SOUTH IS UP", "SPACE HAS NO UP OR DOWN", [("AFRICA", 558, 1800, ORA), ("EUROPE", 300, -4300, CYA)]),
        2: ("au", (0, 300), (.110, .135), "australia", ORA, "AUSTRALIA", "TOP OF THE WORLD", [("AUSTRALIA", 0, -100, ORA)]),
        3: ("fl", (120, 60), (.34, .44), "florida", RED, "FLORIDA", "THUMBS UP!", [("MIAMI", 700, 470, RED), ("CUBA", 300, 1000, CYA)]),
        4: ("old", (600, -900), (.100, .112), "south", YEL, "THE YEAR 1154", "AL-IDRISI'S WORLD MAP", [("AFRICA", 200, 900, ORA), ("EUROPE", -500, -2700, CYA), ("ARABIA", 3000, -100, YEL)]),
        5: ("w", (0, 0), (.088, .080), "which", CYA, "", "", [])}
LAB = "THE WORLD, TURNED OVER"
from PIL import ImageFont  # noqa: E402

FONT = str(HERE.parent.parent / "clip-factory" / "fonts" / "Montserrat-Black.ttf")


def params(k, shot, ctx):
    return [], []


def word_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][3]), shot.start + .3)


def pin(d, x, y, name, col, q):
    f = ImageFont.truetype(FONT, 40)
    w = (d.textlength(name, font=f) / 2 + 22) * q
    x = min(max(x, w + 24), 1056 - w)
    d.rounded_rectangle([x - w, y - 34, x + w, y + 34], 20, fill=INK + (255,), outline=col + (255,), width=4)
    if q > .7:
        d.text((x, y), name, font=f, fill=WHITE + (255,), anchor="mm")


def draw_under(d, k, shot, t, T, ctx):
    name, (cx, cy), (s0, s1), _, col, _, _, pins = SHOT[shot.id]
    s = s0 + (s1 - s0) * ease(t / shot.dur)
    lt = word_t(shot, ctx)
    a = math.pi * ease((T - lt + .35) / .8) if shot.id == 1 else math.pi * (1 + 2 * ease((t - .2) / 1.2)) if shot.id == 5 else math.pi
    if shot.id == 1 and T > lt + .45:
        a += .10 * math.exp(-(T - lt - .45) * 4) * math.sin((T - lt - .45) * 16)
    c, n = math.cos(a), math.sin(a)
    f = lambda x, y: (540 + ((x - cx) * c - (y - cy) * n) * s, 860 + ((x - cx) * n + (y - cy) * c) * s)
    old = shot.id == 4
    if old:                                          # old paper
        d.rectangle([0, 0, 1080, 1920], fill=(212, 184, 134, 255))
    vis = [r for r in M[name] if any(-60 < f(*q)[0] < 1140 and -60 < f(*q)[1] < 1980 for q in r[::3])]
    if not old:
        for r in vis:
            poly(d, r, f, (128, 98, 62, 255), dy=9)
    for r in vis:
        poly(d, r, f, (236, 214, 170, 255) if old else LAND + (255,), outline=(112, 74, 40, 255) if old else EDGE + (255,), width=3 if old else 2)
    for r in {2: M["hau"], 3: M["hfl"]}.get(shot.id, []):
        poly(d, r, f, tuple(int(q * .55) for q in col) + (255,), dy=12)
    q_ = ease((T - lt + .15) / .25)
    for r in {2: M["hau"], 3: M["hfl"]}.get(shot.id, []):
        poly(d, r, f, tuple(int(p + (q - p) * q_) for p, q in zip(LAND, col)) + (255,), outline=WHITE + (255,), width=5)
    for i, (nm, x, y, cc) in enumerate(pins):
        q = ease((T - lt - .45 - .18 * i) / .3)
        if q > .05:
            pin(d, *f(x, y), nm, cc, q)
    if old or shot.id == 1:                          # an arrow that says where south is
        q = ease((T - lt - .2) / .4)
        if q > 0 and old:
            d.line([(930, 1010), (930, 1010 - 210 * q)], fill=RED + (255,), width=16)
            d.polygon([(890, 1010 - 200 * q), (970, 1010 - 200 * q), (930, 1010 - 290 * q)], fill=RED + (255,))
            pin(d, 930, 1060, "SOUTH", RED, q)
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR COUNTRY", size=112)
    if T < word_t(shot, ctx):
        return None
    s = SHOT[shot.id]
    return dict(label=LAB, value=s[5], color=YEL, vcolor=WHITE, sub=s[6], size=size(s[5]))


def fx(ctx):
    L = [word_t(s, ctx) for s in ctx.shots if s.id < 5]
    return {"shake": [(a, .8) for a in L], "flash": [(a, .15) for a in L[:2]]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id < 5:
            a = word_t(s, ctx)
            ev += [("whoosh", max(a - .42, 0)), ("boom", a, .9, 46)]
    return ev + [("shimmer", ctx.shots[-1].start + .3)]


UPLOAD = {
    "title": 'What If the World Was Upside Down? 🙃🌍',
    "description": 'North on top is only a habit. Turn the map over and Australia is on top of the world, while Florida sticks up like a thumb. In 1154 al-Idrisi drew one of the best world maps of his time with south on top.\n\nWhich way up is your country? Tell me in the comments.\n\nThe old map is a simplified picture, not a copy of the original.\n\nTrue size on an equal-area map. Map data: Natural Earth.\n\n#maps #geography #australia #florida #shorts',
    "tags": ['maps', 'geography', 'upside down world map', 'south up map', 'al idrisi map', 'australia on top', 'world map', 'map facts', 'why is north up'],
    "pinned": 'Which way up is your country? 👇',
}
