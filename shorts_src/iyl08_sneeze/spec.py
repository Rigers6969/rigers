"""Inside You Lab #8 - sneeze. Checked: measured sneeze air is about 4.5 m/s = 16 km/h (Tang 2013), not 160; the cloud can travel 7 to 8 m (Bourouiba, MIT); eyes shut by reflex."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-008-sneeze"
NUM = 8
OPENING_TEMPLATE = "dust-into-nose"
TITLE = ["INSIDE YOU WHEN YOU", "SNEEZE"]
TITLE_SIZE = 128
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="Something just touched the hairs in your nose. Your brain hits the alarm!", shots=[1]),
    dict(text="Your lungs fill up. Your eyes slam shut.", shots=[2]),
    dict(text="And boom! Thousands of tiny drops fly out.", shots=[3]),
    dict(text="The cloud can float across a whole room.", shots=[4]),
    dict(text="But 100 miles an hour? That's a myth. It's closer to 10.", shots=[5]),
]
KEYS = ["touched", "hairs", "nose", "brain", "alarm", "lungs", "eyes", "shut", "boom", "thousands", "drops", "cloud", "whole", "room", "100", "miles", "myth", "10"]
PUNCH = ["nose", "shut", "boom", "room", "myth"]
TAIL = 0.9
INFO = {1: ("SNEEZE CENTER", "ALARM!", "DEEP IN YOUR BRAIN", RED, "alarm"), 2: ("REFLEX", "EYES SHUT", "YOU DON'T DECIDE IT", CYA, "eyes"), 3: ("INSIDE THE CLOUD", "1,000s OF DROPS", "COVER YOUR NOSE!", GRN, "thousands"),
        4: ("IT CAN REACH", "8 METERS", "THAT'S 26 FEET", YEL, "cloud"), 5: ("REAL SPEED", "16 KM/H", "SUBSCRIBE, NEW ONE EVERY DAY", GRN, "closer")}
globals().update(build(INFO, {1: "nose", 2: "shut", 3: "boom", 4: "room", 5: "closer"}, ["shut", "boom", "closer"], lambda ctx: [("beep", ctx.w("alarm")), ("beep", ctx.w("alarm") + .25), ("riser", ctx.w("shut"), .8), ("whoosh", ctx.w("boom")), ("powerdown", ctx.w("closer"))]))

UPLOAD = {
    "title": "Inside You When You Sneeze 🤧😳",
    "description": "Dust touches your nose, your brain hits the alarm, your eyes slam shut and the cloud can cross a whole room.\n\nThe famous 100 miles an hour is a myth: measured sneezes are around 10 miles (16 km) an hour.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #sneeze #anatomy #science #shorts",
    "tags": ["human body", "inside your body", "sneeze", "why do we sneeze", "how fast is a sneeze", "sneeze slow motion", "anatomy", "body facts", "inside you lab"],
    "pinned": "How many times in a row do you sneeze? 👇",
}
