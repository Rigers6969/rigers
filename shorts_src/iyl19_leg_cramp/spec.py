"""Inside You Lab #19 - a calf cramp at night. Checked: up to 60% of adults report night leg cramps (AAFP); most likely the motor nerves fire on their own at a high rate, the exact cause is not known; stretching the calf (toes toward the shin) stops it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-019-leg-cramp"
NUM = 19
OPENING_TEMPLATE = "leg-turns-to-stone"
TITLE = ['INSIDE YOU WHEN', 'YOUR LEG CRAMPS']
TITLE_SIZE = 112
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="You're fast asleep, and suddenly your leg turns to stone!", shots=[1]),
    dict(text='Doctors think the nerves start firing on their own.', shots=[2]),
    dict(text="The muscle squeezes, and it can't let go.", shots=[3]),
    dict(text='Quick fix: pull your toes up. That unlocks it!', shots=[4]),
    dict(text='Up to 6 in 10 adults get this at night. Did it ever wake you?', shots=[5]),
]
KEYS = ['asleep', 'suddenly', 'leg', 'stone', 'nerves', 'firing', 'own', 'muscle', 'squeezes', "can't", 'let', 'go', 'fix', 'pull', 'toes', 'unlocks', '6', '10', 'adults', 'night', 'wake']
PUNCH = ['stone', 'firing', 'squeezes', 'toes', 'adults']
TAIL = 0.9
INFO = {1: ("A NIGHT CRAMP", "ROCK HARD", "YOUR CALF MUSCLE LOCKS", RED, "stone"), 2: ("THE NERVES", "MISFIRE", "NOBODY IS 100% SURE WHY", YEL, "firing"), 3: ("INSIDE THE MUSCLE", "LOCKED", "TINY RODS HOLD ON TIGHT", ORA, "squeezes"),
        4: ("QUICK FIX", "TOES UP", "HOLD IT, DON'T BOUNCE", GRN, "pull"), 5: ("NIGHT CRAMPS HIT", "6 IN 10", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "adults")}
globals().update(build(INFO, {1: 'stone', 2: 'firing', 3: 'squeezes', 4: 'pull'}, ['stone', 'firing', 'squeezes'], lambda ctx: [("whoosh", ctx.w("pull")), ("riser", ctx.w("squeezes"), .8), ("shimmer", ctx.w("unlocks"))]))

UPLOAD = {
    "title": 'Inside You When Your Leg Cramps at Night 🦵⚡',
    "description": "Your calf turns rock hard because the nerves keep firing and the muscle can't let go. Pull your toes up toward your shin and it unlocks.\n\nDoctors still aren't fully sure why night cramps happen. If you get them often, ask one.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #legcramp #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'leg cramp', 'charley horse', 'why do legs cramp at night', 'calf cramp fix', 'muscle', 'body facts', 'inside you lab'],
    "pinned": 'Did a cramp ever wake you up? 👇',
}
