"""Maps Gone Wrong #10 - same latitude. Checked: London 51.5N, Calgary 51.0N; Paris 48.9N, Quebec City 46.8N; Rome 41.9N, Chicago 41.9N; Algiers 36.8N, Los Angeles 34.1N."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from PIL import ImageFont

from maps import CYA, INK, LAND, ORA, RED, WHITE, YEL, ease, land, plate, size

SLUG = "maps-gone-wrong-010-same-line"
NUM = 10
OPENING_TEMPLATE = "europe-slides-to-america"
TITLE = ('WHAT IF EUROPE SLID', 'NEXT TO AMERICA?')
TITLE_SIZE = 100
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="Slide Europe next to America, and look at London. It's farther north than Calgary!", shots=[1]),
    dict(text="Paris is farther north than snowy Quebec.", shots=[2]),
    dict(text="Rome? Exactly level with Chicago.", shots=[3]),
    dict(text="And Algiers, in Africa, is farther north than Los Angeles.", shots=[4]),
    dict(text="So who is level with your city?", shots=[5]),
]
KEYS = ["slide", "europe", "america", "london", "north", "calgary", "paris", "snowy", "quebec", "rome", "level", "chicago", "algiers", "africa", "los", "angeles", "your", "city"]
PUNCH = ["calgary", "quebec", "chicago", "angeles"]
FONT = str(HERE.parent.parent / "clip-factory" / "fonts" / "Montserrat-Black.ttf")
# shot: Europe city (name, lon, lat), America city, zoom, screen centre lon and lat, word for the line, colour, value, small line
SHOT = {1: (("LONDON", -.13, 51.5), ("CALGARY", -114.07, 51.05), .150, -76, 48, "london", RED, "LONDON", "NORTH OF CALGARY"),
        2: (("PARIS", 2.35, 48.86), ("QUEBEC", -71.2, 46.8), .30, -53, 46, "paris", CYA, "PARIS", "FARTHER NORTH THAN QUEBEC"),
        3: (("ROME", 12.5, 41.9), ("CHICAGO", -87.63, 41.88), .175, -57, 41, "rome", ORA, "ROME", "LEVEL WITH CHICAGO"),
        4: (("ALGIERS", 3.06, 36.75), ("LOS ANGELES", -118.24, 34.05), .140, -78, 36, "algiers", RED, "ALGIERS", "FARTHER NORTH THAN L.A.")}
SHIFT = -40                                         # degrees Europe is moved to the west
EU = (174, 226, 255)


def params(k, shot, ctx):
    return [], []


def line_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][5]) - .1, shot.start + (.9 if shot.id == 1 else .15))


def pin(d, x, y, name, col, k, up):
    f = ImageFont.truetype(FONT, 42)
    r = 15 * k
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=WHITE + (255,))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
    w = d.textlength(name, font=f) / 2 + 22
    x = min(max(x, w + 24), 1056 - w)
    y += -74 if up else 74
    d.rounded_rectangle([x - w, y - 34, x + w, y + 34], 20, fill=INK + (255,))
    d.text((x, y), name, font=f, fill=WHITE + (255,), anchor="mm")


def draw_under(d, k, shot, t, T, ctx):
    a, b, z, lon, lat, _, col, _, _ = SHOT.get(shot.id, SHOT[3])
    if shot.id == 5:
        z, lon, lat = .135, -70, 44
    z *= 1 + .05 * t / shot.dur
    f = lambda x, y: (540 + (x - lon * 73) * z, 860 + (y + lat * 100) * z)
    slide = (1 - ease((t + .1) / 1.0)) * 5200 if shot.id == 1 else 0
    g = lambda x, y: f(x + (SHIFT + 52) * 73 + slide, y)
    land(d, M["am"], f)
    land(d, M["eu"], g, fill=EU, edge=(110, 160, 200), side=(50, 90, 130))
    if shot.id == 5:
        for i, s in enumerate(SHOT.values()):
            y = f(0, -s[0][2] * 100)[1]
            q = ease((t - i * .16) / .4)
            d.line([(0, y), (1080 * q, y)], fill=s[6] + (255,), width=7)
    else:
        q = ease((T - line_t(shot, ctx)) / .55)
        (n1, x1, y1), (n2, x2, y2) = a, b
        p1, p2 = f((x1 + SHIFT) * 73 + slide, -y1 * 100), f(x2 * 73, -y2 * 100)
        if q > 0:
            d.line([(p1[0], p1[1]), (p1[0] + (min(p2[0], 60) - 80 - p1[0]) * q, p1[1])], fill=INK + (120,), width=18)
            d.line([(p1[0], p1[1]), (p1[0] + (min(p2[0], 60) - 80 - p1[0]) * q, p1[1])], fill=col + (255,), width=9)
        if q > .02:
            pin(d, *p1, n1, col, 1, True)
        if q > .75:
            pin(d, *p2, n2, YEL, 1, False)
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col if shot.id in SHOT else YEL)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR CITY", size=112)
    if shot.id not in SHOT or T < line_t(shot, ctx) + .45:
        return None
    s = SHOT[shot.id]
    return dict(label="SAME LINE ON THE MAP", value=s[7], color=YEL, vcolor=WHITE, sub=s[8], size=size(s[7]))


def fx(ctx):
    L = [line_t(s, ctx) + .45 for s in ctx.shots if s.id in SHOT]
    return {"shake": [(a, .6) for a in L], "flash": [(a, .12) for a in L]}


def sound(ctx):
    ev = [("whoosh", .05)]
    for s in ctx.shots:
        if s.id in SHOT:
            a = line_t(s, ctx)
            ev += [("whoosh", a), ("boom", a + .45, .8, 50)]
    return ev + [("shimmer", ctx.w("your"))]


UPLOAD = {
    "title": "What If Europe Slid Next to America? 🌍➡️🌎",
    "description": "London is farther north than Calgary, Paris is farther north than Quebec City, Rome is level with Chicago, and Algiers in Africa is farther north than Los Angeles.\n\nWhich city is level with yours? Tell me in the comments.\n\nEurope is only moved sideways: every city keeps its real latitude. Map data: Natural Earth, US Census.\n\n#maps #geography #europe #usa #shorts",
    "tags": ["maps", "geography", "europe vs usa", "same latitude", "london calgary", "rome chicago", "latitude map", "cities on the same latitude", "map facts"],
    "pinned": "Write your city and find who is on the same line 👇",
}
