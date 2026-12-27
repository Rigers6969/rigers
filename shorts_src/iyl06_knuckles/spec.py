"""Inside You Lab #6 - cracking a knuckle. Checked: pulling the joint drops the pressure in its fluid and a gas-filled cavity forms (MRI, Kawchuk 2015); it takes about 20 minutes
before the same joint cracks again. Studies found no link with arthritis; one doctor (Donald Unger) cracked only his left hand for over 60 years and found no difference."""
SLUG = "inside-you-lab-006-knuckles"
NUM = 6
OPENING_TEMPLATE = "finger-joint-3d"
TITLE = ("INSIDE YOU WHEN YOU", "CRACK YOUR KNUCKLES")
TITLE_SIZE = 106
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="Crack! That sound is not your bones.", shots=[1]),
    dict(text="You pull the joint, and gas in the fluid pops into a bubble.", shots=[2]),
    dict(text="That's why you can't crack the same one twice.", shots=[3]),
    dict(text="The gas needs 20 minutes to melt back in.", shots=[4]),
    dict(text="And does it give you arthritis? Studies say no.", shots=[5]),
]
KEYS = ["crack", "sound", "bones", "pull", "gas", "pops", "bubble", "same", "twice", "20", "minutes", "arthritis", "no"]
PUNCH = ["crack", "pops", "twice", "no"]
YEL, RED, GRN, CYA, WHITE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (110, 225, 255), (255, 255, 255)
INFO = {2: ("BETWEEN YOUR BONES", "GAS BUBBLE", "THE FLUID GETS STRETCHED", CYA), 3: ("TRY IT AGAIN", "NO CRACK", "THE BUBBLE IS ALREADY THERE", RED),
        4: ("READY AGAIN IN", "20 MINUTES", "THE GAS GOES BACK IN", GRN), 5: ("ARTHRITIS?", "NO LINK FOUND", "SUBSCRIBE, NEW ONE EVERY DAY", GRN)}


def params(k, shot, ctx):
    word = {1: "crack", 2: "pops"}.get(shot.id)
    return [ctx.w(word) - shot.start if word else 0], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id == 2 and T < ctx.w("pops") - .1) or (shot.id == 5 and T < ctx.w("no") - .2):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=106 if len(b) > 10 else 130)


def fx(ctx):
    return {"shake": [(ctx.w("crack") + .05, 1.0), (ctx.w("pops"), 1.0)], "flash": [(ctx.w("crack") + .05, .25), (ctx.w("pops"), .25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("boom", ctx.w("crack") + .03, .9, 70), ("riser", ctx.w("pops"), .6), ("boom", ctx.w("pops"), 1.0, 52), ("whoosh", sh[3].start), ("beep", sh[3].start + .2), ("beep", sh[3].start + .44), ("beep", sh[3].start + .68), ("whoosh", sh[4].start),
            ("shimmer", ctx.w("no"))]


UPLOAD = {
    "title": "Inside You When You Crack Your Knuckles 💥🖐️",
    "description": ("That crack is not your bones. See what really happens inside the joint.\n\n"
                    "When you pull a joint, the pressure in its fluid drops and a gas bubble forms. It takes about 20 minutes before the same joint can crack again. Studies have not found that it causes arthritis.\n\n"
                    "3D illustrations, simplified for a short video. Not medical advice: if a joint hurts or swells, talk to a doctor.\n\n"
                    "#humanbody #anatomy #knuckles #joints #shorts"),
    "tags": ["human body", "inside your body", "cracking knuckles", "why do knuckles crack", "joint", "bones", "does cracking knuckles cause arthritis", "3d anatomy", "inside you lab"],
    "pinned": "Be honest: how many times a day do you do it? 👇",
}
