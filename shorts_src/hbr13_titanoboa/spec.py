"""How Big Really #13 - Titanoboa. Checked: about 13 m long and about 1.1 tonnes (Head 2009, Cerrejon, Colombia), lived about 58 to 60 million years ago; thickest part about 1 m, up to a grown-up's waist; a big green anaconda is about 5 to 6 m; skull and teeth point to a fish diet (2013). A city bus is 12 m."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-013-titanoboa"
NUM = 13
OPENING_TEMPLATE = "snake-over-bus"
TITLE = ('HOW BIG WAS', 'TITANOBOA REALLY?')
TITLE_SIZE = 116
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='This snake was real. And it was longer than a bus!', shots=[1]),
    dict(text="It weighed over a ton. That's a whole car.", shots=[2]),
    dict(text='Lying on the ground, its back reached your waist.', shots=[3]),
    dict(text='A giant anaconda today? Not even half as long.', shots=[4]),
    dict(text='And what did this monster eat? Probably fish.', shots=[5]),
]
KEYS = ['snake', 'real', 'longer', 'bus', 'weighed', 'ton', 'whole', 'car', 'lying', 'ground', 'back', 'waist', 'giant', 'anaconda', 'half', 'long', 'monster', 'eat', 'fish']
PUNCH = ['bus', 'car', 'waist', 'half', 'fish']
TAIL = 0.9
INFO = {1: ("TITANOBOA", "13 METERS", "THAT'S 42 FEET", YEL, "longer"), 2: ("IT WEIGHED", "1,100 KG", "LIKE A SMALL CAR", ORA, "ton"), 3: ("ITS BODY WAS", "1 M THICK", "AT THE WIDEST PART", RED, "waist"),
        4: ("GREEN ANACONDA", "5.5 METERS", "A BIG ONE", GRN, "anaconda"), 5: ("IT LIVED", "60M YEARS AGO", "SUBSCRIBE FOR MORE", YEL, "fish")}
globals().update(build(INFO, {1: 'longer', 2: 'ton', 3: 'waist', 4: 'anaconda', 5: 'fish'}, ['bus', 'car', 'fish'], lambda ctx: [("subdrop", ctx.w("snake")), ("whoosh", ctx.w("longer")), ("riser", ctx.w("fish"), .8)]))

UPLOAD = {
    "title": 'How Big Was Titanoboa REALLY? 🐍😱',
    "description": "The biggest snake we know of was about 13 meters long, weighed over a ton and lived in Colombia around 60 million years ago. A big green anaconda isn't even half as long.\n\nSizes are the scientists' best estimates from fossils. Simulated pictures.\n\n#titanoboa #snake #prehistoric #size #shorts",
    "tags": ['how big', 'size comparison', 'titanoboa', 'biggest snake ever', 'titanoboa vs anaconda', 'prehistoric animals', 'giant snake', 'extinct animals', 'how big really'],
    "pinned": 'Titanoboa or megalodon: which one scares you more? 👇',
}
