"""How Big Really #11 - all the gold ever mined. Checked: about 216,000 tonnes (World Gold Council) = 11,200 m3 = a cube of 22 m; an Olympic pool holds 2,500 m3, so 4.5 pools;
Eiffel Tower 330 m; estimate for the core: enough to cover the planet about half a metre deep; gold is made when neutron stars merge."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-011-all-gold"
NUM = 11
OPENING_TEMPLATE = "gold-cube"
TITLE = ('HOW BIG IS ALL', 'THE GOLD ON EARTH?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "mystery"
LOOP_TITLE = True
LINES = [
    dict(text="All the gold humans ever dug up would fit in this one cube.", shots=[1]),
    dict(text="Melt it, and it wouldn't even fill five swimming pools.", shots=[2]),
    dict(text="Next to the Eiffel Tower, it looks like a toy.", shots=[3]),
    dict(text="But deep in Earth's core, there's enough to cover the whole planet up to your knees.", shots=[4]),
    dict(text="And most of it was made when dead stars crashed.", shots=[5]),
]
KEYS = ["gold", "humans", "ever", "cube", "melt", "five", "swimming", "pools", "eiffel", "tower", "toy", "core", "cover", "planet", "knees", "dead", "stars", "crashed"]
PUNCH = ["cube", "five", "toy", "knees", "crashed"]
TAIL = 0.9
INFO = {1: ("ALL THE GOLD EVER MINED", "22 METERS", "ON EVERY SIDE", YEL, "cube"), 2: ("OLYMPIC POOLS", "ONLY 4.5", "216,000 TONS OF GOLD", CYA, "five"),
        3: ("ALL THE GOLD", "SO SMALL", "THE TOWER IS 330 M TALL", YEL, "toy"), 4: ("GOLD IN THE CORE", "KNEE DEEP", "OVER THE WHOLE EARTH", ORA, "knees"),
        5: ("WHERE GOLD IS BORN", "STAR CRASH", "SUBSCRIBE FOR MORE", CYA, "crashed")}
globals().update(build(INFO, {1: "cube", 2: "five", 3: "toy", 4: "knees", 5: "crashed"}, ["cube", "five", "toy", "knees", "crashed"], lambda ctx: [("shimmer", ctx.w("gold")), ("riser", ctx.w("crashed"), .7)]))

UPLOAD = {
    "title": "All the Gold on Earth Fits in THIS? 🪙😳",
    "description": "Every ring, coin and gold bar ever made would fit in one cube, 22 meters wide. But deep below us there is far more.\n\nAbout 216,000 tons of gold have been mined (World Gold Council). The amount in Earth's core is a scientific estimate. Simulated pictures.\n\n#gold #sizecomparison #earth #science #shorts",
    "tags": ["all the gold in the world", "gold cube", "how much gold is there", "gold size comparison", "earth core gold", "neutron stars", "olympic pools", "size comparison"],
    "pinned": "What would you do with this cube? 👇",
}
