"""Inside You Lab #11 - stomach growling. Checked: gas and fluid squeezed through stomach and gut (borborygmi); food muffles it; when empty, a cleaning wave (migrating motor complex) comes about every 90 to 120 minutes;
small and large intestine together about 7 to 8 m."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-011-stomach-growl"
NUM = 11
OPENING_TEMPLATE = "empty-stomach-squeeze"
TITLE = ["INSIDE YOU WHEN YOUR", "STOMACH GROWLS"]
TITLE_SIZE = 112
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text="Your stomach isn't angry. It's squeezing air!", shots=[1]),
    dict(text="It pushes food, gas and fluid through a tube longer than a car.", shots=[2]),
    dict(text="When it's full, the food hides the noise.", shots=[3]),
    dict(text="But when it's empty, a cleaning wave sweeps through, about every 2 hours.", shots=[4]),
    dict(text="So that growl? It's your gut taking out the trash.", shots=[5]),
]
KEYS = ["stomach", "angry", "squeezing", "air", "food", "gas", "fluid", "tube", "longer", "car", "full", "hides", "noise", "empty", "cleaning", "wave", "sweeps", "2", "hours", "growl", "gut", "trash"]
PUNCH = ["squeezing", "longer", "hides", "sweeps", "trash"]
TAIL = 0.9
INFO = {1: ("THAT SOUND IS", "TRAPPED AIR", "SQUEEZED BY MUSCLE", YEL, "air"), 2: ("YOUR GUT", "7 METERS LONG", "LONGER THAN A CAR", CYA, "longer"), 3: ("FULL STOMACH", "QUIET", "FOOD BLOCKS THE SOUND", GRN, "hides"),
        4: ("EMPTY STOMACH", "CLEANING WAVE", "ABOUT EVERY 2 HOURS", ORA, "cleaning"), 5: ("THE GROWL", "CLEANING TIME", "SUBSCRIBE, NEW ONE EVERY DAY", YEL, "trash")}
globals().update(build(INFO, {1: "squeezing", 2: "longer", 3: "hides", 4: "sweeps", 5: "trash"}, ["squeezing", "longer", "trash"], lambda ctx: [("subdrop", ctx.w("squeezing")), ("riser", ctx.w("sweeps"), .7), ("whoosh", ctx.w("sweeps"))]))

UPLOAD = {
    "title": "Inside You When Your Stomach Growls 😳",
    "description": "It is not only hunger. It is air and fluid being squeezed through a very long tube, and when you are empty, a cleaning wave comes through.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #stomach #anatomy #science #shorts",
    "tags": ["human body", "inside your body", "stomach growling", "why does my stomach growl", "hungry", "digestion", "intestines", "body facts", "inside you lab"],
    "pinned": "Has it ever growled in a quiet classroom? 👇",
}
