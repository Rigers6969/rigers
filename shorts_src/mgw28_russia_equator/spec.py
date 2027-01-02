"""Maps Gone Wrong #28 - countries slide on a Mercator map, which stretches everything far from the equator. Checked: Greenland 2.17 million km2, DR Congo 2.34; Iceland about 103,000 km2, Cuba about 110,000; a shape at 65 degrees looks about 5 to 6 times too big in area. Every shape is moved on the globe and drawn again on the same map."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, land, plate, poly, size

SLUG = "maps-gone-wrong-028-russia-equator"
NUM = 28
OPENING_TEMPLATE = "russia-slides-down"
TITLE = ('WHAT IF RUSSIA', 'SLID TO THE EQUATOR?')
TITLE_SIZE = 104
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='What if Russia slid down to the equator? Watch it shrink!', shots=[1]),
    dict(text="Greenland looks gigantic. But down here, it's smaller than the Congo!", shots=[2]),
    dict(text='Now push India up north. It blows up like a balloon!', shots=[3]),
    dict(text="Iceland looks way bigger than Cuba. Nope, it's smaller!", shots=[4]),
    dict(text='Your flat map stretches everything near the poles. So what should we slide next?', shots=[5]),
]
KEYS = ['russia', 'slid', 'equator', 'watch', 'shrink', 'greenland', 'gigantic', 'smaller', 'congo', 'push', 'india', 'up', 'north', 'blows', 'balloon', 'iceland', 'bigger', 'cuba', 'nope', 'flat', 'map', 'stretches', 'poles', 'slide', 'next']
PUNCH = ['shrink', 'smaller', 'balloon', 'nope']
# shot: country, from, to (lon, lat), camera (lon, screen y of the equator, pixels per degree), word, colour, value, small line, country it lands on
SHOT = {1: ("russia", (95, 62), (95, 2), (95, 1060, 4.7), "shrink", RED, "RUSSIA", "IT NEVER CHANGED SIZE"),
        2: ("greenland", (-41.8, 73), (5, -3), (-5, 1060, 5.0, 14, 850, 10.5), "smaller", CYA, "GREENLAND", "SMALLER THAN DR CONGO"),
        3: ("india", (80, 22), (80, 60), (80, 1110, 5.2), "balloon", ORA, "INDIA", "THE SAME INDIA"),
        4: ("iceland", (-18.6, 65), (-79.4, 25.6), (-49, 1364, 12, -79.4, 1500, 25), "nope", RED, "ICELAND", "SMALLER THAN CUBA")}
ON = {2: ("congo", ORA), 4: ("cuba", ORA)}
LAB = "THE MAP LIES"
from PIL import ImageFont  # noqa: E402

FONT = str(HERE.parent.parent / "clip-factory" / "fonts" / "Montserrat-Black.ttf")


def params(k, shot, ctx):
    return [], []


def word_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][4]), shot.start + .3)


def pin(d, x, y, name, col, q):
    f = ImageFont.truetype(FONT, 40)
    w = (d.textlength(name, font=f) / 2 + 22) * q
    x = min(max(x, w + 24), 1056 - w)
    d.rounded_rectangle([x - w, y - 34, x + w, y + 34], 20, fill=INK + (255,), outline=col + (255,), width=4)
    if q > .7:
        d.text((x, y), name, font=f, fill=WHITE + (255,), anchor="mm")


import numpy as np  # noqa: E402

R_ = 180 / math.pi


def slide(ring, a, b):
    """Move a shape on the globe: its centre goes from a to b (lon, lat), north stays up."""
    lo, la = np.radians(np.array(ring)).T
    x, y, z = np.cos(la) * np.cos(lo - math.radians(a[0])), np.cos(la) * np.sin(lo - math.radians(a[0])), np.sin(la)
    w = math.radians(b[1] - a[1])
    x, z = x * math.cos(w) - z * math.sin(w), x * math.sin(w) + z * math.cos(w)
    return np.degrees(np.arctan2(y, x)) + b[0], np.degrees(np.arcsin(np.clip(z, -1, 1)))


def merc(lon, lat, cam):
    lat = np.radians(np.clip(lat, -80, 85))
    return 540 + (lon - cam[0]) * cam[2], cam[1] - R_ * np.log(np.tan(math.pi / 4 + lat / 2)) * cam[2]


def shape(d, ring, a, b, cam, fill, edge, width, dy=0, dx=0):
    X, Y = merc(*slide(ring, a, b), cam)
    p = [(float(x) + dx, float(y) + dy) for x, y in zip(X, Y)]
    d.polygon(p, fill=fill)
    if edge:
        d.line(p + p[:2], fill=edge, width=width, joint="curve")


def world(d, cam, skip):
    for side in (1, 0):
        for n, rings in M["land"].items():
            if n == skip:
                continue
            for r in rings:
                lo, la = np.array(r).T
                for o in (-360, 0, 360):
                    X, Y = merc(lo + o, la, cam)
                    if X.max() < -20 or X.min() > 1100:
                        continue
                    p = [(float(x), float(y) + 9 * side) for x, y in zip(X, Y)]
                    if side:
                        d.polygon(p, fill=(128, 98, 62, 255))
                    else:
                        d.polygon(p, fill=LAND + (255,))
                        d.line(p + p[:2], fill=EDGE + (255,), width=2)


def draw_under(d, k, shot, t, T, ctx):
    lt = word_t(shot, ctx) if shot.id < 5 else 0
    if shot.id == 5:
        cam = (-60, 1090, 4.8)
        u = .5 + .5 * math.cos(t * 2.6)
        name, a, b, col = "canada", (-96.5, 60), (-60, 2), RED
        b = (a[0] + (b[0] - a[0]) * (1 - u), a[1] + (b[1] - a[1]) * (1 - u))
    else:
        name, a, b1, cam, _, col, _, _ = SHOT[shot.id]
        s0 = .35 if shot.id == 1 else .15
        u = ease((t - s0) / max(lt - shot.start - s0 + .15, .8))
        b = (a[0] + (b1[0] - a[0]) * u, a[1] + (b1[1] - a[1]) * u)
    if len(cam) > 3:
        cam = tuple(p + (q - p) * u for p, q in zip(cam[:3], cam[3:]))
    world(d, cam, {"russia": "Russia", "greenland": "Greenland", "india": "India", "iceland": "Iceland", "canada": "Canada"}[name])
    y = cam[1]
    for i in range(0, 1080, 44):                     # the equator
        d.line([(i, y), (i + 24, y)], fill=(255, 90, 60, 255), width=5)
    if shot.id in ON:
        n, c = ON[shot.id]
        for r in M["mov"][n]:
            shape(d, r, (0, 0), (0, 0), cam, c + (255,), WHITE + (255,), 4)
    for r in M["mov"][name]:                         # the empty hole where it was
        shape(d, r, a, a, cam, (10, 50, 90, 90), (255, 255, 255, 150), 3)
    for r in M["mov"][name]:
        shape(d, r, a, b, cam, INK + (110,), None, 0, 24, 14)
    for r in M["mov"][name]:
        shape(d, r, a, b, cam, tuple(int(q * .55) for q in col) + (255,), None, 0, 11)
    al = 215 if shot.id == 2 and u > .97 else 255
    for r in M["mov"][name]:
        shape(d, r, a, b, cam, col + (al,), WHITE + (255,), 4)
    X, Y = merc(np.array([b[0]]), np.array([b[1]]), cam)
    if shot.id in ON and T > lt:
        n = {"congo": "DR CONGO", "cuba": "CUBA"}[ON[shot.id][0]]
        pin(d, *(float(v[0]) for v in (merc(np.array([24.0]), np.array([-14.0]), cam) if shot.id == 2 else merc(np.array([-79.4]), np.array([18.6]), cam))), n, ORA, ease((T - lt) / .25))
    if shot.id == 1 and t < lt - shot.start:
        pass
    pin(d, 190, y - 44, "EQUATOR", RED, 1)
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR COUNTRY", size=112)
    if T < word_t(shot, ctx):
        return None
    s = SHOT[shot.id]
    return dict(label=LAB, value=s[6], color=YEL, vcolor=WHITE, sub=s[7], size=size(s[6]))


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
    "title": 'What If Russia Slid to the Equator? 🇷🇺⬇️',
    "description": 'Flat world maps stretch everything near the poles. Slide Russia or Greenland down to the equator and they shrink. Push India north and it blows up like a balloon.\n\nWhich country should we slide next? Tell me in the comments.\n\nMercator map. The countries never change size, only the map does.\n\nMap data: Natural Earth.\n\n#maps #geography #russia #india #shorts',
    "tags": ['maps', 'geography', 'mercator map', 'true size of countries', 'russia equator', 'greenland real size', 'map lies', 'iceland vs cuba', 'india size'],
    "pinned": 'Which country should we slide next? 👇',
}
