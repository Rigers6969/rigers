"""Maps Gone Wrong #27 - where people live. Checked: a circle 3,300 km in radius around Mong Khet, Myanmar holds more than half of all people (Danny Quah; the older Valeriepieris circle is the same idea); about 60% of Canadians live south of Seattle's latitude (southern Ontario, southern Quebec, the Maritimes); Sydney, Melbourne, Brisbane, Perth and Adelaide hold over 60% of Australians; about 95% of Egyptians live along the Nile and its delta; Bangladesh about 173 million, Russia about 144 million."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, land, plate, poly, size

SLUG = "maps-gone-wrong-027-half-world-circle"
NUM = 27
OPENING_TEMPLATE = "circle-drops-on-asia"
TITLE = ('HALF THE WORLD LIVES', 'IN THIS CIRCLE?')
TITLE_SIZE = 104
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='Half the world lives inside this one circle! Over 4 billion people.', shots=[1]),
    dict(text="Most of Canada lives below this line. That's farther south than Seattle!", shots=[2]),
    dict(text='Most of Australia lives in just five cities.', shots=[3]),
    dict(text='And in Egypt, almost everyone lives along this one river.', shots=[4]),
    dict(text='But look at tiny Bangladesh. It has more people than Russia!', shots=[5]),
    dict(text='So, do you live inside the circle?', shots=[6]),
]
KEYS = ['half', 'world', 'inside', 'circle', '4', 'billion', 'people', 'most', 'canada', 'below', 'line', 'south', 'seattle', 'australia', 'five', 'cities', 'egypt', 'everyone', 'river', 'tiny', 'bangladesh', 'more', 'russia', 'you', 'live']
PUNCH = ['circle', 'line', 'five', 'river', 'bangladesh']
# shot: map, centre km, zoom from-to, word, colour, value, small line
SHOT = {1: ("w", (0, 0), (.105, .120), "circle", RED, "4 BILLION", "PEOPLE IN ONE CIRCLE"),
        2: ("ca", (300, 200), (.185, .200), "below", RED, "6 OUT OF 10", "CANADIANS LIVE BELOW IT"),
        3: ("au", (0, 420), (.205, .225), "australia", ORA, "5 CITIES", "MOST AUSTRALIANS"),
        4: ("eg", (0, -40), (.52, .60), "everyone", CYA, "95%", "LIVE ALONG THE NILE"),
        5: ("ru", (100, 300), (.108, .118), "bangladesh", RED, "173 MILLION", "RUSSIA HAS 144 MILLION"),
        6: ("w", (0, 0), (.100, .112), "inside", RED, "", "")}
LAB = "WHERE PEOPLE LIVE"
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


import random  # noqa: E402

GREY, GEDGE = (206, 198, 178), (160, 150, 126)


def draw_under(d, k, shot, t, T, ctx):
    name, (cx, cy), (s0, s1), _, col, _, _ = SHOT[shot.id]
    s = s0 + (s1 - s0) * ease(t / shot.dur)
    lt = word_t(shot, ctx) if shot.id not in (5, 6) else shot.start + .2
    if shot.id == 1:
        lt = shot.start + .35
    f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
    land(d, M[name], f, GREY, GEDGE)
    q = ease((T - lt + .05) / .35)
    if shot.id in (1, 6):                            # the circle: the land inside it lights up
        x, y = f(0, 0)
        r = 3300 * s * (1 + 1.6 * (1 - q))
        if q > .9:
            for ring in M["in"]:
                poly(d, ring, f, (255, 176, 66, 255), outline=(180, 84, 20, 255), width=3)
        rr = r + 10 * math.sin(t * 5) * (q > .95)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=WHITE + (255,), width=22)
        d.ellipse([x - rr + 4, y - rr + 4, x + rr - 4, y + rr - 4], outline=RED + (255,), width=13)
        if q > .9:
            for i, (n, c_) in enumerate((("india", ORA), ("china", RED))):
                pin(d, *f(*M["pins"][n]), {"india": "INDIA", "china": "CHINA"}[n], c_, ease((T - lt - .45 - .15 * i) / .25))
    if shot.id == 2:
        for r in M["canada"]:
            poly(d, r, f, (255, 241, 204, 255), outline=(190, 110, 50, 255), width=4)
        P = [f(*p) for p in M["par"]]
        P = P[:max(2, int(len(P) * ease((T - lt + .3) / .6)))]
        d.line(P, fill=WHITE + (255,), width=22, joint="curve")
        d.line(P, fill=RED + (255,), width=12, joint="curve")
        for i, (n, p) in enumerate(M["cities"].items()):
            south = n in ("Toronto", "Ottawa", "Montreal", "Quebec", "Halifax")
            z = ease((T - lt - .1 * i) / .25)
            r = (30 if n in ("Toronto", "Montreal") else 20 if south else 12) * z
            x, y = f(*p)
            if n != "Seattle":
                d.ellipse([x - r, y - r, x + r, y + r], fill=(RED if south else (120, 130, 140)) + (255,), outline=WHITE + (255,), width=4)
        x, y = f(*M["cities"]["Seattle"])
        w = ctx.w("seattle")
        if T > w - .1:
            pin(d, x + 60, y + 70, "SEATTLE", CYA, ease((T - w + .1) / .25))
        if T > lt + .6:
            pin(d, f(*M["cities"]["Toronto"])[0] - 30, f(*M["cities"]["Toronto"])[1] + 90, "TORONTO", RED, ease((T - lt - .6) / .25))
    if shot.id == 3:
        for r in M["aus"]:
            poly(d, r, f, (255, 226, 160, 255), outline=(190, 110, 50, 255), width=4)
        for i, (n, p) in enumerate(M["five"].items()):
            z = ease((T - lt + .2 - .16 * i) / .25)
            if z < .05:
                continue
            x, y = f(*p)
            r = (40 if i < 2 else 28) * z * (1 + .08 * math.sin(t * 7 + i))
            d.ellipse([x - r, y - r, x + r, y + r], fill=RED + (255,), outline=WHITE + (255,), width=5)
            o = {"SYDNEY": (-10, 70), "MELBOURNE": (-190, 50), "BRISBANE": (-170, 0), "PERTH": (90, -62), "ADELAIDE": (-150, -4)}[n]
            pin(d, x + o[0], y + o[1], n, ORA, z)
    if shot.id == 4:
        for r in M["egypt"]:
            poly(d, r, f, (255, 226, 160, 255), outline=(190, 110, 50, 255), width=4)
        P = [f(*p) for p in M["nile"]]
        u = max(2, int(len(P) * ease((t - .1) / max(lt - shot.start, .6))))
        for w_, c_ in ((54, (90, 190, 80)), (16, (40, 130, 235))):
            d.line(P[:u], fill=c_ + (255,), width=w_, joint="curve")
        if u >= len(P) - 1:
            poly(d, M["delta"], f, (90, 190, 80, 255), outline=(60, 140, 60, 255), width=4)
        if T > lt:
            rr = random.Random(3)
            for i in range(int(90 * ease((T - lt) / .9))):
                j = rr.randrange(len(P) - 1)
                v = rr.random()
                x, y = P[j][0] * (1 - v) + P[j + 1][0] * v + rr.uniform(-24, 24), P[j][1] * (1 - v) + P[j + 1][1] * v + rr.uniform(-12, 12)
                if i % 3 == 0:
                    a = M["delta"][rr.randrange(len(M["delta"]) - 1)]
                    a = f(*a)
                    o = f(*M["delta"][0])
                    v = .55 + .4 * rr.random()
                    x, y = o[0] + (a[0] - o[0]) * v, o[1] + (a[1] - o[1]) * v
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=RED + (255,), outline=WHITE + (255,), width=3)
            x, y = f(*M["pins"]["cairo"])
            pin(d, x + 140, y, "CAIRO", CYA, ease((T - lt) / .25))
            pin(d, *f(-340, 260), "EMPTY DESERT", ORA, ease((T - lt - .4) / .25))
    if shot.id == 5:
        for r in M["russia"]:
            poly(d, r, f, (150, 186, 220, 255), outline=(70, 110, 160, 255), width=4)
        b = ease((T - lt) / .3) * (1 + .12 * math.sin(t * 8))
        x, y = f(*M["pins"]["bang"])
        for r in M["bang"]:
            poly(d, r, f, RED + (255,), outline=WHITE + (255,), width=4)
        r = 74 * b
        d.ellipse([x - r, y - r, x + r, y + r], outline=RED + (255,), width=10)
        pin(d, x - 270, y, "BANGLADESH", RED, ease((T - lt) / .25))
        pin(d, *f(*M["pins"]["russia"]), "RUSSIA", CYA, ease((T - lt - .2) / .25))
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col)



def hud(k, shot, t, T, ctx):
    if shot.id == 6:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT: IN OR OUT?", size=112)
    if T < word_t(shot, ctx):
        return None
    s = SHOT[shot.id]
    return dict(label=LAB, value=s[5], color=YEL, vcolor=WHITE, sub=s[6], size=size(s[5]))


def fx(ctx):
    L = [word_t(s, ctx) for s in ctx.shots if s.id < 6]
    return {"shake": [(a, .8) for a in L], "flash": [(a, .15) for a in L[:2]]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id < 6:
            a = word_t(s, ctx)
            ev += [("whoosh", max(a - .42, 0)), ("boom", a, .9, 46)]
    return ev + [("shimmer", ctx.shots[-1].start + .3)]


UPLOAD = {
    "title": 'Half the World Lives in THIS Circle? 🔴🌏',
    "description": 'More than 4 billion people live inside one circle around Southeast Asia. Most of Canada lives farther south than Seattle, most Australians live in five cities, and tiny Bangladesh has more people than Russia.\n\nAre you inside the circle or outside? Tell me in the comments.\n\nMap data: Natural Earth.\n\n#maps #geography #population #asia #shorts',
    "tags": ['maps', 'geography', 'half the world circle', 'valeriepieris circle', 'population map', 'canada population', 'egypt nile', 'bangladesh vs russia', 'map facts'],
    "pinned": 'Inside the circle or outside? 👇',
}
