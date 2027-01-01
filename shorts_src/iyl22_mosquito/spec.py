"""Inside You Lab #22 - a mosquito bite. Checked: the mouthparts hold six needles (two with teeth that cut, two that hold the tissue, one that spits, one that drinks); the spit stops clotting; the itch is histamine from your own immune system; only females bite."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-022-mosquito"
NUM = 22
OPENING_TEMPLATE = "mosquito-lands"
TITLE = ['INSIDE YOU WHEN', 'A MOSQUITO BITES']
TITLE_SIZE = 118
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="A mosquito bites you. And it's not one needle, it's six!", shots=[1]),
    dict(text='Two cut, two hold the hole open, one spits, and one drinks.', shots=[2]),
    dict(text='The spit stops your blood from clotting, so she can keep drinking.', shots=[3]),
    dict(text="Then your body attacks the spit. That's the itchy bump!", shots=[4]),
    dict(text='Only the females bite. What do you do to stop the itch?', shots=[5]),
]
KEYS = ['mosquito', 'bites', 'needle', 'six', 'cut', 'hold', 'open', 'spits', 'drinks', 'spit', 'stops', 'blood', 'clotting', 'body', 'attacks', 'itchy', 'bump', 'only', 'females', 'bite', 'stop', 'itch']
PUNCH = ['six', 'drinks', 'clotting', 'bump', 'females']
TAIL = 0.9
INFO = {1: ('IN ONE MOUTH', '6 NEEDLES', 'THINNER THAN A HAIR', YEL, 'six'), 2: ('2 SAW, 2 HOLD', '1 SPITS', 'AND 1 DRINKS YOUR BLOOD', GRN, 'spits'), 3: ('HER SPIT', 'NO CLOTS', 'YOUR BLOOD KEEPS FLOWING', GRN, 'stops'), 4: ('THE ITCH IS', 'YOUR BODY', 'FIGHTING HER SPIT', ORA, 'attacks'), 5: ('WHO BITES?', 'ONLY FEMALES', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'females')}
globals().update(build(INFO, {1: 'six', 2: 'spits', 3: 'stops', 4: 'attacks'}, ['bites', 'spits', 'bump'], lambda ctx: [("whoosh", .05), ("shimmer", ctx.w("spit")), ("whoosh", ctx.w("females"))]))

UPLOAD = {
    "title": 'Inside You When a Mosquito Bites 🦟😱',
    "description": "A mosquito's mouth hides six needles. Two cut, two hold the hole open, one spits and one drinks. The itchy bump is your own body fighting her spit.\n\nOnly females bite: they need blood to make eggs.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #mosquito #biology #science #shorts",
    "tags": ['human body', 'inside your body', 'mosquito bite', 'why do mosquito bites itch', 'mosquito needles', 'how mosquitoes bite', 'histamine', 'body facts', 'inside you lab'],
    "pinned": 'What do you do to stop the itch? 👇',
}
