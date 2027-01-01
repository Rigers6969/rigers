"""Inside You Lab #23 - a paper cut. Checked: paper edges are rough with fibres; fingertips are packed with nerve endings; the cut is shallow, bleeds little and stays open to the air; a 2024 physics study (Technical University of Denmark) found about 0.065 mm the worst thickness, close to newspaper; thinner sheets buckle, thicker ones do not slice."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-023-paper-cut"
NUM = 23
OPENING_TEMPLATE = "paper-slices-finger"
TITLE = ['INSIDE YOU WHEN YOU', 'GET A PAPER CUT']
TITLE_SIZE = 112
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='A sheet of paper slices your finger. Ouch! Why does that hurt so much?', shots=[1]),
    dict(text='Up close, the edge of paper is a rough little saw.', shots=[2]),
    dict(text='And your fingertips are packed with nerves.', shots=[3]),
    dict(text='The cut is so shallow, it barely bleeds. So those nerves stay open to the air!', shots=[4]),
    dict(text='Scientists tested it, and the worst is about as thin as newspaper. Where was your worst one?', shots=[5]),
]
KEYS = ['paper', 'slices', 'finger', 'ouch', 'hurt', 'much', 'edge', 'rough', 'little', 'saw', 'fingertips', 'packed', 'nerves', 'cut', 'shallow', 'barely', 'bleeds', 'open', 'air', 'scientists', 'tested', 'worst', 'thin', 'newspaper']
PUNCH = ['slices', 'saw', 'nerves', 'air', 'newspaper']
TAIL = 0.9
INFO = {1: ('ONE SHEET', 'OUCH!', 'WHY SO MUCH PAIN?', RED, 'ouch'), 2: ('PAPER UP CLOSE', 'A TINY SAW', 'MADE OF WOOD FIBERS', YEL, 'saw'), 3: ('YOUR FINGERTIP', 'FULL OF NERVES', 'MORE THAN YOUR BACK OR LEG', YEL, 'packed'), 4: ('THE CUT', 'STAYS OPEN', 'AIR TOUCHES THE NERVES', RED, 'nerves'), 5: ('WORST PAPER', 'NEWSPAPER', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'newspaper')}
globals().update(build(INFO, {1: 'ouch', 2: 'saw', 3: 'packed', 4: 'nerves', 5: 'newspaper'}, ['slices', 'saw', 'air'], lambda ctx: [("whoosh", .05), ("shimmer", ctx.w("packed")), ("shimmer", ctx.w("newspaper"))]))

UPLOAD = {
    "title": 'Inside You When You Get a Paper Cut 📄😖',
    "description": 'The edge of paper is a rough little saw, and your fingertips are packed with nerves. The cut is so shallow that it barely bleeds, so the nerves stay open to the air.\n\nIn a 2024 study the worst thickness was close to newspaper.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #papercut #anatomy #science #shorts',
    "tags": ['human body', 'inside your body', 'paper cut', 'why do paper cuts hurt', 'nerves', 'fingertip', 'pain', 'body facts', 'inside you lab'],
    "pinned": 'Where was your worst paper cut? 👇',
}
