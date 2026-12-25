"""Day 19 - What If You Fell Into Jupiter?  (What If Lab, sim 019)"""

SLUG = "what-if-lab-019-what-if-you-fell-into-jupiter"
NUM = 19
TITLE = ("WHAT IF YOU FELL", "INTO JUPITER?")
TITLE_SIZE = 98
HUD = "JUPITER DESCENT · LIVE"
MOOD = "dark"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What if you jumped into Jupiter with an indestructible spacesuit?", shots=[1]),
    dict(text="First shock: there is no solid ground to land on.", shots=[2]),
    dict(text="You plummet through frozen ammonia clouds at minus 145 degrees Celsius.", shots=[3]),
    dict(text="Within minutes, sunlight vanishes into pitch-black super-storms and lightning.", shots=[4]),
    dict(text="Down 100 kilometers, pressure crushes like the bottom of Earth's deepest ocean.", shots=[5]),
    dict(text="Thousands of kilometers deeper, hydrogen gas gets squeezed into a glowing liquid metal ocean.", shots=[6]),
    dict(text="Temperatures climb hotter than the surface of the Sun, while you float suspended forever.", shots=[7]),
    dict(text="Would you take that fall if you couldn't be hurt?", shots=[8]),
]
KEYS = ["jupiter", "ground", "ammonia", "145", "sunlight", "lightning", "pressure", "ocean",
        "metal", "sun", "float", "forever", "fall"]
PUNCH = ["ground", "145", "pitch-black", "crushes", "metal", "sun", "forever", "fall"]

YEL, RED, GRN, CYN, ORG, ICE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40), (170, 215, 255)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        return dict(label="SOLID SURFACE", value="NONE", size=140, color=ORG, vcolor=ORG, sub="GAS GIANT · FALLING INTO CLOUDS")
    if s == 3:
        return dict(label="CLOUD TOP TEMP", value="−145°C", color=ICE, vcolor=ICE, sub="FROZEN AMMONIA CRYSTALS")
    if s == 4:
        v = int(100 * (1 - ease(u * 1.4)))
        return dict(label="SUNLIGHT", value=f"{v}%", bar=v / 100, color=YEL if v > 20 else RED, sub="SUPERSONIC WINDS & MEGA-LIGHTNING")
    if s == 5:
        v = int(1000 * ease(u * 1.3))
        return dict(label="PRESSURE", value=f"{v:,} ATM", color=RED, vcolor=RED, sub="LIKE EARTH'S MARIANA TRENCH")
    if s == 6:
        return dict(label="DEPTH: 20,000 KM", value="LIQUID METAL", size=110, color=CYN, vcolor=CYN, sub="HYDROGEN CRUSHED INTO CONDUCTING METAL")
    if s == 7:
        v = int(20000 * ease(u * 1.2))
        return dict(label="DEEP TEMPERATURE", value=f"{v:,}°C", color=ORG, vcolor=ORG, sub="HOTTER THAN THE SURFACE OF THE SUN")
    if s == 8:
        return dict(label="YOUR VOTE", value="JUMP IN?", size=130, color=YEL, vcolor=YEL, sub="TELL US IN THE COMMENTS")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[4].start + 0.5, 0.7), (sh[5].start + 0.3, 0.75), (sh[6].start + 0.3, 0.6)],
        "flash": [(sh[4].start + 0.5, 0.55), (sh[6].start + 0.3, 0.3)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.7, 48),
        ("whoosh", sh[2].start + 0.2),
        ("whoosh", sh[3].start + 0.2),
        ("boom", sh[4].start + 0.5, 0.8, 42),
        ("glitch", sh[4].start + 0.52),
        ("riser", sh[5].start, 1.1),
        ("boom", sh[6].start + 0.3, 0.9, 44),
        ("shimmer", sh[6].start + 0.4),
        ("riser", sh[8].start, 0.9),
    ]


UPLOAD = {
    "title": "What If You Fell Into Jupiter? 🪐😱",
    "description": (
        "Jupiter has no solid surface to land on. A descent into the gas giant passes through "
        "freezing ammonia clouds, pitch-black lightning storms, crushing pressure, and finally "
        "an ocean of liquid metallic hydrogen hotter than the Sun's surface.\n\n"
        "#whatif #jupiter #space #science #shorts"
    ),
    "tags": ["what if you fell into jupiter", "jupiter", "gas giant", "space facts", "deep field44", "shorts"],
    "pinned": "If you had an indestructible suit, which planet would you jump into first — Jupiter, Saturn, or Venus? 🪐👇",
}
