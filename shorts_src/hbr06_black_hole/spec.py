"""How Big Really #6 - black hole sizes (width of the event horizon, non-spinning). Checked: Earth's mass 17.7 mm (a US quarter is 24.3 mm); Sun's mass 5.9 km;
Sagittarius A* 4.15-4.3M Suns = about 25M km = 17-18 Sun widths; M87* 6.5 billion Suns = 38 billion km, Neptune's orbit is 9.0 billion km across; a 70 kg person 2e-25 m, an atom 1e-10 m."""
SLUG = "how-big-really-006-black-hole"
NUM = 6
OPENING_TEMPLATE = "earth-crushed-to-coin"
TITLE = ("HOW BIG IS A", "BLACK HOLE REALLY?")
TITLE_SIZE = 116
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="Crush Earth into a black hole, and it's smaller than a coin.", shots=[1]),
    dict(text="Crush the Sun? The hole is only as wide as a small city.", shots=[2]),
    dict(text="The one in the middle of our galaxy? 17 Suns wide.", shots=[3]),
    dict(text="But this monster would swallow our whole solar system.", shots=[4]),
    dict(text="And you? You'd be smaller than an atom.", shots=[5]),
]
KEYS = ["crush", "earth", "black", "hole", "smaller", "coin", "sun", "city", "galaxy", "17", "suns", "monster", "swallow", "solar", "system", "you'd", "atom"]
PUNCH = ["coin", "city", "17", "swallow", "atom"]
CYA, YEL, GRN, ORA, WHITE = (110, 225, 255), (255, 212, 0), (198, 255, 61), (255, 150, 60), (255, 255, 255)
INFO = {2: ("THE SUN AS A BLACK HOLE", "6 KM", "SHOWN OVER A CITY", ORA), 3: ("SAGITTARIUS A*", "17 SUNS", "25 MILLION KM WIDE", YEL),
        4: ("M87*", "38 BILLION KM", "THE RINGS ARE THE PLANETS' ORBITS", ORA), 5: ("YOU AS A BLACK HOLE", "INVISIBLE", "SUBSCRIBE FOR MORE", CYA)}
TAIL = 0.9


def params(k, shot, ctx):
    at = {1: ctx.w("coin") - .55, 2: ctx.w("wide") - .4, 5: ctx.w("atom") - .6}.get(shot.id, shot.start)
    return [at - shot.start], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id == 5 and T < ctx.w("atom") - .4):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=104 if len(b) > 9 else 130)


def fx(ctx):
    return {"shake": [(ctx.w("coin"), .8), (ctx.w("swallow"), 1.0)], "flash": [(ctx.w("atom"), .2)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("powerdown", .3), ("boom", ctx.w("coin"), .8, 46), ("whoosh", sh[2].start), ("subdrop", ctx.w("city")), ("boom", ctx.w("17"), .8, 44), ("riser", ctx.w("swallow"), .7),
            ("boom", ctx.w("swallow"), 1.0, 38), ("subdrop", ctx.w("swallow") + .1), ("whoosh", ctx.w("atom") - .5), ("shimmer", ctx.w("atom"))]


UPLOAD = {
    "title": "How Big Is a Black Hole REALLY? 🕳️😨",
    "description": ("From smaller than a coin to bigger than the whole solar system. And what if YOU were a black hole?\n\n"
                    "Sizes are the width of the event horizon for the same mass, without spin. M87* is about 38 billion km wide, over four times the width of Neptune's orbit. Simulated pictures.\n\n"
                    "#blackhole #space #solarsystem #science #shorts"),
    "tags": ["black hole", "how big is a black hole", "black hole size comparison", "m87", "sagittarius a", "earth as a black hole", "solar system", "space facts", "size comparison"],
    "pinned": "Which one scared you the most? 👇",
}
