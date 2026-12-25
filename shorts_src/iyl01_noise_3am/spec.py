"""Inside You Lab #1 - what happens inside you when you hear a noise at 3 a.m. Everything is a moving 3D scene, no text cards.
Facts: the standard fight-or-flight response (pupils widen, amygdala alarm, adrenaline from the adrenal glands, faster heart, blood to the muscles,
digestion slows). Heart rate numbers are an illustration."""
SLUG = "inside-you-lab-001-noise-at-3am"
NUM = 1
TITLE = ("INSIDE YOU WHEN YOU", "HEAR A NOISE AT 3 AM")
TITLE_SIZE = 104
HUD = "INSIDE YOU LAB"
HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="You hear a noise in the dark. Your pupils blow wide open.", shots=[1]),
    dict(text="Your brain hits the alarm before you even know what it was.", shots=[2]),
    dict(text="Two tiny glands on your kidneys dump adrenaline into your blood.", shots=[3]),
    dict(text="Your heart slams. It can jump past 100 beats a minute.", shots=[4]),
    dict(text="Blood rushes to your muscles, so you can run or fight.", shots=[5]),
    dict(text="And the noise? It was the cat.", shots=[6]),
]
KEYS = ["noise", "pupils", "wide", "brain", "alarm", "glands", "kidneys", "adrenaline", "heart", "slams", "100", "muscles", "run", "fight", "cat"]
PUNCH = ["pupils", "alarm", "adrenaline", "slams", "rushes", "cat"]
YEL, RED, GRN = (255, 212, 0), (255, 72, 64), (90, 235, 130)
BPM = {2: (68, 84), 3: (84, 104), 4: (104, 142), 5: (142, 148), 6: (148, 92)}
SUBS = {2: "ALARM: AMYGDALA", 3: "ADRENALINE RELEASED", 4: "HEART SPEEDS UP", 5: "BLOOD TO THE MUSCLES", 6: "FALSE ALARM"}


def params(k, shot, ctx):
    word = {1: "pupils", 2: "alarm", 3: "dump", 6: "cat"}.get(shot.id)
    return ([ctx.w(word) - shot.start, 0, 0, 0] if word else []), []


def hud(k, shot, t, T, ctx):
    if shot.id not in BPM:
        return None
    a, b = BPM[shot.id]
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    v = a + (b - a) * u
    c = GRN if v < 90 else YEL if v < 115 else RED
    return dict(label="HEART RATE", value=f"{v:.0f} BPM", bar=(v - 40) / 120, color=c, vcolor=(255, 255, 255), sub=SUBS[shot.id])


def fx(ctx):
    return {"shake": [(ctx.w("pupils"), 0.5), (ctx.w("alarm"), 0.7), (ctx.w("slams"), 0.9)], "flash": [(ctx.w("alarm"), 0.25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("boom", 0.0, 0.7, 45), ("subdrop", ctx.w("pupils")), ("heart", sh[2].start, sh[6].start, 0.95), ("glitch", ctx.w("alarm")),
          ("gulp", ctx.w("dump")), ("gulp", ctx.w("adrenaline")), ("boom", ctx.w("slams"), 0.8, 50), ("silence", sh[6].start, sh[6].start + 0.5),
          ("shimmer", ctx.w("cat"))]
    return ev


UPLOAD = {
    "title": "Inside You When You Hear a Noise at 3 AM 😳🫀",
    "description": ("A noise in the dark, and your whole body changes in seconds. See it from the inside.\n\n"
                    "This is the fight-or-flight response: wide pupils, a brain alarm, adrenaline, a faster heart and more blood for your muscles.\n\n"
                    "3D illustrations, simplified for a short video. Heart rate numbers are an example. Not medical advice.\n\n"
                    "#humanbody #anatomy #adrenaline #heart #shorts"),
    "tags": ["human body", "inside your body", "adrenaline", "fight or flight", "fear", "heart", "3d anatomy", "body facts", "inside you lab"],
    "pinned": "Be honest: do you go and check, or hide under the blanket? 👇",
}
