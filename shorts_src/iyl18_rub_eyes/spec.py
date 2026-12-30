"""Inside You Lab #18 - seeing lights when you rub your eyes (phosphenes). Checked: pressure on the eyeball makes cells of the retina fire, the brain reads every signal from the eye as light; astronauts see flashes with closed eyes from cosmic rays (since Apollo)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-018-rub-eyes"
NUM = 18
OPENING_TEMPLATE = "lights-behind-lids"
TITLE = ['INSIDE YOU WHEN YOU', 'RUB YOUR EYES']
TITLE_SIZE = 116
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='You rub your eyes and see lights. But there is no light in there!', shots=[1]),
    dict(text='Your finger squashes the eyeball, just a little.', shots=[2]),
    dict(text='That pushes the cells in the back, and they fire.', shots=[3]),
    dict(text='Your brain only understands light, so it paints you a show.', shots=[4]),
    dict(text='Even astronauts see flashes with their eyes closed. From space rays!', shots=[5]),
]
KEYS = ['rub', 'eyes', 'see', 'lights', 'no', 'light', 'finger', 'squashes', 'eyeball', 'pushes', 'cells', 'back', 'fire', 'brain', 'understands', 'paints', 'show', 'astronauts', 'flashes', 'closed', 'space', 'rays']
PUNCH = ['lights', 'squashes', 'fire', 'paints', 'rays']
TAIL = 0.9
INFO = {1: ("THESE LIGHTS", "AREN'T REAL", "SO WHAT ARE THEY?", YEL, "no"), 2: ("YOUR EYEBALL", "GETS SQUASHED", "PLEASE BE GENTLE", ORA, "squashes"), 3: ("LIGHT CELLS", "FALSE ALARM", "100+ MILLION OF THEM", RED, "fire"),
        4: ("YOUR BRAIN", "MAKES IT UP", "THEY'RE CALLED PHOSPHENES", CYA, "paints"), 5: ("IN SPACE", "REAL FLASHES", "SUBSCRIBE, NEW ONE EVERY DAY", GRN, "flashes")}
globals().update(build(INFO, {1: 'lights', 2: 'squashes', 3: 'fire', 4: 'paints', 5: 'flashes'}, ['lights', 'fire', 'flashes'], lambda ctx: [("shimmer", ctx.w("lights")), ("whoosh", ctx.w("squashes")), ("riser", ctx.w("paints"), .8), ("shimmer", ctx.w("flashes"))]))

UPLOAD = {
    "title": 'Inside You When You Rub Your Eyes ✨👁️',
    "description": "Rubbing squashes the eyeball a little, the light cells fire, and your brain paints a light show that isn't there. They're called phosphenes.\n\nDon't press hard: rubbing can hurt your eyes.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #eyes #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'rubbing your eyes', 'why do i see lights when i rub my eyes', 'phosphenes', 'retina', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": 'What colors do you see? 👇',
}
