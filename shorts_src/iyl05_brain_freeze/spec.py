"""Inside You Lab #5 - brain freeze. Checked: something very cold on the palate makes its blood vessels narrow, then widen fast; the trigeminal nerve reports the pain
and the brain places it in the forehead (referred pain). Harmless, normally gone in seconds to a few minutes; warming the palate with the tongue may help."""
SLUG = "inside-you-lab-005-brain-freeze"
NUM = 5
OPENING_TEMPLATE = "ice-cream-3d"
TITLE = ("INSIDE YOU WHEN YOU", "GET BRAIN FREEZE")
TITLE_SIZE = 112
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="Brain freeze isn't in your brain. It starts on the roof of your mouth.", shots=[1]),
    dict(text="The cold makes blood vessels squeeze tight. Then they burst wide open.", shots=[2]),
    dict(text="A nerve screams pain. But your brain mixes up the place.", shots=[3]),
    dict(text="So your forehead hurts, and nothing is wrong there!", shots=[4]),
    dict(text="Push your warm tongue up, and it fades. Then you take another bite.", shots=[5]),
]
KEYS = ["brain", "freeze", "roof", "mouth", "cold", "squeeze", "tight", "wide", "open", "nerve", "pain", "place", "forehead", "nothing", "tongue", "fades", "bite"]
PUNCH = ["roof", "squeeze", "open", "pain", "forehead"]
YEL, RED, GRN, CYA, WHITE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (110, 225, 255), (255, 255, 255)
INFO = {2: ("VESSELS IN YOUR MOUTH", "FREEZING", "SQUEEZED BY THE COLD", CYA), 3: ("YOUR BRAIN SAYS", "WRONG PLACE", "THE PAIN IS FROM YOUR MOUTH", RED),
        4: ("WHAT YOU FEEL", "FOREHEAD", "NOTHING IS WRONG HERE", YEL), 5: ("NEW ONE EVERY DAY", "SUBSCRIBE", "PRESS YOUR TONGUE UP", CYA)}


def params(k, shot, ctx):
    word = {1: ["roof"], 2: ["squeeze", "open"], 3: ["pain"], 4: ["forehead"]}.get(shot.id, [])
    return [ctx.w(w) - shot.start for w in word], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO:
        return None
    a, b, c, col = INFO[shot.id]
    if shot.id == 2 and T > ctx.w("open") - .1:
        a, b, c, col = "THEN THE BLOOD RUSHES IN", "WIDE OPEN", "THAT'S THE PAIN", RED
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=112 if len(b) > 9 else 130)


def fx(ctx):
    return {"shake": [(ctx.w("open"), 1.0), (ctx.w("pain"), .8), (ctx.w("forehead"), .6)], "flash": [(ctx.w("open"), .25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", 0.05), ("shimmer", ctx.w("roof")), ("powerdown", ctx.w("squeeze")), ("boom", ctx.w("open"), 1.0, 44), ("riser", ctx.w("pain"), .5), ("boom", ctx.w("pain"), .8, 50),
            ("heart", sh[4].start, sh[5].start, .6), ("whoosh", sh[4].start), ("shimmer", ctx.w("fades"))]


UPLOAD = {
    "title": "Inside You When You Get Brain Freeze 🍦🥶",
    "description": ("Why does ice cream hurt your forehead? See it from the inside.\n\n"
                    "Cold on the roof of your mouth makes the blood vessels squeeze, then open fast. A nerve reports the pain, and your brain feels it in the wrong place.\n\n"
                    "3D illustrations, simplified for a short video. Not medical advice.\n\n"
                    "#humanbody #anatomy #brainfreeze #icecream #shorts"),
    "tags": ["human body", "inside your body", "brain freeze", "why do you get brain freeze", "ice cream headache", "nerve", "brain", "3d anatomy", "inside you lab"],
    "pinned": "What gave you your worst brain freeze? 👇",
}
