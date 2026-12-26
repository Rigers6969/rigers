"""Day 22 - What Happens If You Drink Ocean Water?  (What If Lab, sim 022)"""

SLUG = "what-if-lab-022-what-happens-if-you-drink-ocean-water"
NUM = 22
TITLE = ("WHAT HAPPENS IF YOU", "DRINK OCEAN WATER?")
TITLE_SIZE = 94
HUD = "CELL OSMOSIS · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="If you are stranded at sea, why does drinking ocean water make you MORE thirsty?", shots=[1]),
    dict(text="Seawater is about four times saltier than human blood.", shots=[2]),
    dict(text="The moment it hits your bloodstream, osmosis flips into reverse.", shots=[3]),
    dict(text="Instead of hydrating you, salt pulls fresh water OUT of your own cells.", shots=[4]),
    dict(text="Your kidneys work overtime to flush the extra salt out.", shots=[5]),
    dict(text="To clear one cup of seawater, your kidneys have to spend more than a cup of fresh water.", shots=[6]),
    dict(text="Every single sip actually leaves your body drier than before.", shots=[7]),
    dict(text="Fun fact: sea turtles and albatrosses have special salt glands to drink it. Humans don't.", shots=[8]),
]
KEYS = ["sea", "ocean", "thirsty", "four", "saltier", "osmosis", "reverse", "cells",
        "kidneys", "cup", "drier", "turtles", "glands", "humans"]
PUNCH = ["MORE", "four", "reverse", "OUT", "kidneys", "drier", "don't"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        v = 1.0 + 3.0 * ease(u * 1.2)
        return dict(label="SALINITY VS BLOOD", value=f"{v:.1f}×", color=ORG, vcolor=ORG, sub="35 GRAMS OF SALT PER LITER")
    if s == 3:
        return dict(label="OSMOSIS DIRECTION", value="REVERSED", size=120, color=RED, vcolor=RED, sub="WATER FLOWS TOWARD HIGHER SALT")
    if s == 4:
        pct = int(100 - 38 * ease(u * 1.2))
        return dict(label="CELL HYDRATION", value=f"{pct}%", bar=pct / 100, color=RED if pct < 75 else ORG,
                    vcolor=RED if pct < 75 else (255, 255, 255), sub="CELLS SHRINK AS WATER EXITS")
    if s == 5:
        return dict(label="KIDNEY LOAD", value="OVERDRIVE", size=115, color=ORG, vcolor=ORG, sub="MAX URINE SALT CAP EXCEEDED")
    if s == 6:
        return dict(label="NET WATER BALANCE", value="NEGATIVE", size=120, color=RED, vcolor=RED, sub="1 CUP IN → 1.5 CUPS LOST")
    if s == 7:
        return dict(label="EVERY SIP", value="DRIER", size=140, color=RED, vcolor=RED, sub="DEHYDRATION ACCELERATES")
    if s == 8:
        return dict(label="SEA TURTLES", value="SALT GLANDS", size=108, color=GRN, vcolor=GRN, sub="THEY LITERALLY CRY OUT THE SALT")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[3].start + 0.35, 0.55), (sh[6].start + 0.35, 0.65)],
        "flash": [(sh[3].start + 0.35, 0.3), (sh[8].start + 0.3, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 54),
        ("whoosh", sh[2].start + 0.2),
        ("boom", sh[3].start + 0.35, 0.75, 48),
        ("riser", sh[4].start, 1.0),
        ("boom", sh[5].start + 0.3, 0.6, 52),
        ("glitch", sh[6].start + 0.35),
        ("boom", sh[7].start + 0.25, 0.7, 45),
        ("shimmer", sh[8].start + 0.3),
    ]


UPLOAD = {
    "title": "What Happens If You Drink Ocean Water? 🌊🧂 #shorts",
    "description": (
        "Seawater is roughly 4 times saltier than human blood. Because human kidneys can only "
        "produce urine less salty than seawater, every sip creates a net water loss. "
        "Simplified science explainer; not medical advice.\n\n"
        "#whatif #science #ocean #humanbody #shorts"
    ),
    "tags": ["what happens if you drink ocean water", "drink seawater", "osmosis explained", "human body facts", "deep field44", "shorts"],
    "pinned": "Did you know sea turtles cry out extra salt so they can drink the ocean? 🐢🌊👇",
}
