"""Inside You Lab #27 - butterflies in the stomach. Checked: fight or flight; adrenaline comes from the glands on top of the kidneys; blood is moved from the gut to the muscles; the gut's own nervous system has more than 100 million nerve cells."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-027-butterflies"
NUM = 27
OPENING_TEMPLATE = "butterflies-in-the-stomach"
TITLE = ['BUTTERFLIES IN YOUR', 'STOMACH? LOOK INSIDE']
TITLE_SIZE = 108
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="You're nervous, and it feels like butterflies are flying in your stomach!", shots=[1]),
    dict(text='Your brain sounds the alarm, and adrenaline shoots through your body.', shots=[2]),
    dict(text='Blood leaves your stomach and rushes into your muscles.', shots=[3]),
    dict(text='And your gut has over 100 million nerve cells, so you feel all of it.', shots=[4]),
    dict(text='Your body is getting ready to fight or run. What gives you butterflies?', shots=[5]),
]
KEYS = ['nervous', 'butterflies', 'flying', 'stomach', 'brain', 'alarm', 'adrenaline', 'shoots', 'body', 'blood', 'leaves', 'rushes', 'muscles', 'gut', '100', 'million', 'nerve', 'cells', 'feel', 'ready', 'fight', 'run', 'gives']
PUNCH = ['butterflies', 'adrenaline', 'muscles', 'million']
TAIL = 0.9
INFO = {1: ('YOU FEEL', 'BUTTERFLIES', 'BUT WHAT IS IT REALLY?', YEL, 'flying'), 2: ('FROM 2 TINY GLANDS', 'ADRENALINE', 'ON TOP OF YOUR KIDNEYS', ORA, 'adrenaline'), 3: ('YOUR BLOOD', 'MOVES OUT', 'FROM BELLY TO MUSCLES', RED, 'leaves'), 4: ('IN YOUR GUT', '100 MILLION', 'NERVE CELLS', YEL, 'million'), 5: ('YOUR BODY SAYS', 'GET READY', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'ready')}
globals().update(build(INFO, {1: 'butterflies', 2: 'adrenaline', 3: 'rushes', 4: 'million'}, ['butterflies', 'adrenaline', 'rushes'], lambda ctx: [("whoosh", .05), ("shimmer", ctx.w("flying")), ("riser", ctx.w("million"), .8)]))

UPLOAD = {
    "title": 'Inside You When You Get Butterflies in Your Stomach 🦋😳',
    "description": 'Nervous? Your brain sounds the alarm, adrenaline shoots through your body and blood leaves your stomach for your muscles. Your gut has over 100 million nerve cells, so you feel it.\n\nWhat gives you butterflies? Tell me in the comments.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #butterflies #nervous #science #shorts',
    "tags": ['human body', 'butterflies in stomach', 'nervous', 'adrenaline', 'fight or flight', 'gut brain', 'inside the body', 'body facts', 'science'],
    "pinned": 'What gives you butterflies? 👇',
}
