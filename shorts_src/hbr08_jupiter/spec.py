"""How Big Really #8 - Jupiter. Checked: 142,984 km across the equator = 11.2 Earths; Great Red Spot about 16,000 km, 1.3 Earths; volume 1,321 Earths;
at the Moon's distance it would look about 40 times as wide as the Moon; the Sun is 9.7 Jupiters wide."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-008-jupiter"
NUM = 8
OPENING_TEMPLATE = "earths-across-jupiter"
TITLE = ('HOW BIG IS', 'JUPITER REALLY?')
TITLE_SIZE = 128
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Jupiter is so big that 11 Earths fit across it, side by side.", shots=[1]),
    dict(text="See that red spot? It's a storm, and it's bigger than our whole planet.", shots=[2]),
    dict(text="You could pour 1300 Earths inside.", shots=[3]),
    dict(text="And if it replaced the Moon? Your sky would look like this.", shots=[4]),
    dict(text="But next to the Sun, even Jupiter is a baby.", shots=[5]),
]
KEYS = ["jupiter", "11", "earths", "across", "red", "spot", "storm", "bigger", "planet", "1300", "inside", "replaced", "moon", "sky", "sun", "baby"]
PUNCH = ["11", "bigger", "1300", "sky", "sun"]
TAIL = 0.9
INFO = {1: ("ACROSS JUPITER", "11 EARTHS", "143,000 KM WIDE", YEL, "11"), 2: ("GREAT RED SPOT", "1.3 EARTHS", "A STORM FOR OVER 150 YEARS", RED, "bigger"),
        3: ("INSIDE JUPITER", "1,300 EARTHS", "BY VOLUME", CYA, "1300"), 4: ("AT THE MOON'S DISTANCE", "40 MOONS WIDE", "THE DOT IS OUR REAL MOON", ORA, "sky"),
        5: ("THE SUN", "10X WIDER", "SUBSCRIBE FOR MORE", YEL, "sun")}
globals().update(build(INFO, {1: "11", 2: "bigger", 3: "1300", 4: "sky", 5: "sun"}, ["bigger", "1300", "sky", "sun"], lambda ctx: [("shimmer", ctx.w("11")), ("riser", ctx.w("sky"), .7)]))

UPLOAD = {
    "title": "How Big Is Jupiter REALLY? 🪐😳",
    "description": "11 Earths across, 1,300 Earths inside, and one storm bigger than our planet. And if Jupiter replaced the Moon, this would be your sky.\n\nSizes are to scale in each picture. Simulated pictures.\n\n#jupiter #space #planets #solarsystem #shorts",
    "tags": ["jupiter", "how big is jupiter", "jupiter vs earth", "great red spot", "planet size comparison", "jupiter instead of the moon", "solar system", "space facts", "size comparison"],
    "pinned": "Would you want Jupiter in your sky? 👇",
}
