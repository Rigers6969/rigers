"""How Big Really #24 - Tyrannosaurus rex. Checked: 12 to 13 m long, a city bus about 12 m; heaviest (Scotty) about 8.9 t, like 6 cars of 1.5 t; longest tooth about 30 cm with the root; arms about 1 m; T. rex lived about 66 million years ago, Stegosaurus about 150: a bigger gap than from T. rex to us."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-024-trex"
NUM = 24
OPENING_TEMPLATE = "trex-vs-bus"
TITLE = ['HOW BIG WAS', 'T. REX REALLY?']
TITLE_SIZE = 138
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='T-Rex was longer than a city bus!', shots=[1]),
    dict(text="The heaviest one we know was almost 9 tons. That's 6 cars!", shots=[2]),
    dict(text='Its biggest tooth, with the root, was as long as a ruler.', shots=[3]),
    dict(text="And the arms? Just 1 meter. They couldn't even reach its mouth!", shots=[4]),
    dict(text='T-Rex lived closer to us than to the Stegosaurus! So how big was it, really?', shots=[5]),
]
KEYS = ['t-rex', 'longer', 'city', 'bus', 'heaviest', 'almost', '9', 'tons', '6', 'cars', 'biggest', 'tooth', 'root', 'long', 'ruler', 'arms', '1', 'meter', 'reach', 'mouth', 'lived', 'closer', 'us', 'stegosaurus', 'big', 'really']
PUNCH = ['bus', 'cars', 'ruler', 'arms', 'us']
TAIL = 0.9
INFO = {1: ('T. REX', '13 METERS', 'A CITY BUS: 12', YEL, 'bus'), 2: ('THE HEAVIEST', '9 TONS', 'AS HEAVY AS 6 CARS', ORA, 'tons'), 3: ('ONE TOOTH', '30 CM', 'MOST OF IT IS ROOT', YEL, 'ruler'), 4: ('THE ARMS', '1 METER', 'ON A 13 METER BODY', RED, 'meter'), 5: ('STEGOSAURUS WAS', '80 MILLION', 'YEARS OLDER. SUBSCRIBE!', YEL, 'stegosaurus')}
globals().update(build(INFO, {1: 'bus', 2: 'cars', 3: 'ruler', 4: 'arms', 5: 'us'}, ['bus', 'cars', 'ruler'], lambda ctx: [("whoosh", .05), ("subdrop", ctx.w("longer")), ("riser", ctx.w("cars"), .8), ("shimmer", ctx.w("stegosaurus"))]))

UPLOAD = {
    "title": 'How Big Was T. rex REALLY? 🦖🚌',
    "description": 'T. rex was up to 13 meters long, longer than a city bus, and the heaviest one we know weighed almost 9 tons. Its arms were only about 1 meter.\n\nT. rex lived closer in time to us than to the Stegosaurus.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#dinosaurs #trex #animals #size #shorts',
    "tags": ['t rex', 'tyrannosaurus rex', 'how big was t rex', 'dinosaurs', 't rex vs bus', 't rex teeth', 'stegosaurus', 'size comparison', 'how big really'],
    "pinned": 'Which dinosaur should be next? 👇',
}
