"""Inside You Lab #13 - yawning. Checked: jaw opens wide with a long deep breath, about 6 s; the tubes to the ears open (pop); face muscles press the tear glands so eyes water; babies yawn in the womb (seen on ultrasound); yawning is contagious, even from reading or hearing about it; nobody knows for sure why."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-013-yawn"
NUM = 13
OPENING_TEMPLATE = "jaw-drops-open"
TITLE = ['INSIDE YOU WHEN YOU', 'YAWN']
TITLE_SIZE = 116
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Don't yawn. Too late, your jaw is already opening!", shots=[1]),
    dict(text='Your lungs pull in one giant breath, and your ears pop.', shots=[2]),
    dict(text='Your face squeezes so hard that your eyes water.', shots=[3]),
    dict(text='You did this before you were even born.', shots=[4]),
    dict(text='And it spreads just by looking. So, did you yawn?', shots=[5]),
]
KEYS = ['yawn', 'late', 'jaw', 'opening', 'lungs', 'giant', 'breath', 'ears', 'pop', 'face', 'squeezes', 'eyes', 'water', 'before', 'born', 'spreads', 'looking']
PUNCH = ['jaw', 'pop', 'water', 'born', 'spreads']
TAIL = 0.9
INFO = {1: ("YOU CAN'T STOP IT", "JAW OPENS", "IT LASTS ABOUT 6 SECONDS", YEL, "opening"), 2: ("ONE GIANT BREATH", "EARS POP", "TINY TUBES OPEN", CYA, "pop"), 3: ("SQUEEZED OUT", "TEARS", "YOU ARE NOT SAD", CYA, "water"),
        4: ("BEFORE BIRTH", "BABIES YAWN", "SEEN ON ULTRASOUND", ORA, "born"), 5: ("YAWNS ARE", "CONTAGIOUS", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "looking")}
globals().update(build(INFO, {1: 'jaw', 2: 'pop', 3: 'water', 5: 'looking'}, ['jaw', 'pop', 'born'], lambda ctx: [("whoosh", ctx.w("jaw")), ("riser", ctx.w("pop"), .9), ("shimmer", ctx.w("water"))]))

UPLOAD = {
    "title": 'Inside You When You Yawn 🥱😳',
    "description": "Your jaw drops, your lungs fill, your ears pop and your eyes water. You already did it before you were born, and it spreads just by looking.\n\nScientists still don't agree on why we yawn.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #yawn #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'yawn', 'why do we yawn', 'yawning is contagious', 'why do eyes water', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": 'Did you yawn while watching? Be honest 👇',
}
