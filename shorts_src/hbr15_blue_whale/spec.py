"""How Big Really #15 - the blue whale. Checked: up to about 30 m; bus 12 m; tongue about as heavy as an elephant (2 to 4 tonnes, a female Asian or young African elephant); baby 7 m and about 2.5 t at birth, gains about 90 kg a day; a big one about 150 t = 25 elephants of 6 t; krill 1 to 6 cm."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-015-blue-whale"
NUM = 15
OPENING_TEMPLATE = "whale-two-buses"
TITLE = ('HOW BIG IS A', 'BLUE WHALE REALLY?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='A blue whale is longer than two buses!', shots=[1]),
    dict(text='Just its tongue weighs as much as an elephant.', shots=[2]),
    dict(text='Its baby gains 90 kilos. Every single day!', shots=[3]),
    dict(text="And the whole whale? That's 25 elephants.", shots=[4]),
    dict(text='And what does it eat? Tiny shrimp, smaller than your finger.', shots=[5]),
]
KEYS = ['blue', 'whale', 'longer', 'two', 'buses', 'tongue', 'weighs', 'elephant', 'baby', 'gains', '90', 'kilos', 'every', 'single', 'day', 'whole', '25', 'elephants', 'eat', 'tiny', 'shrimp', 'smaller', 'finger']
PUNCH = ['buses', 'elephant', '90', '25', 'finger']
TAIL = 0.9
INFO = {1: ("BLUE WHALE", "30 METERS", "THAT'S 100 FEET", CYA, "buses"), 2: ("ONLY THE TONGUE", "3 TONS", "LIKE AN ELEPHANT", ORA, "tongue"), 3: ("A BABY GAINS", "90 KG A DAY", "BY DRINKING MILK", GRN, "90"), 4: ("ONE BLUE WHALE", "150 TONS", "25 BIG ELEPHANTS", YEL, "25"), 5: ("ITS FOOD", "KRILL", "SUBSCRIBE FOR MORE", RED, "shrimp")}
globals().update(build(INFO, {1: 'two', 2: 'elephant', 3: '90', 4: '25', 5: 'shrimp'}, ['buses', 'elephant', '25'], lambda ctx: [("subdrop", ctx.w("whale")), ("whoosh", ctx.w("two")), ("riser", ctx.w("25"), .8)]))

UPLOAD = {
    "title": 'How Big Is a Blue Whale REALLY? 🐋😳',
    "description": 'Longer than two buses, as heavy as 25 elephants, and its tongue alone weighs as much as one. And it lives on tiny krill.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#bluewhale #ocean #animals #size #shorts',
    "tags": ['how big', 'size comparison', 'blue whale', 'biggest animal ever', 'blue whale vs bus', 'blue whale tongue', 'krill', 'ocean animals', 'how big really'],
    "pinned": 'Which animal should we measure next? 👇',
}
