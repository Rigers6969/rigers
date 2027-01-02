"""Inside You Lab #26 - a burp. Checked: gas is swallowed air plus gas from fizzy drinks; a stretched stomach makes the ring muscle at its top relax; the gas shakes the upper ring muscle of the food pipe, which makes the sound; without gravity gas and food do not separate, so astronauts get wet burps; some people cannot burp at all (R-CPD)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-026-burp"
NUM = 26
OPENING_TEMPLATE = "soda-fills-the-stomach"
TITLE = ['INSIDE YOU WHEN', 'YOU BURP']
TITLE_SIZE = 128
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='You drink a soda, and your stomach fills up with gas!', shots=[1]),
    dict(text='It stretches like a balloon, until a gate at the top pops open.', shots=[2]),
    dict(text="The gas shoots up your throat and shakes a ring of muscle. That's the sound!", shots=[3]),
    dict(text="In space, gas doesn't float up. So astronauts get wet burps!", shots=[4]),
    dict(text="And some people can't burp at all. Can you burp on command?", shots=[5]),
]
KEYS = ['soda', 'stomach', 'fills', 'gas', 'stretches', 'balloon', 'gate', 'top', 'pops', 'open', 'shoots', 'up', 'throat', 'shakes', 'ring', 'muscle', 'sound', 'space', "doesn't", 'float', 'astronauts', 'wet', 'burps', 'some', 'people', "can't", 'burp', 'command']
PUNCH = ['fills', 'pops', 'shakes', 'wet']
TAIL = 0.9
INFO = {1: ('SODA + AIR', 'GAS', 'LOOKING FOR A WAY OUT', YEL, 'fills'), 2: ('THE GATE', 'POPS OPEN', 'AT THE TOP OF YOUR STOMACH', ORA, 'pops'), 3: ('THE SOUND IS', 'A SHAKING RING', 'AT THE TOP OF YOUR THROAT', YEL, 'shakes'), 4: ('IN SPACE', 'WET BURPS', 'FOOD COMES UP TOO', GRN, 'wet'), 5: ('SOME PEOPLE', 'NEVER BURP', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, "can't")}
globals().update(build(INFO, {1: 'fills', 2: 'pops', 3: 'shakes', 4: 'wet', 5: 'command'}, ['pops', 'shakes', 'wet'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("pops"), .8), ("shimmer", ctx.w("command"))]))

UPLOAD = {
    "title": 'Inside You When You Burp 🥤😮',
    "description": 'Soda and swallowed air fill your stomach with gas. A gate at the top pops open and the gas shakes a ring of muscle in your throat: that is the sound.\n\nCan you burp on command? Tell me in the comments.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #burp #stomach #science #shorts',
    "tags": ['human body', 'why do we burp', 'burp', 'stomach', 'inside the body', 'astronauts burp', 'body facts', 'biology', 'science'],
    "pinned": 'Can you burp on command? 👇',
}
