"""Maps Gone Wrong #2 - things from space set down on the map at true size (equal-area maps, Natural Earth outlines).
Checked: Moon 3,474 km wide, Los Angeles-Pittsburgh about 3,440 km. Pluto 2,377 km, Australia about 4,000 km wide. Olympus Mons about 600 km wide,
Ireland about 480 km long. The dinosaur asteroid was roughly 10 km wide and hit Mexico's Yucatan coast."""
import json
import math
import random
from pathlib import Path

SLUG = "maps-gone-wrong-002-moon-lands"
NUM = 2
TITLE = ("WHAT IF THE MOON", "LANDED ON AMERICA?")
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="What if the Moon landed on America? It would reach from Los Angeles to Pittsburgh.", shots=[1]),
    dict(text="Pluto is so small, it fits inside Australia.", shots=[2]),
    dict(text="The biggest volcano on Mars would swallow all of Ireland.", shots=[3]),
    dict(text="And the asteroid that killed the dinosaurs? This tiny dot.", shots=[4]),
    dict(text="What should land next?", shots=[5]),
]
KEYS = ["moon", "america", "angeles", "pittsburgh", "pluto", "australia", "volcano", "mars", "ireland", "asteroid", "dinosaurs", "dot", "next"]
PUNCH = ["landed", "pluto", "swallow", "dot"]
WHITE, YEL = (255, 255, 255), (255, 201, 40)
LAND, EDGE, SIDE, INK = (255, 241, 204), (201, 176, 120), (128, 98, 62), (10, 37, 64)
M = json.loads((Path(__file__).resolve().parent / "map.json").read_text())["base"]
# shot: map, view centre km (start, end), px per km (start, end), landing spot, diameter km, kind, word it lands on, name, size line
SHOT = {1: ("us", ((-560, 100), (-560, 0)), (.190, .215), (-682, -116), 3474, "moon", "landed", "THE MOON", "3,474 KM WIDE"),
        2: ("au", ((0, 0), (0, 0)), (.195, .215), (-40, -40), 2377, "pluto", "pluto", "PLUTO", "2,377 KM WIDE"),
        3: ("eu", ((-1250, -600), (-1330, -720)), (.42, .72), (-1429, -810), 600, "mars", "swallow", "OLYMPUS MONS", "600 KM WIDE"),
        4: ("us", ((262, 1500), (262, 1800)), (.16, 2.3), (262, 1836), 10, "rock", "dot", "DINOSAUR ASTEROID", "ABOUT 10 KM WIDE")}
LOOK = {"moon": ((206, 208, 214), (150, 153, 163), (232, 234, 238)), "pluto": ((226, 196, 160), (170, 118, 82), (250, 236, 214)),
        "mars": ((214, 104, 58), (150, 62, 34), (240, 150, 96)), "rock": ((120, 98, 88), (70, 54, 48), (168, 142, 126))}


def params(k, shot, ctx):
    return [], []


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def land_t(shot, ctx):
    return max(ctx.w(SHOT[shot.id][6]) + 0.05, shot.start + 0.42)


