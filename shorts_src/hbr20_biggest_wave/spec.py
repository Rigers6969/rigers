"""How Big Really #20 - the biggest wave ever recorded (Lituya Bay, Alaska, July 9, 1958). Checked: an earthquake dropped about 30 million m3 of rock into the bay, the water reached 524 m up the slope and stripped the trees; Empire State Building 381 m, 443 m with antenna; Howard Ulrich and his son rode it out in a small boat (two people on another boat died); biggest surfed wave 26.2 m, Nazare 2020."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-020-biggest-wave"
NUM = 20
OPENING_TEMPLATE = "wave-over-tower"
TITLE = ['HOW BIG WAS THE', 'BIGGEST WAVE REALLY?']
TITLE_SIZE = 108
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='The biggest wave ever reached higher than the Empire State Building!', shots=[1]),
    dict(text='Alaska, 1958. A mountainside crashed into a narrow bay.', shots=[2]),
    dict(text='The splash ripped out trees 524 meters up the slope!', shots=[3]),
    dict(text='A father and son were there in a small boat. They rode it, and lived!', shots=[4]),
    dict(text='The biggest wave ever surfed? Just 26 meters. So how big was it, really?', shots=[5]),
]
KEYS = ['biggest', 'wave', 'higher', 'empire', 'state', 'building', 'alaska', '1958', 'mountainside', 'crashed', 'bay', 'splash', 'ripped', 'trees', '524', 'meters', 'father', 'son', 'small', 'boat', 'rode', 'lived', 'surfed', '26', 'really']
PUNCH = ['higher', 'crashed', 'ripped', 'rode', '26']
TAIL = 0.9
INFO = {1: ("LITUYA BAY, ALASKA", "524 M", "HOW HIGH THE WATER GOT", CYA, "building"), 2: ("ROCK FELL IN", "30 MILLION M³", "AFTER AN EARTHQUAKE", ORA, "crashed"), 3: ("ON THE MOUNTAIN", "524 M UP", "EVERY TREE GONE", YEL, "524"), 4: ("IN A SMALL BOAT", "THEY LIVED", "A FATHER AND HIS SON", GRN, "rode"), 5: ("BIGGEST SURFED", "26 M", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "26")}
globals().update(build(INFO, {1: 'higher', 2: 'crashed', 3: 'ripped', 4: 'rode', 5: '26'}, ['higher', 'crashed', 'ripped'], lambda ctx: [("whoosh", .05), ("whoosh", ctx.w("rode")), ("riser", ctx.w("ripped"), .8), ("shimmer", ctx.w("lived"))]))

UPLOAD = {
    "title": 'How Big Was the Biggest Wave REALLY? 🌊😱',
    "description": 'In 1958 a mountainside fell into Lituya Bay in Alaska. The splash reached 524 meters up the opposite slope, higher than the Empire State Building. A father and his son rode it out in a small boat.\n\n524 m is how high the water climbed the slope, not the height of the wave at sea.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#ocean #tsunami #wave #size #shorts',
    "tags": ['ocean', 'biggest wave ever', 'lituya bay', 'megatsunami', '1958 alaska wave', 'biggest wave surfed', 'nazare', 'size comparison', 'how big really'],
    "pinned": 'Would you have stayed in the boat? 👇',
}
