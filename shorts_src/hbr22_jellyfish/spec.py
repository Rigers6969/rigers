"""How Big Really #22 - the lion's mane jellyfish. Checked: longest specimen reported in the 1800s had tentacles of 36.6 m, longer than the longest measured blue whale (about 30 m); bell over 2 m across; up to about 1,200 tentacles; no brain, heart or bones."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-022-jellyfish"
NUM = 22
OPENING_TEMPLATE = "jellyfish-vs-whale"
TITLE = ['HOW BIG IS THE', 'BIGGEST JELLYFISH REALLY?']
TITLE_SIZE = 92
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='This jellyfish can grow longer than a blue whale!', shots=[1]),
    dict(text="The longest one on record was over 36 meters. That's a 12-floor building!", shots=[2]),
    dict(text="Its body can be over 2 meters wide. You could lie down on it. Please don't!", shots=[3]),
    dict(text='Under it hang up to 12 hundred stinging tentacles.', shots=[4]),
    dict(text='And it has no brain, no heart, and no bones. So how big is it, really?', shots=[5]),
]
KEYS = ['jellyfish', 'longer', 'blue', 'whale', 'longest', 'record', '36', 'meters', '12', 'floor', 'building', 'body', '2', 'wide', 'lie', 'down', "don't", 'hang', '12', 'hundred', 'stinging', 'tentacles', 'no', 'brain', 'heart', 'bones', 'really']
PUNCH = ['whale', 'building', 'lie', 'tentacles', 'heart']
TAIL = 0.9
INFO = {1: ("LION'S MANE JELLYFISH", 'LONGER', 'THAN A BLUE WHALE', ORA, 'whale'), 2: ('LONGEST ON RECORD', '36.6 METERS', 'TENTACLES INCLUDED', YEL, '36'), 3: ('THE BODY', '2 METERS WIDE', 'IT STINGS, STAY AWAY', ORA, 'wide'), 4: ('TENTACLES', 'UP TO 1,200', 'EVERY ONE CAN STING', RED, 'hundred'), 5: ('NO BRAIN, NO HEART', 'NO BONES', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'bones')}
globals().update(build(INFO, {1: 'whale', 2: 'building', 3: 'lie', 4: 'tentacles', 5: 'heart'}, ['whale', 'building', 'lie'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("building"), .8), ("shimmer", ctx.w("tentacles"))]))

UPLOAD = {
    "title": 'How Big Is the Biggest Jellyfish REALLY? 🪼😱',
    "description": "The lion's mane jellyfish can grow longer than a blue whale: the longest one on record was 36.6 meters with its tentacles. It has up to 1,200 of them, and no brain, no heart and no bones.\n\nThe record comes from the 1800s. Most are much smaller.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#jellyfish #ocean #animals #size #shorts",
    "tags": ['jellyfish', "lion's mane jellyfish", 'biggest jellyfish', 'blue whale', 'ocean animals', 'size comparison', 'sea creatures', 'how big really'],
    "pinned": 'Would you swim next to it? 👇',
}
