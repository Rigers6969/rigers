"""Inside You Lab #7 - goosebumps. Checked: adrenaline and nerves make the arrector pili, a tiny muscle on each hair follicle, contract; the hair stands up and the skin lifts.
In furry animals this traps warm air and makes them look bigger; in people it does almost nothing. Music, awe, cold and fear can all set it off."""
SLUG = "inside-you-lab-007-goosebumps"
NUM = 7
OPENING_TEMPLATE = "skin-macro-3d"
TITLE = ("INSIDE YOU WHEN YOU", "GET GOOSEBUMPS")
TITLE_SIZE = 116
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Goosebumps! Your skin just did something from the ancient past.", shots=[1]),
    dict(text="Every hair has a tiny muscle. It pulls, and the hair stands up.", shots=[2]),
    dict(text="One scare, one song, and it runs down your whole body.", shots=[3]),
    dict(text="Animals do it to look bigger. See?", shots=[4]),
    dict(text="But you lost the fur, so now it does almost nothing.", shots=[5]),
]
KEYS = ["goosebumps", "skin", "ancient", "past", "hair", "tiny", "muscle", "pulls", "stands", "scare", "song", "whole", "body", "animals", "bigger", "fur", "nothing"]
PUNCH = ["goosebumps", "pulls", "runs", "bigger"]
YEL, RED, GRN, CYA, WHITE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (110, 225, 255), (255, 255, 255)
INFO = {2: ("ON EVERY HAIR", "TINY MUSCLE", "IT PULLS THE HAIR UP", RED), 3: ("ADRENALINE", "GOOSEBUMPS", "FEAR, COLD OR A GOOD SONG", YEL),
        4: ("IT SCARES ENEMIES", "BIG FUR", "AND IT KEEPS THEM WARM", GRN), 5: ("LEFT OVER FROM OUR PAST", "NO FUR LEFT", "SUBSCRIBE, NEW ONE EVERY DAY", CYA)}


def params(k, shot, ctx):
    word = {1: "goosebumps", 2: "pulls", 4: "bigger", 5: "nothing"}.get(shot.id)
    return [ctx.w(word) - shot.start if word else 0], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id == 4 and T < ctx.w("bigger") - .1):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=106 if len(b) > 10 else 130)


def fx(ctx):
    return {"shake": [(ctx.w("pulls"), .8), (ctx.w("bigger"), .9)], "flash": [(ctx.w("bigger"), .15)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", .05), ("shimmer", ctx.w("goosebumps") + .1), ("riser", ctx.w("pulls"), .5), ("boom", ctx.w("pulls"), .8, 50), ("whoosh", sh[3].start + .1), ("heart", sh[3].start, sh[4].start, .6), ("boom", ctx.w("bigger"), .9, 46), ("whoosh", sh[5].start), ("powerdown", ctx.w("nothing"))]


UPLOAD = {
    "title": "Inside You When You Get Goosebumps 😳🪶",
    "description": ("Why does your skin do that when you are cold, scared or hear a great song? See it from the inside.\n\n"
                    "Each hair has a tiny muscle. It pulls, the hair stands up and the skin lifts into a bump. It helps furry animals look bigger and stay warm, but for us it does almost nothing.\n\n"
                    "3D illustrations, simplified for a short video. Not medical advice.\n\n"
                    "#humanbody #anatomy #goosebumps #skin #shorts"),
    "tags": ["human body", "inside your body", "goosebumps", "why do we get goosebumps", "skin", "hair", "adrenaline", "3d anatomy", "inside you lab"],
    "pinned": "Which song gives you goosebumps? 👇",
}
