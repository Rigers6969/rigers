"""Inside You Lab #24 - ears popping on a plane. Checked: cabin pressure falls in the climb, trapped middle-ear air pushes the eardrum out; the Eustachian tube links the middle ear to the back of the nose and throat and is normally closed; swallowing or yawning opens it; going down the drum is pulled inward and it is often harder to clear."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-024-ears-pop"
NUM = 24
OPENING_TEMPLATE = "plane-climbs"
TITLE = ['INSIDE YOU WHEN', 'YOUR EARS POP']
TITLE_SIZE = 132
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='Your plane goes up, and your ears go pop! What just moved?', shots=[1]),
    dict(text='Air is trapped behind your eardrum. Up high, it pushes the eardrum out!', shots=[2]),
    dict(text="One tiny tube leads from your ear to your throat, and it's usually shut.", shots=[3]),
    dict(text='Swallow or yawn, and it opens. Pop! The air rushes out.', shots=[4]),
    dict(text='Going down, your eardrum gets pulled in, until you swallow again. What works for you: gum or a yawn?', shots=[5]),
]
KEYS = ['plane', 'up', 'ears', 'pop', 'moved', 'air', 'trapped', 'behind', 'eardrum', 'pushes', 'out', 'tiny', 'tube', 'ear', 'throat', 'shut', 'swallow', 'yawn', 'opens', 'rushes', 'down', 'pulled', 'in', 'gum']
PUNCH = ['pop', 'pushes', 'tube', 'opens', 'pulled']
TAIL = 0.9
INFO = {1: ('GOING UP', 'POP!', 'WHAT MOVED?', YEL, 'pop'), 2: ('TRAPPED AIR', 'PUSHES OUT', 'YOUR EARDRUM BENDS', CYA, 'pushes'), 3: ('EAR TO THROAT', 'SHUT TUBE', 'THE EUSTACHIAN TUBE', YEL, 'throat'), 4: ('SWALLOW', 'TUBE OPENS', 'THE PRESSURE IS EQUAL AGAIN', GRN, 'opens'), 5: ('GOING DOWN', 'PULLED IN', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'pulled')}
globals().update(build(INFO, {1: 'pop', 2: 'pushes', 3: 'throat', 4: 'opens', 5: 'again'}, ['pop', 'pushes', 'opens'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("pushes"), .8), ("whoosh", ctx.w("rushes"))]))

UPLOAD = {
    "title": 'Inside You When Your Ears Pop ✈️👂',
    "description": 'Up high, the air trapped behind your eardrum pushes it out. A tiny tube to your throat opens when you swallow or yawn, and the air rushes out: pop!\n\nGoing down, it works the other way around.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #ears #airplane #science #shorts',
    "tags": ['human body', 'inside your body', 'why do ears pop', 'ears pop on a plane', 'eardrum', 'eustachian tube', 'airplane ears', 'body facts', 'inside you lab'],
    "pinned": 'Gum or a yawn? 👇',
}
