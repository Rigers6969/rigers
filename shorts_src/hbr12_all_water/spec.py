"""How Big Really #12 - all of Earth's water. Checked (USGS): all water in one ball 1,385 km across; all liquid fresh water 273 km (most of it underground); lakes and rivers 56 km. Earth 12,742 km, Moon 3,474 km (the ball is 40 percent). Oceans average 3.7 km deep = 0.03 percent of Earth's width; apple skin is about 0.1 percent of an apple."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-012-all-water"
NUM = 12
OPENING_TEMPLATE = "earth-dries-out"
TITLE = ('HOW BIG IS ALL THE', 'WATER ON EARTH REALLY?')
TITLE_SIZE = 96
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='Take all the water off the Earth. Every ocean fits in this little ball!', shots=[1]),
    dict(text="It's not even half as wide as the Moon.", shots=[2]),
    dict(text='All the liquid fresh water? Just this drop.', shots=[3]),
    dict(text='And every lake and river on the planet? That dot.', shots=[4]),
    dict(text='Because our oceans are thinner than the skin on an apple.', shots=[5]),
]
KEYS = ['water', 'earth', 'every', 'ocean', 'fits', 'little', 'ball', 'half', 'wide', 'moon', 'liquid', 'fresh', 'drop', 'lake', 'river', 'planet', 'dot', 'oceans', 'thinner', 'skin', 'apple']
PUNCH = ['ball', 'moon', 'drop', 'dot', 'apple']
TAIL = 0.9
INFO = {1: ("ALL THE WATER", "1,385 KM", "ONE BALL", CYA, "ball"), 2: ("THE MOON", "3,474 KM", "THE WATER BALL: 1,385 KM", YEL, "moon"), 3: ("FRESH WATER", "273 KM", "MOST OF IT IS UNDERGROUND", GRN, "drop"),
        4: ("LAKES AND RIVERS", "56 KM", "ALL OF THEM TOGETHER", CYA, "dot"), 5: ("OUR OCEANS", "THIN SKIN", "SUBSCRIBE FOR MORE", YEL, "thinner")}
globals().update(build(INFO, {1: 'ball', 2: 'moon', 3: 'drop', 4: 'dot', 5: 'thinner'}, ['ball', 'moon', 'dot'], lambda ctx: [("riser", ctx.w("ball"), 1.2), ("shimmer", ctx.w("drop")), ("subdrop", ctx.w("dot"))]))

UPLOAD = {
    "title": 'How Big Is ALL the Water on Earth REALLY? 💧😳',
    "description": 'Every ocean, lake, river and ice cap fits in one ball 1,385 km across. All the liquid fresh water makes a ball of 273 km, and every lake and river one of just 56 km.\n\nNumbers: US Geological Survey. Simulated pictures.\n\n#space #earth #water #size #shorts',
    "tags": ['how big', 'size comparison', 'all the water on earth', 'water ball', 'earth without water', 'ocean facts', 'fresh water', 'space facts', 'how big really'],
    "pinned": 'Did you think it would be bigger? 👇',
}
