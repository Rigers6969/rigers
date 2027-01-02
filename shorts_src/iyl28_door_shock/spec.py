"""Inside You Lab #28 - a static shock from a door knob. Checked: walking on a carpet on a dry day can charge a body to 10,000 volts or more; air breaks down at about 3,000 volts per millimetre, so a spark jumps a few millimetres before the touch; the spark lasts less than a millionth of a second and carries very little charge; the pull-back is a reflex."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-028-door-shock"
NUM = 28
OPENING_TEMPLATE = "finger-zaps-the-door"
TITLE = ['INSIDE YOU WHEN', 'A DOOR ZAPS YOU']
TITLE_SIZE = 118
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='You touch a door, and zap! That was 10 thousand volts!', shots=[1]),
    dict(text='Every step on a carpet rubs electric charge onto your body.', shots=[2]),
    dict(text='Then the spark jumps, before you even touch the metal.', shots=[3]),
    dict(text='Your nerves fire, and your arm pulls back before you can think.', shots=[4]),
    dict(text="So why are you still alive? It's over in a millionth of a second. Who will you zap next?", shots=[5]),
]
KEYS = ['touch', 'door', 'zap', '10', 'thousand', 'volts', 'every', 'step', 'carpet', 'rubs', 'electric', 'charge', 'body', 'spark', 'jumps', 'before', 'metal', 'nerves', 'fire', 'arm', 'pulls', 'back', 'think', 'still', 'alive', 'over', 'millionth', 'second', 'next']
PUNCH = ['zap', 'charge', 'jumps', 'pulls', 'millionth']
TAIL = 0.9
INFO = {1: ('ON A DRY DAY', '10,000 VOLTS', 'FROM ONE DOOR KNOB', YEL, 'volts'), 2: ('EVERY STEP', 'CHARGES YOU', 'LIKE A BATTERY', CYA, 'charge'), 3: ('IT JUMPS', '3 MILLIMETERS', 'THROUGH THE AIR', YEL, 'jumps'), 4: ('YOUR ARM', 'PULLS BACK', 'FASTER THAN A THOUGHT', RED, 'pulls'), 5: ('IT LASTS', '1 MILLIONTH', 'OF A SECOND. SUBSCRIBE!', YEL, 'millionth')}
globals().update(build(INFO, {1: 'zap', 2: 'charge', 3: 'jumps', 4: 'pulls'}, ['zap', 'jumps', 'pulls'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("jumps"), .8), ("shimmer", ctx.w("millionth"))]))

UPLOAD = {
    "title": 'Inside You When a Door Zaps You ⚡🚪',
    "description": 'Walking on a carpet charges you up like a battery. Touch a door and a spark of about 10,000 volts jumps through the air. You are fine because it is over in less than a millionth of a second.\n\nWho will you zap next? Tell me in the comments.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #static #electricity #science #shorts',
    "tags": ['human body', 'static shock', 'why do doors shock you', 'static electricity', '10000 volts', 'reflex', 'inside the body', 'body facts', 'science'],
    "pinned": 'Who will you zap next? 👇',
}
