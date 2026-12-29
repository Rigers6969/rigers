"""Inside You Lab #12 - holding in a fart. Checked: gut gas is swallowed air plus gas made by gut bacteria; closing the ring muscle (sphincter) sends it back up the rectum; part of the gas is absorbed into the blood and breathed out (the basis of hydrogen breath tests); about 14 times a day is normal (10 to 20)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-012-hold-fart"
NUM = 12
OPENING_TEMPLATE = "gas-hits-the-gate"
TITLE = ['INSIDE YOU WHEN YOU', 'HOLD IN A FART']
TITLE_SIZE = 116
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="You're holding in a fart. So where does it go?", shots=[1]),
    dict(text='Trillions of tiny bacteria made that gas from your lunch.', shots=[2]),
    dict(text='You squeeze a ring of muscle shut, and the gas slides back up.', shots=[3]),
    dict(text='Then some of it leaks into your blood, and you breathe it out!', shots=[4]),
    dict(text='The rest just waits. Everybody passes gas, about 14 times a day.', shots=[5]),
]
KEYS = ['holding', 'fart', 'where', 'trillions', 'bacteria', 'gas', 'lunch', 'squeeze', 'ring', 'muscle', 'shut', 'slides', 'back', 'leaks', 'blood', 'breathe', 'everybody', '14', 'times', 'day']
PUNCH = ['fart', 'bacteria', 'slides', 'breathe', '14']
TAIL = 0.9
INFO = {1: ("THE GATE IS", "CLOSED", "FOR NOW", RED, "where"), 2: ("GUT BACTERIA", "TRILLIONS", "THEY EAT WHAT YOU EAT", GRN, "trillions"), 3: ("THE GAS GOES", "BACK UP", "NOBODY HEARD IT", YEL, "slides"),
        4: ("GUT, BLOOD, LUNGS", "OUT YOUR MOUTH", "ONLY A LITTLE OF IT", GRN, "breathe"), 5: ("TOTALLY NORMAL", "14 A DAY", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "14")}
globals().update(build(INFO, {1: 'fart', 3: 'shut', 4: 'breathe', 5: '14'}, ['fart', 'breathe', '14'], lambda ctx: [("subdrop", ctx.w("fart")), ("riser", ctx.w("slides"), .7), ("whoosh", ctx.w("breathe"))]))

UPLOAD = {
    "title": 'Inside You When You Hold In a Fart 💨😳',
    "description": 'Bacteria make the gas, a ring of muscle holds it back, and some of it ends up in your blood and leaves with your breath.\n\nPassing gas around 14 times a day is normal.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #digestion #anatomy #science #shorts',
    "tags": ['human body', 'inside your body', 'holding in a fart', 'where does gas go', 'gut bacteria', 'why do we fart', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": 'Be honest: are you holding one in right now? 👇',
}
