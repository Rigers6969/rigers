"""Inside You Lab #14 - the funny bone. Checked: it is the ulnar nerve, in a groove (cubital tunnel) behind the inner side of the elbow, just under the skin; a bump presses it on the bone; tingling goes to the little finger and half of the ring finger; the brain feels it in the hand."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-014-funny-bone"
NUM = 14
OPENING_TEMPLATE = "elbow-hits-table"
TITLE = ['INSIDE YOU WHEN YOU', 'HIT YOUR FUNNY BONE']
TITLE_SIZE = 104
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="Ouch! You hit your funny bone. But it isn't a bone!", shots=[1]),
    dict(text="It's a nerve, hiding right under the skin of your elbow.", shots=[2]),
    dict(text='One bump, and it gets squashed against the bone.', shots=[3]),
    dict(text='The shock shoots into your pinky, and only half of the next finger.', shots=[4]),
    dict(text='So your hand hurts, but nobody touched your hand.', shots=[5]),
]
KEYS = ['ouch', 'hit', 'funny', 'bone', 'nerve', 'hiding', 'skin', 'elbow', 'bump', 'squashed', 'shock', 'shoots', 'pinky', 'half', 'finger', 'hand', 'hurts', 'nobody', 'touched']
PUNCH = ['hit', 'nerve', 'squashed', 'pinky', 'nobody']
TAIL = 0.9
INFO = {1: ("FUNNY BONE", "NOT A BONE", "SO WHAT IS IT?", RED, "isn't"), 2: ("THE ULNAR NERVE", "A LIVE WIRE", "ALMOST NOTHING COVERS IT", YEL, "nerve"), 3: ("NERVE AGAINST BONE", "SQUASHED", "THAT IS THE ZAP", ORA, "squashed"),
        4: ("ONLY THIS SIDE", "1.5 FINGERS", "FEEL THE SHOCK", CYA, "half"), 5: ("YOUR BRAIN IS", "FOOLED", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "nobody")}
globals().update(build(INFO, {1: 'hit', 2: 'nerve', 3: 'bump', 4: 'pinky', 5: 'hand'}, ['hit', 'bump', 'nobody'], lambda ctx: [("subdrop", ctx.w("hit")), ("whoosh", ctx.w("shoots")), ("beep", ctx.w("pinky")), ("powerdown", ctx.w("nobody"))]))

UPLOAD = {
    "title": 'Inside You When You Hit Your Funny Bone ⚡😖',
    "description": "It isn't a bone at all. It's a nerve in a groove behind your elbow, and a bump squashes it. That's why your pinky and half of your ring finger buzz.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #funnybone #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'funny bone', 'why does the funny bone hurt', 'ulnar nerve', 'elbow', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": 'Funny bone or stubbed toe: what hurts more? 👇',
}
