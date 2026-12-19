"""Day 2 - What If You Fell Into a Black Hole?  (What If Lab, sim 002)"""
import math

SLUG = "what-if-lab-002-what-if-you-fell-into-a-black-hole"
NUM = 2
TITLE = ("WHAT IF YOU FELL", "INTO A BLACK HOLE?")
HUD = "FALLING INTO A BLACK HOLE"
MOOD = "dark"
LOOP_TITLE = True

LINES = [
    dict(text="What if you fell into a black hole?", shots=[1]),
    dict(text="A small one would kill you before you even reach it.", shots=[2]),
    dict(text="Its gravity pulls your feet way harder than your head.", shots=[3]),
    dict(text="Stretching you like spaghetti. Scientists actually call it spaghettification.", shots=[4, (5, "scientists")]),
    dict(text="But a giant black hole is different.", shots=[6]),
    dict(text="You could cross the edge and feel... nothing at all.", shots=[7]),
    dict(text="Meanwhile, your friend watching from far away sees you slow down,", shots=[8]),
    dict(text="turn red, and freeze at the edge, fading away.", shots=[9]),
    dict(text="To them, you never stop falling into a black hole.", shots=[10]),
]
KEYS = ["black", "hole", "kill", "feet", "head", "spaghetti", "spaghettification", "giant", "nothing", "slow",
        "red", "freeze", "never"]
CAPS = {"one": "one"}
PUNCH = ["kill", "spaghetti", "giant", "nothing", "freeze", "never"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)


def watch(t):
    return 3.0 + 4.99 * (1 - math.exp(-t / 0.9))


def clock(x):
    return f"00:{x:05.2f}"


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        km = int(5000 - 4100 * u ** 0.8)
        return dict(label="DISTANCE TO THE EDGE", value=f"{km:,} KM", sub="SMALL BLACK HOLE · 10 SUNS")
    if s == 3:
        return dict(label="TIDAL STRETCH", value=f"{int(4 + 26 * u)}%", bar=0.04 + 0.26 * u, color=ORG,
                    sub="FEET PULLED HARDER THAN HEAD")
    if s == 4:
        v = int(30 + 70 * u)
        return dict(label="TIDAL STRETCH", value=f"{v}%", bar=v / 100, color=RED if v > 75 else ORG,
                    vcolor=RED if v > 75 else (255, 255, 255), sub="DEADLY" if v > 75 else "PAINFUL")
    if s == 5:
        return dict(label="TIDAL STRETCH", value="100%", bar=1.0, color=RED, vcolor=RED, sub="SPAGHETTIFICATION")
    if s == 6:
        return dict(label="SAGITTARIUS A*", value="4 MILLION", color=CYN, sub="TIMES THE MASS OF THE SUN")
    if s == 7:
        return dict(label="TIDAL STRETCH", value="0%", bar=0.0, color=GRN, vcolor=GRN, sub="YOU FEEL NOTHING")
    if s == 8:
        return dict(label="WHAT YOUR FRIEND SEES", value=clock(watch(t)), color=CYN, sub="YOUR WATCH, SEEN FROM FAR AWAY")
    if s in (9, 10):
        return dict(label="WHAT YOUR FRIEND SEES", value=clock(7.99), color=RED, vcolor=RED,
                    sub="FROZEN AT THE EDGE" if s == 9 else "STILL FALLING...")
    return None


def params(k, shot, ctx):
    return [], []


def fx(ctx):
    return {
        "shake": [(ctx.w("kill"), 0.8), (ctx.w("spaghettification"), 1.0), (ctx.w("freeze"), 0.5)],
        "flash": [(ctx.shots[5].start, 0.35), (ctx.w("spaghettification"), 0.25)],
    }


def sound(ctx):
    sh = ctx.shots
    return [
        ("boom", 0.0, 0.9, 48),
        ("ticks", sh[1].start + 0.1, sh[2].start, 3, 10, 0.08),
        ("boom", ctx.w("kill"), 0.5, 70),
        ("riser", ctx.w("stretching"), 1.6),
        ("boom", ctx.w("spaghettification"), 0.9, 44),
        ("glitch", ctx.w("spaghettification") + 0.05),
        ("shimmer", sh[5].start),
        ("subdrop", sh[5].start),
        ("silence", ctx.w("nothing") - 0.05, ctx.w("nothing") + 0.9),
        ("noarp", ctx.w("nothing") - 0.05, ctx.w("nothing") + 0.9),
        ("ticks", sh[7].start, sh[8].start, 7, 0.7, 0.12),
        ("powerdown", ctx.w("freeze")),
        ("boom", ctx.w("freeze"), 0.5, 60),
    ]


UPLOAD = {
    "title": "What If You Fell Into a Black Hole? 🕳️",
    "description": (
        "A small black hole kills you before you even reach it. A giant one? You might not feel a thing... "
        "but your friend watching from far away sees something very different.\n\n"
        "A thought experiment, simplified. The counters are illustrations.\n\n"
        "Sources:\n"
        "Near small black holes, tidal forces stretch you apart before the event horizon (spaghettification); "
        "at supermassive ones you could cross without noticing - NASA Imagine the Universe / Astronomy magazine\n"
        "A distant observer sees an infalling object slow down, turn red and seem to freeze at the edge - NASA Imagine the Universe\n"
        "Sagittarius A*, the black hole at the center of our galaxy, is about 4 million times the mass of the Sun - NASA\n\n"
        "#whatif #blackhole #space #science #shorts"
    ),
    "tags": ["what if", "what if you fell into a black hole", "black hole", "spaghettification", "falling into a black hole",
             "event horizon", "sagittarius a*", "space facts", "science shorts", "astronomy", "what if lab"],
    "pinned": "Small black hole or giant one: which would you rather fall into? 👇",
}
