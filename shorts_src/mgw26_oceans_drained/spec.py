"""Maps Gone Wrong #26 - the oceans drain. Real depth lines (Natural Earth bathymetry), smoothed between the lines. Checked: most of the North Sea and the whole Bering Strait (about 50 m) are shallower than 200 m; the mid-ocean ridge is about 65,000 km long, the longest mountain chain on Earth, its top about 2,500 m down; Titanic lies at 3,800 m; the Mariana Trench is almost 11 km deep."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, land, plate, poly, size

SLUG = "maps-gone-wrong-026-oceans-drained"
NUM = 26
OPENING_TEMPLATE = "sea-drains-away"
TITLE = ('WHAT IF ALL THE', 'OCEANS DRAINED?')
TITLE_SIZE = 118
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='What if all the oceans drained? First, Britain joins Europe!', shots=[1]),
    dict(text='Now you can walk from Russia to Alaska.', shots=[2]),
    dict(text='Then mountains rise out of the sea. The longest chain on Earth!', shots=[3]),
    dict(text='Four kilometers down, the Titanic is lying in the sun.', shots=[4]),
    dict(text='The last water left? The Mariana Trench, almost 11 kilometers deep.', shots=[5]),
    dict(text='So, should we put the water back?', shots=[6]),
]
KEYS = ['oceans', 'drained', 'britain', 'joins', 'europe', 'walk', 'russia', 'alaska', 'mountains', 'rise', 'longest', 'chain', 'earth', 'four', 'kilometers', 'titanic', 'sun', 'last', 'water', 'mariana', 'trench', '11', 'deep', 'put', 'back']
PUNCH = ['joins', 'alaska', 'mountains', 'titanic', 'mariana']
# shot: map, zoom from-to, sea level (m down) from-to, word, colour, value, small line, pins (name, x, y on the screen at zoom 1 from the centre, colour)
SHOT = {1: ("europe", (1.0, 1.1), (0, 130), "joins", ORA, "-130 METERS", "BRITAIN IS NOT AN ISLAND", [("BRITAIN", -110, 75, ORA), ("EUROPE", 170, 150, GRN)]),
        2: ("bering", (1.0, 1.1), (0, 130), "walk", RED, "WALK OVER", "FROM ASIA TO AMERICA", [("RUSSIA", -150, -115, RED), ("ALASKA", 182, -85, CYA)]),
        3: ("atlantic", (1.0, 1.1), (200, 3700), "mountains", ORA, "65,000 KM", "MOUNTAINS UNDER THE SEA", [("MOUNTAINS", -86, -22, ORA)]),
        4: ("titanic", (1.0, 1.3), (1500, 4300), "titanic", RED, "3.8 KM DOWN", "THE TITANIC", [("CANADA", -80, -185, ORA)]),
        5: ("mariana", (1.0, 1.5), (3800, 6300), "mariana", CYA, "11 KM DEEP", "THE LAST WATER ON EARTH", [("PHILIPPINES", -400, 60, ORA)]),
        6: ("world", (1.0, 1.06), (8000, 0), "water", CYA, "", "", [])}
LAB = "WATER LEVEL"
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


import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

CACHE = {}


def grid(name):
    """Depth in metres (-1 = land), and light from the top left on the sea floor."""
    if name not in CACHE:
        a = np.asarray(Image.open(HERE / (name + ".png"))).astype(np.float32)
        rng = np.random.default_rng(7)
        n = sum(np.asarray(Image.fromarray(rng.random((2200 // q + 2, 1240 // q + 2), np.float32)).resize((1240, 2200), Image.BICUBIC)) * w for q, w in ((90, .5), (36, .3), (14, .2), (5, .12)))
        z = np.where(a < 1, 0, (np.maximum(a - 1, 0) / 254) ** 2 * 11000)
        zz = z + (n - .56) * np.minimum(z, 1500) * .9
        gy, gx = np.gradient(zz)
        CACHE[name] = (a < 1, zz, np.clip(1 + (gx + gy) / 130, .62, 1.32), z)
    return CACHE[name]


def sea_map(name, lev, x):
    land_, zz, li, z = grid(name)
    zz = np.maximum(zz, 1)
    wet = np.clip((zz - lev) / (10 + lev * .004) , 0, 1)[..., None]
    dp = np.clip((zz - lev) / 5000, 0, 1)[..., None] ** .55
    water = np.array([70, 190, 225]) * (1 - dp) + np.array([8, 48, 110]) * dp
    k = np.clip(zz / 5500, 0, 1)[..., None]
    bed = np.array([232, 200, 140]) * (1 - k) + np.array([120, 74, 58]) * k
    bed = bed * li[..., None]
    c = bed * (1 - wet) + water * (.9 + .1 * li[..., None]) * wet
    shore = np.exp(-((zz - lev) / (14 + lev * .012)) ** 2)[..., None] * (lev > 1)
    c = c + shore * np.array([70, 80, 70])
    c = np.where(land_[..., None], np.array([150, 205, 110]) * 1.0, c)
    e = land_ ^ np.roll(land_, 2, 0) | land_ ^ np.roll(land_, 2, 1)
    c = np.where(e[..., None], np.array([70, 110, 50]), c)
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


def level(shot, t, ctx):
    a, b = SHOT[shot.id][2]
    lt = max(word_t(shot, ctx) - shot.start, .7)
    if shot.id == 6:
        return a * (1 - ease(t / max(shot.dur - .4, .8)))
    return a + (b - a) * ease(t / (lt + .15))


def draw_under(d, k, shot, t, T, ctx):
    name, (z0, z1), _, _, col, _, _, pins = SHOT[shot.id]
    z = z0 + (z1 - z0) * ease(t / shot.dur)
    lay = d._d._image
    W_, H_ = lay.size
    m = sea_map(name, level(shot, t, ctx), t)
    box = (620 - 540 / z, 1000 - 860 / z, 620 + 540 / z, 1000 + 1060 / z)
    lay.paste(m.resize((W_, H_), Image.BICUBIC, box=box).convert("RGBA"), (0, 0))
    lt = word_t(shot, ctx)
    for i, (nm, x, y, cc) in enumerate(pins):
        q = ease((T - (shot.start + .15 if shot.id in (4, 5) else lt) - .12 * i) / .25)
        if q > .05:
            pin(d, 540 + x * z, 860 + y * z, nm, cc, q)
    if shot.id == 2 and T > lt:                      # footsteps over the dry strait
        u = min((T - lt) / max(shot.end - lt - .2, .5), 1)
        for i in range(int(12 * u) + 1):
            x, y = 540 + (-60 + 14 * i) * z, 860 + (-85 + (9 if i % 2 else -9) + 2 * i) * z
            d.ellipse([x - 8, y - 5, x + 8, y + 5], fill=(60, 20, 16, 255))
    if shot.id == 4 and T > lt - .1:                 # the wreck
        q = ease((T - lt + .1) / .25)
        x, y = 540 + 44 * z, 860 + 36 * z
        r = 120 + 14 * math.sin(t * 7)
        d.ellipse([x - r, y - r, x + r, y + r], outline=RED + (255,), width=9)
        for a, b in (((-82, -6), (-10, 26)), ((16, -2), (84, 22))):
            d.polygon([(x + a[0] * q, y + a[1]), (x + b[0] * q, y + a[1] + 4), (x + (b[0] - 10) * q, y + b[1]), (x + (a[0] + 12) * q, y + b[1])], fill=(40, 26, 30, 255))
        for i in (-62, -34, 30):
            d.rectangle([x + i * q, y - 34, x + (i + 13) * q, y - 6], fill=(214, 120, 40, 255))
        pin(d, x, y + 76, "TITANIC", RED, q)
    if shot.id == 5 and T > lt:
        pin(d, 540 - 60 * z, 860 + 205 * z, "MARIANA TRENCH", CYA, ease((T - lt) / .25))
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col)


def hud(k, shot, t, T, ctx):
    if shot.id == 6:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT YES OR NO", size=112)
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
    "title": 'What If All the Oceans Drained? 🌊🕳️',
    "description": 'First Britain joins Europe and Russia joins Alaska. Then the longest mountain chain on Earth rises out of the sea, and the Titanic lies in the sun. The last water is in the Mariana Trench.\n\nShould we put the water back? Tell me in the comments.\n\nReal sea depths, made smoother between the depth lines.\n\nMap data: Natural Earth.\n\n#maps #geography #ocean #titanic #shorts',
    "tags": ['maps', 'geography', 'oceans drained', 'what if the oceans drained', 'mariana trench', 'titanic depth', 'mid ocean ridge', 'bering land bridge', 'doggerland'],
    "pinned": 'Should we put the water back? 👇',
}