def ball(d, kind, x, y, r):
    base, dark, light = LOOK[kind]
    d.ellipse([x - r, y - r, x + r, y + r], fill=dark + (255,))
    for i in range(44):                                  # soft light from the upper left
        u = i / 43
        c = tuple(int(a + (b - a) * min(1, u * 1.5)) if u < .66 else int(b + (e - b) * (u - .66) / .34) for a, b, e in zip(dark, base, light))
        rr = r * (1 - .80 * u)
        ox = -(r - rr) * .50
        d.ellipse([x + ox - rr, y + ox - rr, x + ox + rr, y + ox + rr], fill=c + (255,)) if u else None
    rnd = random.Random(kind)
    if kind == "mars":                                   # a shield volcano from above: slope rings and the crater on top
        for q, c in ((.86, dark), (.62, light), (.40, dark)):
            d.ellipse([x - r * q, y - r * q, x + r * q, y + r * q], outline=tuple((a + b) // 2 for a, b in zip(c, base)) + (255,), width=max(2, int(r * .018)))
        for a in range(40):
            t = a / 40 * 6.283 + rnd.random() * .12
            q0, q1 = .22 + .1 * rnd.random(), .7 + .25 * rnd.random()
            d.line([(x + r * q0 * math.cos(t), y + r * q0 * math.sin(t)), (x + r * q1 * math.cos(t + .08), y + r * q1 * math.sin(t + .08))], fill=tuple((a + b) // 2 for a, b in zip(dark, base)) + (255,), width=max(1, int(r * .014)))
        for cx, cy, q in ((0, 0, .17), (.08, -.05, .09), (-.07, .06, .08)):
            d.ellipse([x + r * (cx - q), y + r * (cy - q), x + r * (cx + q), y + r * (cy + q)], fill=(88, 34, 20, 255), outline=light + (255,), width=max(2, int(r * .012)))
        return
    if kind == "pluto":                                  # the pale heart
        for cx, cy, q in ((.02, .10, .27), (.34, .06, .24), (.17, .30, .27)):
            d.ellipse([x + r * (cx - q), y + r * (cy - q), x + r * (cx + q), y + r * (cy + q)], fill=(252, 242, 226, 255))
        for cx, cy, q in ((-.55, .20, .20), (-.40, .34, .20), (-.68, .02, .12), (-.2, .62, .13)):
            d.ellipse([x + r * (cx - q), y + r * (cy - q * .7), x + r * (cx + q), y + r * (cy + q * .7)], fill=(150, 98, 72, 255))
    if kind == "moon":                                   # the dark seas
        for cx, cy, q in ((-.36, -.32, .27), (.02, -.36, .17), (.20, -.12, .20), (.42, .02, .15), (-.52, .02, .24), (-.22, .22, .17), (.62, -.32, .11), (.40, .26, .12)):
            d.ellipse([x + r * (cx - q), y + r * (cy - q * .86), x + r * (cx + q), y + r * (cy + q * .86)], fill=(152, 156, 167, 255))
    for _ in range(22 if kind == "moon" else 9):
        a, m, q = rnd.random() * 6.283, .86 * rnd.random() ** .5, .018 + .055 * rnd.random() ** 2
        cx, cy = m * math.cos(a), m * math.sin(a)
        d.ellipse([x + r * (cx - q), y + r * (cy - q), x + r * (cx + q), y + r * (cy + q)], fill=tuple((a * 2 + b) // 3 for a, b in zip(dark, base)) + (255,))
        d.arc([x + r * (cx - q), y + r * (cy - q), x + r * (cx + q), y + r * (cy + q)], 20, 160, fill=light + (255,), width=max(1, int(r * .012)))


def draw_under(d, k, shot, t, T, ctx):
    if shot.id == 5:
        return finale(d, t)
    board(d, shot, t, ctx)
    if k and hud(k, shot, t, T, ctx):                    # dark plate, so the name reads on a pale map
        d.rounded_rectangle([170, 140, 910, 530], 36, fill=INK + (228,), outline=LOOK[SHOT[shot.id][5]][2] + (255,), width=5)


def pin(d, p, name, a):
    x, y = p
    A = int(255 * a)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 59, 48, A), outline=(255, 255, 255, A), width=4)
    from engine import FONT_CAP, font
    d.text((x, y + 40), name, font=font(FONT_CAP, 34), fill=(255, 255, 255, A), anchor="mm", stroke_width=6, stroke_fill=(10, 37, 64, A))


def board(d, shot, t, ctx):
    name, (c0, c1), (s0, s1), (lx, ly), dia, kind, _, _, _ = SHOT[shot.id]
    lt = land_t(shot, ctx) - shot.start
    u = ease(t / shot.dur) if kind != "rock" else ease((t - .3) / max(lt - .1, .5))
    s = s0 * (s1 / s0) ** u
    cx, cy = c0[0] + (c1[0] - c0[0]) * u, c0[1] + (c1[1] - c0[1]) * u
    f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
    span = 1500 / s
    vis = []
    for _, r in M[name]:
        xs, ys = [q[0] for q in r], [q[1] for q in r]
        if min(xs) < cx + span and max(xs) > cx - span and min(ys) < cy + span and max(ys) > cy - span:
            vis.append([f(*q) for q in r])
    for r in vis:
        d.polygon([(x, y + 9) for x, y in r], fill=SIDE + (255,))
    for r in vis:
        d.polygon(r, fill=LAND + (255,))
        d.line(r + r[:2], fill=EDGE + (255,), width=2, joint="curve")
    x, y = f(lx, ly)
    if kind == "rock":
        a = ease((t - lt + .5) / .35)
        if a > 0:
            r = dia * s / 2
            pin_r = 90 + 14 * math.sin(t * 7)
            if t < lt:                                   # the fireball comes in from the upper right
                q = (t - lt + .5) / .5
                x0, y0 = x + 620 * (1 - q), y - 900 * (1 - q)
                for i in range(12):
                    d.ellipse([x0 + i * 26 - 34 + i * 2, y0 - i * 38 - 34 + i * 2, x0 + i * 26 + 34 - i * 2, y0 - i * 38 + 34 - i * 2], fill=(255, max(60, 210 - i * 15), 40, 230 - i * 18))
            else:
                ball(d, "rock", x, y, r)
                d.ellipse([x - pin_r, y - pin_r, x + pin_r, y + pin_r], outline=(255, 59, 48, 255), width=9)
        return ring(d, x, y, t - lt)
    v = min(max((t - lt + .42) / .42, 0), 1)
    if v <= 0:
        return
    h = 1 - v * v
    r = dia / 2 * s * (1 + 1.3 * h)
    sh = dia / 2 * s * (1 + .25 * h)
    d.ellipse([x - sh + 18 + 50 * h, y - sh + 30 + 60 * h, x + sh + 18 + 50 * h, y + sh + 30 + 60 * h], fill=INK + (int(125 - 70 * h),))
    ring(d, x, y, t - lt)
    ball(d, kind, x, y - 620 * h, r)
    if kind == "moon" and t > lt:
        for word, km, nm in (("angeles", (-2376, 106), "LOS ANGELES"), ("pittsburgh", (1012, -338), "PITTSBURGH")):
            a = ease((t + shot.start - ctx.w(word)) / .2)
            if a > 0:
                pin(d, f(*km), nm, a)


def ring(d, x, y, dt):
    if 0 <= dt < 0.7:
        q = dt / 0.7
        rr = 120 + 700 * (1 - (1 - q) ** 3)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, int(210 * (1 - q))), width=int(3 + 18 * (1 - q)))


def finale(d, t):
    for i, (kind, x, y, r) in enumerate((("moon", 330, 760, 215), ("pluto", 800, 690, 150), ("mars", 760, 1040, 125), ("rock", 330, 1090, 62))):
        u = ease((t - i * .08) / .3)
        if u > 0:
            yy = y + 16 * math.sin(t * 2.6 + i * 1.7) - 600 * (1 - u)
            d.ellipse([x - r + 14, yy - r + 26, x + r + 14, yy + r + 26], fill=INK + (110,))
            ball(d, kind, x, yy, r)


def hud(k, shot, t, T, ctx):
    if shot.id not in SHOT or T < land_t(shot, ctx) - .1:
        return None
    s = SHOT[shot.id]
    return dict(label="SHOWN AT REAL SIZE", value=s[7], color=YEL, vcolor=WHITE, sub=s[8], size=96 if len(s[7]) > 11 else 132)


def fx(ctx):
    L = [(land_t(s, ctx), s.id) for s in ctx.shots if s.id in SHOT]
    return {"shake": [(a, 1.1) for a, _ in L], "flash": [(a, .3 if i == 4 else .2) for a, i in L]}


def sound(ctx):
    ev = []
    for s in ctx.shots:
        if s.id in SHOT:
            a = land_t(s, ctx)
            ev += [("whoosh", max(a - .42, 0)), ("boom", a, 1.0, 44)]
    return ev + [("shimmer", ctx.w("next"))]


UPLOAD = {
    "title": "What If the Moon Landed on America? 🌕🇺🇸",
    "description": ("The Moon, Pluto, the biggest volcano on Mars and the asteroid that ended the dinosaurs, all set down on the map at their real size.\n\n"
                    "What should land next, and where? Tell me in the comments.\n\n"
                    "Drawn to scale on equal-area maps. The asteroid's size is an estimate. Map data: Natural Earth.\n\n"
                    "#maps #moon #space #geography #shorts"),
    "tags": ["maps", "moon size", "moon vs usa", "pluto size", "olympus mons", "dinosaur asteroid", "size comparison", "geography", "space facts"],
    "pinned": "What should land next, and where? 👇",
}
