"""Inside You Lab #10 - dizzy. Checked: three semicircular canals full of fluid; when you stop, the fluid keeps moving and bends the cupula, so the brain still feels a turn; skaters' brains learn to ignore it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-010-dizzy"
NUM = 10
OPENING_TEMPLATE = "inner-ear-3d"
TITLE = ["INSIDE YOU WHEN YOU", "GET DIZZY"]
TITLE_SIZE = 124
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Deep in your ear, there are 3 tiny loops full of fluid.", shots=[1]),
    dict(text="When you spin, the fluid starts to spin too.", shots=[2]),
    dict(text="But when you stop, it keeps going!", shots=[3]),
    dict(text="Your ears say you're turning. Your eyes say no. And the whole room goes round.", shots=[4]),
    dict(text="Skaters get dizzy too. Their brain just learned to ignore it.", shots=[5]),
]
KEYS = ["ear", "3", "tiny", "loops", "fluid", "spin", "stop", "keeps", "going", "ears", "turning", "eyes", "no", "whole", "room", "round", "skaters", "dizzy", "brain", "ignore"]
PUNCH = ["loops", "spin", "stop", "round", "ignore"]
TAIL = 0.9
INFO = {1: ("INSIDE YOUR EAR", "3 LOOPS", "THEY FEEL EVERY TURN", CYA, "loops"), 2: ("YOU SPIN", "FLUID SPINS", "IT MOVES WITH YOU", GRN, "spin"), 3: ("YOU STOPPED", "FLUID DIDN'T", "IT BENDS A TINY SENSOR", RED, "keeps"),
        4: ("EARS VS EYES", "BRAIN CONFUSED", "SO THE ROOM TURNS", YEL, "no"), 5: ("SKATERS", "TRAINED BRAIN", "SUBSCRIBE, NEW ONE EVERY DAY", CYA, "learned")}
globals().update(build(INFO, {1: "loops", 2: "spin", 3: "stop", 4: "no", 5: "ignore"}, ["stop", "no"], lambda ctx: [("shimmer", ctx.w("loops")), ("riser", ctx.w("stop"), .8), ("subdrop", ctx.w("round"))]))

UPLOAD = {
    "title": "Inside You When You Get Dizzy 😵‍💫",
    "description": "You stopped spinning, but the fluid in your ear did not. Here is why the room keeps turning.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #dizzy #anatomy #science #shorts",
    "tags": ["human body", "inside your body", "dizzy", "why do we get dizzy", "inner ear", "spinning", "balance", "figure skating", "inside you lab"],
    "pinned": "How many spins can you do before you fall? 👇",
}
