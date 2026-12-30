"""Inside You Lab #16 - a drink going down the wrong way. Checked: the epiglottis folds over the windpipe during a swallow; talking or laughing while swallowing raises the chance of getting it wrong; the cough reflex blasts it out; about 500 to 700 swallows a day."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-016-wrong-pipe"
NUM = 16
OPENING_TEMPLATE = "drop-in-windpipe"
TITLE = ['INSIDE YOU WHEN IT GOES', 'DOWN THE WRONG PIPE']
TITLE_SIZE = 98
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text='One sip, and it went down the wrong pipe!', shots=[1]),
    dict(text='You have a tiny door over your windpipe. It shuts every time you swallow.', shots=[2]),
    dict(text='But talk while you drink, and the door is late.', shots=[3]),
    dict(text="So your lungs blast the air back out. That's the cough!", shots=[4]),
    dict(text='You swallow about 600 times a day. And it almost never misses.', shots=[5]),
]
KEYS = ['sip', 'wrong', 'pipe', 'tiny', 'door', 'windpipe', 'shuts', 'swallow', 'talk', 'drink', 'late', 'lungs', 'blast', 'air', 'cough', '600', 'times', 'day', 'never', 'misses']
PUNCH = ['wrong', 'shuts', 'late', 'blast', '600']
TAIL = 0.9
INFO = {1: ("THIS PIPE IS", "FOR AIR ONLY", "ALARM!", RED, "wrong"), 2: ("THE EPIGLOTTIS", "A TINY DOOR", "FOOD GOES BEHIND IT", YEL, "shuts"), 3: ("TALKING NEEDS", "AN OPEN DOOR", "THAT IS THE PROBLEM", ORA, "late"),
        4: ("COUGH REFLEX", "AIR BLAST", "YOU CAN'T HOLD IT BACK", CYA, "blast"), 5: ("EVERY DAY", "600 SWALLOWS", "SUBSCRIBE, NEW ONE EVERY DAY", GRN, "600")}
globals().update(build(INFO, {1: 'wrong', 2: 'shuts', 3: 'late', 4: 'blast', 5: '600'}, ['wrong', 'late', 'blast'], lambda ctx: [("beep", ctx.w("wrong")), ("beep", ctx.w("wrong") + .25), ("riser", ctx.w("blast"), .8), ("whoosh", ctx.w("blast"))]))

UPLOAD = {
    "title": 'Inside You When It Goes Down the Wrong Pipe 😳💧',
    "description": "A tiny flap covers your windpipe every time you swallow. When it's late, your lungs blast the drink back out.\n\nIf someone can't breathe, speak or cough, get emergency help right away.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #choking #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'wrong pipe', 'why do we cough when drinking', 'epiglottis', 'windpipe', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": 'Does this happen to you when you laugh? 👇',
}
