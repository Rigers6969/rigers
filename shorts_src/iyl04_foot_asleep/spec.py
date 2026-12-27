"""Inside You Lab #4 - a foot that falls asleep. Checked: lasting pressure on a nerve (and the small vessels that feed it) blocks its signals, so the area goes numb;
when the pressure lifts, the nerve recovers and fires in irregular bursts, felt as pins and needles (paresthesia). It normally fades within minutes."""
SLUG = "inside-you-lab-004-foot-asleep"
NUM = 4
TITLE = ("INSIDE YOU WHEN YOUR", "FOOT FALLS ASLEEP")
TITLE_SIZE = 108
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="Your foot fell asleep, and now it feels like TV static.", shots=[1]),
    dict(text="You sat on it so long, you crushed a nerve.", shots=[2]),
    dict(text="So your brain lost the signal. It can't feel your foot.", shots=[3]),
    dict(text="Then you move, and the nerve wakes up. It fires like crazy, all at random.", shots=[4]),
    dict(text="Your brain has no idea what that means. So you feel needles.", shots=[5]),
]
KEYS = ["foot", "asleep", "static", "crushed", "nerve", "brain", "lost", "signal", "wakes", "crazy", "random", "needles"]
PUNCH = ["asleep", "crushed", "lost", "wakes", "needles"]
YEL, RED, GRN, CYA, WHITE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (110, 225, 255), (255, 255, 255)
INFO = {2: ("THE NERVE IN YOUR LEG", "SQUEEZED", "SIGNALS BLOCKED", RED), 3: ("SIGNAL FROM YOUR FOOT", "LOST", "THAT'S WHY IT GOES NUMB", CYA),
        4: ("PRESSURE GONE", "WAKING UP", "NERVES FIRE AT RANDOM", YEL), 5: ("WHAT YOU FEEL", "NEEDLES", "USUALLY GONE IN MINUTES", YEL)}


def params(k, shot, ctx):
    word = {2: "crushed", 3: "lost", 4: "wakes"}.get(shot.id)
    return ([ctx.w(word) - shot.start, 0, 0, 0] if word else []), []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id in (2, 3, 4) and t < params(k, shot, ctx)[0][0] - .1):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE)


def fx(ctx):
    return {"shake": [(ctx.w("crushed"), 1.0), (ctx.w("crazy"), .8), (ctx.w("needles"), .6)], "flash": [(ctx.w("wakes"), .25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", 0.05), ("boom", ctx.w("crushed"), 1.0, 42), ("powerdown", ctx.w("lost")), ("riser", ctx.w("wakes"), .5), ("boom", ctx.w("wakes"), .8, 50),
            ("heart", sh[4].start, sh[5].start, .6), ("beep", ctx.w("crazy")), ("whoosh", sh[5].start), ("shimmer", ctx.w("needles"))]


UPLOAD = {
    "title": "Inside You When Your Foot Falls Asleep 🦶⚡",
    "description": ("Why does a sleeping foot feel like TV static and needles? See it from the inside.\n\n"
                    "Sitting on it presses a nerve and blocks its signals. When the pressure is gone, the nerve wakes up and fires at random, and you feel pins and needles.\n\n"
                    "3D illustrations, simplified for a short video. Not medical advice: if it happens often or doesn't go away, talk to a doctor.\n\n"
                    "#humanbody #anatomy #nerves #pinsandneedles #shorts"),
    "tags": ["human body", "inside your body", "foot fell asleep", "pins and needles", "why does my foot fall asleep", "nerve", "numb foot", "3d anatomy", "inside you lab"],
    "pinned": "Foot, arm or leg: which one falls asleep the most? 👇",
}
