"""Inside You Lab #20 - crying. Checked: the lacrimal gland sits above the outer corner of each eye; tears drain through small ducts into the nose; the lump in the throat is the glottis held open under stress while you try to swallow; emotional tears are known only in humans."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-020-cry"
NUM = 20
OPENING_TEMPLATE = "eyes-flood"
TITLE = ['INSIDE YOU WHEN', 'YOU CRY']
TITLE_SIZE = 140
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='You start to cry, and your eyes flood. Where does it all come from?', shots=[1]),
    dict(text='A little gland above each eye opens like a tap.', shots=[2]),
    dict(text="Extra tears drain into your nose. That's why it runs!", shots=[3]),
    dict(text="That lump in your throat? It's your throat trying to stay open.", shots=[4]),
    dict(text='As far as we know, only humans cry from feelings. When did you last cry?', shots=[5]),
]
KEYS = ['cry', 'eyes', 'flood', 'come', 'from', 'gland', 'above', 'eye', 'tap', 'extra', 'tears', 'drain', 'nose', 'runs', 'lump', 'throat', 'stay', 'open', 'only', 'humans', 'feelings', 'last']
PUNCH = ['flood', 'tap', 'nose', 'lump', 'humans']
TAIL = 0.9
INFO = {1: ("YOUR EYES", "FLOOD", "SO WHERE IS THE TAP?", CYA, "flood"), 2: ("TEAR GLAND", "TURNED ON", "ONE ABOVE EACH EYE", CYA, "tap"), 3: ("TEARS GO INTO", "YOUR NOSE", "THROUGH TINY PIPES", YEL, "nose"),
        4: ("LUMP IN THE THROAT", "HELD OPEN", "SO YOU GET MORE AIR", ORA, "trying"), 5: ("SAD TEARS", "ONLY HUMANS", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "humans")}
globals().update(build(INFO, {1: 'flood', 2: 'tap', 3: 'drain', 4: 'trying'}, ['flood', 'tap', 'nose'], lambda ctx: [("whoosh", ctx.w("tap")), ("shimmer", ctx.w("flood")), ("shimmer", ctx.w("humans"))]))

UPLOAD = {
    "title": 'Inside You When You Cry 😭💧',
    "description": "A gland above each eye opens like a tap, the extra tears drain into your nose, and your throat fights to stay open. That's the lump you feel.\n\nAs far as scientists know, only humans cry from feelings.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #crying #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'why do we cry', 'crying', 'lump in throat', 'why does my nose run when i cry', 'tears', 'body facts', 'inside you lab'],
    "pinned": 'When did you last cry? 👇',
}
