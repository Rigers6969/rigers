"""How Big Really #19 - VY Canis Majoris, one of the biggest known stars. Checked: about 1,420 Suns wide (radius 6.6 AU; Jupiter's orbit 5.2, Saturn's 9.5); volume about 2.9 billion Suns; once around = 6.2 billion km, about 790 years at 900 km/h; it is expected to explode or collapse within about 100,000 years. Estimates vary."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-019-biggest-star"
NUM = 19
OPENING_TEMPLATE = "sun-becomes-a-dot"
TITLE = ['HOW BIG IS THE BIGGEST', 'STAR REALLY?']
TITLE_SIZE = 100
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="This star makes our Sun look like a dot! It's one of the biggest we know.", shots=[1]),
    dict(text='Put it where the Sun is, and it swallows Earth, Mars, even Jupiter.', shots=[2]),
    dict(text='Nearly 3 billion Suns would fit inside.', shots=[3]),
    dict(text='A plane would need almost 800 years to fly around it once!', shots=[4]),
    dict(text='And one day it will explode. So how big is the biggest star, really?', shots=[5]),
]
KEYS = ['star', 'sun', 'dot', 'biggest', 'know', 'swallows', 'earth', 'mars', 'jupiter', 'nearly', '3', 'billion', 'suns', 'fit', 'inside', 'plane', '800', 'years', 'around', 'explode', 'really']
PUNCH = ['dot', 'swallows', 'billion', 'years', 'explode']
TAIL = 0.9
INFO = {1: ("VY CANIS MAJORIS", "1,400 SUNS", "WIDE", YEL, "biggest"), 2: ("INSIDE IT NOW", "EVEN JUPITER", "ONLY SATURN IS SAFE", ORA, "jupiter"), 3: ("SUNS INSIDE", "3 BILLION", "ABOUT", YEL, "billion"), 4: ("FLY AROUND IT", "800 YEARS", "IN A NORMAL PLANE", CYA, "years"), 5: ("IT WILL", "EXPLODE", "SUBSCRIBE, NEW ONE EVERY DAY", RED, "explode")}
globals().update(build(INFO, {1: 'dot', 2: 'swallows', 3: 'billion', 4: 'years', 5: 'explode'}, ['dot', 'swallows', 'explode'], lambda ctx: [("riser", ctx.w("billion"), .9), ("whoosh", ctx.w("plane")), ("shimmer", ctx.w("years"))]))

UPLOAD = {
    "title": 'How Big Is the Biggest Star REALLY? 🌟😱',
    "description": "VY Canis Majoris is about 1,400 Suns wide. In our Sun's place it would swallow Earth, Mars and Jupiter, and a plane would need almost 800 years to fly around it.\n\nIt is one of the biggest stars we know; sizes of such stars are estimates and change with new measurements.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#space #star #sun #size #shorts",
    "tags": ['space', 'biggest star', 'vy canis majoris', 'how big is the biggest star', 'star size comparison', 'sun size', 'universe', 'size comparison', 'how big really'],
    "pinned": 'How long would YOU last on that flight? 👇',
}
