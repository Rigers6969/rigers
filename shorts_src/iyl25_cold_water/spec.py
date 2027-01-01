"""Inside You Lab #25 - jumping into cold water (cold shock). Checked: an involuntary gasp, then very fast breathing; heart rate and blood pressure jump while vessels in the skin close; strongest in about the first 30 seconds and fading within a few minutes; lifeboat crews say: float first."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-025-cold-water"
NUM = 25
OPENING_TEMPLATE = "jump-in-ice-water"
TITLE = ['INSIDE YOU WHEN YOU', 'JUMP IN COLD WATER']
TITLE_SIZE = 104
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="You jump into freezing water, and you gasp. You can't stop it!", shots=[1]),
    dict(text='Your skin sends an alarm, and your lungs suck in air on their own.', shots=[2]),
    dict(text='Your heart races, and blood leaves your hands and feet to keep your middle warm.', shots=[3]),
    dict(text='The first 30 seconds are the worst. Then the shock starts to fade.', shots=[4]),
    dict(text="That's why lifeguards say float first, then swim. Would you jump in?", shots=[5]),
]
KEYS = ['jump', 'freezing', 'water', 'gasp', 'stop', 'skin', 'alarm', 'lungs', 'air', 'own', 'heart', 'races', 'blood', 'leaves', 'hands', 'feet', 'middle', 'warm', 'first', '30', 'seconds', 'worst', 'shock', 'fade', 'float', 'swim']
PUNCH = ['gasp', 'lungs', 'leaves', 'worst', 'float']
TAIL = 0.9
INFO = {1: ('COLD SHOCK', 'YOU GASP', "IT'S A REFLEX", CYA, 'gasp'), 2: ('YOUR LUNGS', 'SUCK IN AIR', 'WITHOUT ASKING YOU', CYA, 'lungs'), 3: ('THE BLOOD', 'LEAVES', 'HANDS AND FEET GO COLD', RED, 'leaves'), 4: ('THE WORST PART', '30 SECONDS', 'THEN IT FADES', GRN, 'seconds'), 5: ('TO STAY SAFE', 'FLOAT FIRST', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'float')}
globals().update(build(INFO, {1: 'gasp', 2: 'lungs', 3: 'leaves', 4: 'worst'}, ['gasp', 'leaves', 'float'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("lungs"), .6), ("shimmer", ctx.w("fade"))]))

UPLOAD = {
    "title": 'Inside You When You Jump in Cold Water 🥶🌊',
    "description": "Cold water makes you gasp, and you can't stop it. Your heart races while blood leaves your hands and feet. The first 30 seconds or so are the worst.\n\nCold shock is dangerous: never jump into cold water alone, and if you fall in, float first.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #coldwater #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'cold water shock', 'jumping in cold water', 'ice bath', 'why do you gasp', 'heart', 'body facts', 'inside you lab'],
    "pinned": 'Would you jump in? 👇',
}
