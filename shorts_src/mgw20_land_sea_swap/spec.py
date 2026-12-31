"""Maps Gone Wrong #20 - land and sea trade places, heights and depths flipped. Checked: oceans 71% of Earth; Pacific about 165M km2, all land 149M; Mariana Trench about 10.9 km deep, Everest 8.85 km; Caspian Sea about 371,000 km2, Japan 378,000."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, plate, poly, size

SLUG = "maps-gone-wrong-020-land-sea-swap"
NUM = 20
OPENING_TEMPLATE = "land-turns-to-sea"
TITLE = ('WHAT IF LAND', 'AND SEA SWAPPED?')
TITLE_SIZE = 118
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='What if land and sea swapped? Every country is now underwater!', shots=[1]),
    dict(text='The Pacific is one giant continent, bigger than all our land today.', shots=[2]),
    dict(text='The deepest trench is now a mountain, taller than Everest.', shots=[3]),
    dict(text="And the Caspian Sea? It's an island the size of Japan.", shots=[4]),
    dict(text='So where would you live?', shots=[5]),
]
KEYS = ['land', 'sea', 'swapped', 'every', 'country', 'underwater', 'pacific', 'giant', 'continent', 'bigger', 'deepest', 'trench', 'mountain', 'taller', 'everest', 'caspian', 'island', 'size', 'japan', 'where', 'live']
PUNCH = ['swapped', 'continent', 'mountain', 'island']
from PIL import ImageFont  # noqa: E402

FONT = str(HERE.parent.parent / "clip-factory" / "fonts" / "Montserrat-Black.ttf")
# shot: map, centre km, zoom from-to, word for the drop, colour, value, small line, pins (name, x, y, colour)
SHOT = {1: ("atl", (0, -300), (.078, .090), "swapped", CYA, "UNDERWATER", "LAND IS NOW SEA", [("AMERICA SEA", -5000, -4300, CYA), ("AFRICA SEA", 4300, -500, CYA), ("BRAZIL SEA", -3240, 2813, CYA)]),
        2: ("pac", (0, -300), (.078, .086), "continent", GRN, "PACIFICA", "165 MILLION KM²", [("NEW CONTINENT", 0, 0, GRN)]),
        3: ("mar", (0, 0), (.13, .19), "mountain", ORA, "11 KM HIGH", "THE MARIANA TRENCH, FLIPPED", [("NEW TALLEST PEAK", 22, 700, ORA)]),
        4: ("cas", (0, 60), (.44, .66), "island", YEL, "CASPIA", "371,000 KM²", [("ISLAND", 420, 60, RED)]),
        5: ("atl", (0, -300), (.095, .080), "live", CYA, "", "", [])}
SEA_, SEA2 = (24, 104, 176), (96, 178, 232)


def word_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][3]), shot.start + .3)


def params(k, shot, ctx):
    return [word_t(shot, ctx) - shot.start if shot.id == 1 else -5], []


def pin(d, x, y, name, col, q):
    f = ImageFont.truetype(FONT, 40)
    w = (d.textlength(name, font=f) / 2 + 22) * q
    x = min(max(x, w + 24), 1056 - w)
    d.rounded_rectangle([x - w, y - 34, x + w, y + 34], 20, fill=INK + (255,), outline=col + (255,), width=4)
    if q > .9:
        d.text((x, y), name, font=f, fill=WHITE + (255,), anchor="mm")


def draw_under(d, k, shot, t, T, ctx):
    name, (cx, cy), (s0, s1), _, col, val, _, pins = SHOT[shot.id]
    s = s0 + (s1 - s0) * ease(t / shot.dur)
    f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
    k_ = ease((T - word_t(shot, ctx)) / .5) if shot.id == 1 else 1
    mix = lambda a, b: tuple(int(p + (q - p) * k_) for p, q in zip(a, b))
    vis = [r for r in M[name] if any(-60 < f(*q)[0] < 1140 and -60 < f(*q)[1] < 1980 for q in r[::3])]
    for r in vis:                                    # shore: a dark lip, then the water
        poly(d, r, f, mix((128, 98, 62), (112, 84, 48)) + (255,), dy=9 if k_ < .5 else -9)
    for r in vis:
        poly(d, r, f, mix(LAND, SEA_) + (255,), outline=mix(EDGE, SEA2) + (255,), width=3)
    if shot.id == 3:                                 # the flipped trench rises as a mountain
        q = ease((T - word_t(shot, ctx) + .35) / .6)
        x, y = f(22, 420)
        h, w = 430 * q, 250
        if q > 0:
            d.polygon([(x - w, y), (x, y - h), (x + w, y)], fill=(120, 92, 74, 255))
            d.polygon([(x, y - h), (x + w, y), (x + 40, y)], fill=(78, 58, 50, 255))
            d.polygon([(x - w * .30, y - h * .70), (x, y - h), (x + w * .30, y - h * .70), (x + 34, y - h * .60), (x + 6, y - h * .72), (x - 30, y - h * .58)], fill=(255, 255, 255, 255))
            e = h * 8.85 / 10.9
            d.line([(x - 330, y - e), (x + 330, y - e)], fill=YEL + (255,), width=7)
            if q > .9:
                pin(d, x + 320, y - e + 52, "EVEREST", YEL, 1)
    for i, (n, x, y, c) in enumerate(pins):
        q = ease((T - word_t(shot, ctx) - .25 - .18 * i) / .3)
        if q > .05:
            pin(d, *f(x, y), n, c, q)
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YOUR NEW HOME", size=112)
    if T < word_t(shot, ctx):
        return None
    s = SHOT[shot.id]
    return dict(label="LAND AND SEA SWAPPED", value=s[5], color=YEL, vcolor=WHITE, sub=s[6], size=size(s[5]))


def fx(ctx):
    L = [word_t(s, ctx) for s in ctx.shots if s.id < 5]
    return {"shake": [(a, .8) for a in L], "flash": [(a, .15) for a in L[:2]]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id < 5:
            a = word_t(s, ctx)
            ev += [("whoosh", max(a - .42, 0)), ("boom", a, .9, 46)]
    return ev + [("shimmer", ctx.w("where"))]


UPLOAD = {
    "title": 'What If Land and Sea Swapped? 🌍🔄🌊',
    "description": 'Every country turns into sea and the oceans turn into land. The Pacific becomes one continent, bigger than all our land today, the Mariana Trench becomes the tallest mountain, and the Caspian Sea an island the size of Japan.\n\nWhere would you live? Tell me in the comments.\n\nImagined world: heights and depths are simply flipped. Equal-area map. Map data: Natural Earth.\n\n#maps #geography #ocean #whatif #shorts',
    "tags": ['maps', 'geography', 'land and sea swapped', 'inverted world map', 'what if oceans were land', 'pacific continent', 'mariana trench', 'caspian sea', 'map facts'],
    "pinned": 'Where would you live? 👇',
}
