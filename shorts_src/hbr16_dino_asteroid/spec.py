"""How Big Really #16 - the asteroid that ended the dinosaurs (Chicxulub). Checked: about 10 to 15 km across (12 used), Everest 8.85 km, planes fly at about 11 km; about 20 km/s, a rifle bullet about 0.9 to 1 km/s; crater about 180 km wide, Yucatan, 66 million years ago; Earth 12,742 km: if Earth is a basketball (24 cm) the rock is about 0.2 mm, a small grain of sand."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-016-dino-asteroid"
NUM = 16
OPENING_TEMPLATE = "mountain-falls-from-sky"
TITLE = ('HOW BIG WAS THE', 'DINO ASTEROID REALLY?')
TITLE_SIZE = 100
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='The rock that killed the dinosaurs was bigger than Mount Everest!', shots=[1]),
    dict(text='When it touched the sea, its top was still higher than planes fly.', shots=[2]),
    dict(text='And it was 20 times faster than a bullet.', shots=[3]),
    dict(text='It punched a hole 180 kilometers wide.', shots=[4]),
    dict(text='But if Earth was a basketball? This rock was a grain of sand.', shots=[5]),
]
KEYS = ['rock', 'killed', 'dinosaurs', 'bigger', 'mount', 'everest', 'touched', 'sea', 'top', 'higher', 'planes', 'fly', '20', 'times', 'faster', 'bullet', 'punched', 'hole', '180', 'kilometers', 'wide', 'earth', 'basketball', 'grain', 'sand']
PUNCH = ['everest', 'higher', 'bullet', '180', 'sand']
TAIL = 0.9
INFO = {1: ("THE ASTEROID", "12 KM WIDE", "EVEREST: 8.8 KM", ORA, "bigger"), 2: ("PLANES FLY AT", "11 KM", "ITS TOP WAS HIGHER", CYA, "higher"), 3: ("ITS SPEED", "20 KM", "EVERY SECOND", RED, "20"), 4: ("THE CRATER", "180 KM", "IT'S STILL THERE, IN MEXICO", YEL, "180"), 5: ("66 MILLION", "YEARS AGO", "SUBSCRIBE FOR MORE", GRN, "sand")}
globals().update(build(INFO, {1: 'bigger', 2: 'planes', 3: 'bullet', 4: '180', 5: 'basketball'}, ['everest', 'bullet', '180'], lambda ctx: [("subdrop", ctx.w("rock")), ("boom", ctx.w("bigger")), ("riser", ctx.w("180"), .9), ("shimmer", ctx.w("sand"))]))

UPLOAD = {
    "title": 'How Big Was the Dinosaur Asteroid REALLY? ☄️🦖',
    "description": 'About 12 kilometers wide, bigger than Everest, 20 times faster than a bullet. It left a hole 180 km wide that is still there under Mexico.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#dinosaurs #asteroid #space #size #shorts',
    "tags": ['how big', 'size comparison', 'dinosaur asteroid', 'chicxulub', 'asteroid vs everest', 'what killed the dinosaurs', 'asteroid size', 'dinosaurs', 'how big really'],
    "pinned": 'What should we measure next? 👇',
}
