"""How Big Really #21 - the Kola Superdeep Borehole. Checked: 12,262 m deep, 23 cm wide, drilled 1970 to 1989 at that depth, Russia; deeper than the Mariana Trench (about 10,935 m) and than Everest is high (8,849 m); 180 C at the bottom instead of the expected 100, rock behaved like plastic; Earth's radius 6,371 km, so about 1/520 of the way."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-021-deepest-hole"
NUM = 21
OPENING_TEMPLATE = "plate-over-hole"
TITLE = ['HOW DEEP IS THE', 'DEEPEST HOLE REALLY?']
TITLE_SIZE = 108
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='The deepest hole on Earth is no wider than a dinner plate!', shots=[1]),
    dict(text='But it goes 12 kilometers down. Deeper than the ocean, deeper than Everest is tall!', shots=[2]),
    dict(text='Soviet scientists drilled for almost 20 years.', shots=[3]),
    dict(text='Then the rock hit 180 degrees, and the hole kept closing like soft plastic.', shots=[4]),
    dict(text="If Earth were an apple, we didn't even get through the skin! So how deep is it, really?", shots=[5]),
]
KEYS = ['deepest', 'hole', 'earth', 'no', 'wider', 'dinner', 'plate', '12', 'kilometers', 'down', 'deeper', 'ocean', 'everest', 'tall', 'soviet', 'scientists', 'drilled', '20', 'years', 'rock', '180', 'degrees', 'closing', 'plastic', 'apple', 'skin', 'really']
PUNCH = ['plate', 'kilometers', 'drilled', 'closing', 'apple']
TAIL = 0.9
INFO = {1: ("ONLY 23 CM WIDE", "ONE PLATE", "COVERS IT", YEL, "plate"), 2: ("THE KOLA HOLE", "12,262 M", "EVEREST, KOLA, OCEAN TRENCH", YEL, "kilometers"), 3: ("THE DRILLING", "19 YEARS", "STARTED IN 1970", ORA, "years"), 4: ("AT THE BOTTOM", "180 °C", "TOO SOFT TO DRILL", RED, "degrees"), 5: ("DOWN TO THE CENTER", "1/500 DONE", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "skin")}
globals().update(build(INFO, {1: 'plate', 2: 'kilometers', 4: 'closing', 5: 'apple'}, ['plate', 'kilometers', 'closing'], lambda ctx: [("whoosh", ctx.w("deepest")), ("riser", ctx.w("drilled"), .9), ("shimmer", ctx.w("skin"))]))

UPLOAD = {
    "title": 'How Deep Is the Deepest Hole REALLY? 🕳️😱',
    "description": 'The Kola hole in Russia is only 23 cm wide but 12,262 meters deep: deeper than the deepest ocean and deeper than Everest is tall. They stopped because the rock got too hot and soft.\n\nIt is still only about 1/500 of the way to the center of the Earth.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#earth #science #deepest #size #shorts',
    "tags": ['earth', 'deepest hole', 'kola superdeep borehole', 'how deep is the deepest hole', 'center of the earth', 'mariana trench', 'everest', 'size comparison', 'how big really'],
    "pinned": 'Would you look down? 👇',
}
