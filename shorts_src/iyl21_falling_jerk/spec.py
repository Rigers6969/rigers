"""Inside You Lab #21 - the jerk when you fall asleep (hypnic jerk). Checked: up to 70% of people report it; muscles relax as sleep starts; one theory is that the brain misreads this as falling; often comes with a feeling of falling."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-021-falling-jerk"
NUM = 21
OPENING_TEMPLATE = "falling-into-sleep"
TITLE = ['INSIDE YOU WHEN YOU', 'FALL IN YOUR SLEEP']
TITLE_SIZE = 108
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="You're almost asleep, and then you fall. Your whole body jerks!", shots=[1]),
    dict(text='As you drift off, your muscles switch off, one by one.', shots=[2]),
    dict(text="Your brain may think you're really falling!", shots=[3]),
    dict(text='So it fires one big shock to every muscle.', shots=[4]),
    dict(text='Up to 7 in 10 people get this. Did you ever kick the bed?', shots=[5]),
]
KEYS = ['asleep', 'fall', 'whole', 'body', 'jerks', 'drift', 'muscles', 'switch', 'off', 'brain', 'think', 'really', 'falling', 'fires', 'big', 'shock', 'every', 'muscle', '7', '10', 'people', 'kick', 'bed']
PUNCH = ['jerks', 'switch', 'falling', 'shock', 'kick']
TAIL = 0.9
INFO = {1: ("ALMOST ASLEEP", "YOU FALL", "BUT YOU'RE IN BED", CYA, "fall"), 2: ("YOUR MUSCLES", "SWITCH OFF", "SLEEP IS STARTING", CYA, "switch"), 3: ("YOUR BRAIN", "PANICS", "ONE POPULAR THEORY", RED, "falling"),
        4: ("WAKE-UP SHOCK", "FULL BODY", "IT'S CALLED A HYPNIC JERK", YEL, "shock"), 5: ("IT HAPPENS TO", "7 IN 10", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "people")}
globals().update(build(INFO, {1: 'jerks', 2: 'switch', 3: 'falling', 4: 'shock', 5: 'kick'}, ['jerks', 'shock', 'kick'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("falling"), .8), ("whoosh", ctx.w("kick"))]))

UPLOAD = {
    "title": 'Inside You When You Fall in Your Sleep 😴⚡',
    "description": "As you drift off, your muscles switch off. Your brain may read that as falling, so it shocks your whole body awake. It's called a hypnic jerk, and up to 7 in 10 people get it.\n\nIt's normal. Why it happens is still a theory.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #sleep #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'hypnic jerk', 'falling in your sleep', 'why do i jerk when falling asleep', 'sleep facts', 'brain', 'body facts', 'inside you lab'],
    "pinned": 'Did you ever kick the bed? 👇',
}
