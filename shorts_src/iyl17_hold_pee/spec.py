"""Inside You Lab #17 - holding your pee. Checked: a grown-up bladder holds about 400 to 500 ml and feels the first urge at about half (150 to 250 ml); an empty one is about plum to pear size, a full one about a grapefruit; inner ring muscle works by itself, the outer one is under your control; kidneys make about 1 ml a minute, a drop every few seconds."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-017-hold-pee"
NUM = 17
OPENING_TEMPLATE = "bladder-balloon"
TITLE = ['INSIDE YOU WHEN YOU', 'HOLD YOUR PEE']
TITLE_SIZE = 116
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text='You really have to pee. Your bladder is stretching like a balloon!', shots=[1]),
    dict(text="Empty, it's as small as a plum. Full, it's a grapefruit.", shots=[2]),
    dict(text="And it starts texting your brain when it's only half full.", shots=[3]),
    dict(text='Two rings of muscle hold the door. Only one listens to you.', shots=[4]),
    dict(text='But your kidneys never stop. Drop after drop after drop.', shots=[5]),
]
KEYS = ['pee', 'bladder', 'stretching', 'balloon', 'empty', 'small', 'plum', 'full', 'grapefruit', 'texting', 'brain', 'half', 'two', 'rings', 'muscle', 'door', 'listens', 'kidneys', 'never', 'stop', 'drop']
PUNCH = ['balloon', 'grapefruit', 'texting', 'listens', 'never']
TAIL = 0.9
INFO = {1: ("YOUR BLADDER", "HALF A LITER", "THAT'S ABOUT FULL", YEL, "stretching"), 2: ("FROM PLUM TO", "GRAPEFRUIT", "AND BACK AGAIN", ORA, "grapefruit"), 3: ("FIRST MESSAGE", "HALF FULL", "YOU STILL HAVE TIME", CYA, "texting"),
        4: ("THE YELLOW ONE", "OBEYS YOU", "THE BLUE ONE DOES NOT", YEL, "listens"), 5: ("YOUR KIDNEYS", "NEVER STOP", "SUBSCRIBE, NEW ONE EVERY DAY", GRN, "never")}
globals().update(build(INFO, {1: 'stretching', 2: 'grapefruit', 3: 'texting', 4: 'listens', 5: 'never'}, ['balloon', 'grapefruit', 'never'], lambda ctx: [("riser", ctx.w("balloon"), .9), ("beep", ctx.w("texting")), ("beep", ctx.w("texting") + .3), ("subdrop", ctx.w("never"))]))

UPLOAD = {
    "title": 'Inside You When You Hold Your Pee 🚽😳',
    "description": "Your bladder stretches from a plum to a grapefruit, texts your brain when it's half full, and two rings of muscle hold the door.\n\nWhen you have to go, go.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #bladder #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'holding your pee', 'bladder', 'what happens when you hold your pee', 'kidneys', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": "What's the longest you ever had to hold it? 👇",
}
