"""Maps Gone Wrong #22 - straight through the Earth, part 2 (antipodes). Computed from Natural Earth: a corner of Botswana is exactly opposite Hawaii's Big Island; about 40% of Peru is opposite land, mostly Cambodia and Vietnam; the Indonesian side of Borneo is opposite the Amazon in Brazil and Colombia; all of Australia is opposite the Atlantic."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, plate, poly, size

SLUG = "maps-gone-wrong-022-dig-2"
NUM = 22
OPENING_TEMPLATE = "dig-africa-to-hawaii"
TITLE = ('WHAT IF YOU DUG', 'DOWN FROM AFRICA?')
TITLE_SIZE = 116
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='Dig straight down in Botswana, and you come out in Hawaii!', shots=[1]),
    dict(text='From Peru? Good morning, Cambodia.', shots=[2]),
    dict(text='Dig in Borneo, and you go from one jungle to another. The Amazon!', shots=[3]),
    dict(text="But never dig from Australia. You'd come out in the middle of the Atlantic.", shots=[4]),
    dict(text='So where should we dig next?', shots=[5]),
]
KEYS = ['dig', 'straight', 'botswana', 'hawaii', 'peru', 'morning', 'cambodia', 'borneo', 'jungle', 'amazon', 'never', 'australia', 'middle', 'atlantic', 'where', 'next']
PUNCH = ['hawaii', 'cambodia', 'amazon', 'atlantic']
import math  # noqa: E402

from maps import country, land  # noqa: E402

# shot: piece, zoom on this side, zoom on the other side, word when we come out, colour, name here, name there
SHOT = {1: ("botswana", .30, 1.25, "hawaii", ORA, "BOTSWANA", "HAWAII"), 2: ("peru", .22, .22, "cambodia", RED, "PERU", "CAMBODIA"),
        3: ("indonesia", .145, .145, "amazon", GRN, "BORNEO", "THE AMAZON"), 4: ("australia", .15, .13, "atlantic", CYA, "AUSTRALIA", "THE ATLANTIC")}
C = (540, 850)


def params(k, shot, ctx):
    return [], []


def out_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][3]) - .05, shot.start + .7)


def hole(d, x, y, r, t):
    if r < 2:
        return
    d.ellipse([x - r * 1.16, y - r * 1.16 + 5, x + r * 1.16, y + r * 1.16 + 5], fill=(110, 70, 40, 255))
    for i in range(9):                              # rock rings going down
        q = r * (1 - ((i + (t * 5) % 1) / 9) ** .8)
        c = max(0, 1 - i / 7)
        d.ellipse([x - q, y - q, x + q, y + q], fill=(int(150 * c + 10), int(80 * c + 6), int(36 * c + 8), 255))


def draw_under(d, k, shot, t, T, ctx):
    if shot.id == 5:
        # Earth cut open, a tunnel right through
        x, y, R = 540, 830, 300
        for r, c in ((300, (52, 140, 90)), (288, (120, 76, 46)), (262, (190, 84, 40)), (170, (240, 140, 40)), (85, (255, 226, 130))):
            d.ellipse([x - r, y - r, x + r, y + r], fill=c + (255,))
        a = -.9 + .5 * math.sin(t * .9)
        c, s = math.cos(a), math.sin(a)
        d.line([(x - c * 310, y - s * 310), (x + c * 310, y + s * 310)], fill=INK + (255,), width=54)
        for i in range(6):
            q = ((t * .45 + i / 6) % 1) * 2 - 1
            px, py = x + c * 300 * q, y + s * 300 * q
            d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=YEL + (255,))
    else:
        pc, s0, s1, _, col, _, _ = SHOT[shot.id]
        o, lt = M[pc], out_t(shot, ctx) - shot.start
        a = t < lt - .18
        dive = ease((t - lt + .75) / .57) if a else 1 - ease((t - lt + .18) / .45)
        z = (s0 if a else s1) * (1 + 5.0 * dive ** 3) * (1 + .05 * t / shot.dur)
        f = lambda px, py: (C[0] + px * z, C[1] + py * z)
        land(d, o["a" if a else "b"], f)
        if a:
            country(d, o["ring"], f, col)
            hole(d, *C, 14 + 34 * ease((t - .1) / .4) + 900 * dive ** 3, t)
        else:
            for r in o["hole"]:                     # the same country, mirrored through the Earth
                pts = [f(*q) for q in r]
                d.polygon(pts, fill=col + (120,))
                d.line(pts + pts[:2], fill=WHITE + (255,), width=5, joint="curve")
            if shot.id == 1:                        # the islands on top, so Hawaii is easy to see
                land(d, o['b'], f)
            hole(d, *C, (15 if shot.id == 1 else 30) + 1100 * dive ** 2, -t)
    if hud(k, shot, t, T, ctx) and k:
        plate(d, SHOT[shot.id][4] if shot.id in SHOT else YEL)


def hud(k, shot, t, T, ctx):
    if shot.id == 5:
        return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub="COMMENT WHERE TO DIG", size=112)
    if shot.id not in SHOT or T < out_t(shot, ctx):
        return None
    _, _, _, _, _, a, b = SHOT[shot.id]
    return dict(label="FROM " + a + " TO", value=b, color=YEL, vcolor=WHITE, sub="STRAIGHT THROUGH EARTH", size=size(b))


def fx(ctx):
    L = [out_t(s, ctx) for s in ctx.shots if s.id in SHOT]
    return {"shake": [(a, 1.0) for a in L], "flash": [(a - .15, .2) for a in L]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id in SHOT:
            a = out_t(s, ctx)
            ev += [("whoosh", max(a - .7, 0)), ("subdrop", max(a - .5, 0)), ("boom", a, .9, 46)]
    return ev + [("shimmer", ctx.w("next"))]



UPLOAD = {
    "title": 'What If You Dug Straight Down From Africa? 🕳️🌺',
    "description": 'Botswana comes out in Hawaii, Peru in Cambodia, Borneo in the Amazon jungle and Australia in the middle of the Atlantic.\n\nWhere should we dig next? Tell me in the comments.\n\nThe coloured shape is the country, mirrored through the middle of the Earth. Only a corner of Botswana and parts of Peru and Borneo are opposite land.\n\nTrue size on an equal-area map. Map data: Natural Earth.\n\n#maps #geography #earth #hawaii #shorts',
    "tags": ['maps', 'geography', 'antipodes', 'dig through the earth', 'botswana hawaii', 'peru cambodia', 'other side of the world', 'map facts', 'earth'],
    "pinned": 'Where should we dig next? 👇',
}
