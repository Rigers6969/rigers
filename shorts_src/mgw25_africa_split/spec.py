"""Maps Gone Wrong #25 - the East African Rift. Checked: the Somali plate moves away at about 6 to 7 mm a year, slower than nails grow (about 40 mm a year); in September 2005 a 60 km crack (Dabbahu, Ethiopia) opened up to 8 m wide in days; a new ocean needs several million years. The split line follows the eastern branch, simplified."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, land, plate, poly, size

SLUG = "maps-gone-wrong-025-africa-split"
NUM = 25
OPENING_TEMPLATE = "africa-tears-apart"
TITLE = ('WHAT IF AFRICA', 'SPLIT IN TWO?')
TITLE_SIZE = 124
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if Africa split in two? It's already happening!", shots=[1]),
    dict(text='In 2005, a crack 60 kilometers long opened in Ethiopia, in just a few days.', shots=[2]),
    dict(text='One day the sea pours in, and East Africa becomes an island.', shots=[3]),
    dict(text='Ethiopia has no beach today. Then it gets two!', shots=[4]),
    dict(text="But don't pack yet. It moves slower than your nails grow. Which side would you pick?", shots=[5]),
]
KEYS = ['africa', 'split', 'two', 'already', 'happening', '2005', 'crack', '60', 'kilometers', 'opened', 'ethiopia', 'days', 'sea', 'pours', 'east', 'island', 'no', 'beach', 'today', 'gets', 'pack', 'slower', 'nails', 'grow', 'side', 'pick']
PUNCH = ['split', 'crack', 'island', 'beach']
# shot: centre km, zoom from-to, gap km at the start and end, word, colour, value, small line
SHOT = {1: ((700, 200), (.118, .128), (0, 1500), "split", RED, "SPLIT IN TWO", "AFRICA IS TEARING APART"),
        2: ((1700, -900), (.26, .36), (0, 60), "crack", ORA, "60 KM CRACK", "ETHIOPIA, 2005"),
        3: ((1200, 500), (.118, .128), (60, 1700), "island", CYA, "NEW ISLAND", "IN MILLIONS OF YEARS"),
        4: ((2000, -500), (.21, .25), (1100, 1300), "beach", YEL, "ETHIOPIA", "A COAST ON BOTH SIDES"),
        5: ((900, 200), (.108, .104), (1700, 1900), "slower", CYA, "", "")}
LAB = "THE EAST AFRICAN RIFT"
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
    (cx, cy), (s0, s1), (g0, g1), _, col, _, _ = SHOT[shot.id]
    s = s0 + (s1 - s0) * ease(t / shot.dur)
    lt = word_t(shot, ctx)
    u = ease((T - lt + .1) / (.9 if shot.id < 3 else 1.3)) if shot.id != 3 else ease((t - .4) / max(lt - shot.start, .8))
    g = g0 + (g1 - g0) * u
    f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
    h = lambda x, y: f(x + g * .92, y + g * .22)
    land(d, M["other"], f)
    eth = shot.id == 4 and T > lt - .3
    W_, E_ = (255, 214, 140), (126, 214, 150)
    for rings, fn, c in ((M["west"], f, W_), (M["east"], h, E_)):
        for _, r in rings:
            poly(d, r, fn, tuple(int(q * .5) for q in c) + (255,), dy=12)
        for nm, r in rings:
            hi = eth and nm == "Ethiopia"
            poly(d, r, fn, ((255, 120, 60) if hi else c) + (255,), outline=(WHITE if hi else tuple(int(q * .72) for q in c)) + (255,), width=6 if hi else 2)
    if g < 220:                                      # the crack itself: dark and glowing
        import random
        rr = random.Random(5)
        q = ease((T - lt + .5) / .8) if shot.id < 3 else 1
        pts = []
        C = M["crack"]
        for a, b in zip(C, C[1:]):
            for j in range(5):
                v = j / 5
                pts.append((a[0] + (b[0] - a[0]) * v + rr.uniform(-34, 34), a[1] + (b[1] - a[1]) * v + rr.uniform(-20, 20)))
        pts = [f(*p) for p in pts[:max(2, int(len(pts) * q))]]
        for w, c in ((30, (255, 90, 20, 90)), (18, (255, 170, 60, 255)), (9, (60, 14, 6, 255))):
            d.line(pts, fill=c, width=int(w * (1.6 if shot.id == 2 else 1)), joint="curve")
    if shot.id == 2 and T > lt:
        x, y = f(2008, -1192)
        rr = 60 + 30 * math.sin(t * 6)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=RED + (255,), width=10)
        pin(d, x - 260, y + 130, "HERE", RED, ease((T - lt) / .3))
    if shot.id in (3, 5) and u > .8:
        pin(d, *h(2300, 300), "EAST AFRICA", GRN, ease((u - .8) / .2))
        pin(d, *f(-300, 300), "AFRICA", ORA, ease((u - .8) / .2))
    if shot.id == 4 and T > lt:
        pin(d, *h(2000, -650), "BEACH!", CYA, ease((T - lt) / .3))
        pin(d, *f(1250, -500), "BEACH!", CYA, ease((T - lt - .25) / .3))
    if hud(k, shot, t, T, ctx) and k:
        plate(d, col)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="LEFT SIDE OR RIGHT SIDE?", size=112)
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
    "title": 'What If Africa Split in Two? 🌍💥',
    "description": 'Africa is slowly tearing apart along the East African Rift. In 2005 a crack 60 km long opened in Ethiopia in a few days. In millions of years the sea could pour in and turn East Africa into an island.\n\nWhich side would you pick? Tell me in the comments.\n\nThe split line and the new island are simplified: nobody knows the exact shape.\n\nTrue size on an equal-area map. Map data: Natural Earth.\n\n#maps #geography #africa #earth #shorts',
    "tags": ['maps', 'geography', 'africa splitting', 'east african rift', 'new ocean', 'ethiopia crack', 'plate tectonics', 'map facts', 'future map'],
    "pinned": 'Left side or right side? 👇',
}
