"""Inside You Lab #9 - hiccups. Checked: the diaphragm twitches by itself, air rushes in, the vocal cords snap shut in about 35 ms and make the hic; triggers: eating fast, fizzy drinks;
Charles Osborne hiccupped for 68 years, 1922 to 1990 (Guinness); babies hiccup in the womb."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-009-hiccups"
NUM = 9
OPENING_TEMPLATE = "diaphragm-twitch"
TITLE = ["INSIDE YOU WHEN YOU", "GET HICCUPS"]
TITLE_SIZE = 120
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "mystery"
LOOP_TITLE = True
LINES = [
    dict(text="This muscle under your lungs just twitched, all by itself.", shots=[1]),
    dict(text="You suck in air, and your vocal cords slam shut. That's the hic!", shots=[2]),
    dict(text="It happens when you eat too fast, or drink something fizzy.", shots=[3]),
    dict(text="One man couldn't stop. He hiccupped for 68 years.", shots=[4]),
    dict(text="And you did it before you were even born.", shots=[5]),
]
KEYS = ["muscle", "lungs", "twitched", "itself", "air", "vocal", "cords", "slam", "shut", "hic", "fast", "fizzy", "one", "man", "stop", "68", "years", "before", "born"]
PUNCH = ["twitched", "shut", "fizzy", "68", "born"]
TAIL = 0.9
INFO = {1: ("THE DIAPHRAGM", "IT TWITCHES", "YOUR BREATHING MUSCLE", RED, "twitched"), 2: ("YOUR VOCAL CORDS", "HIC!", "THEY SNAP SHUT", YEL, "shut"), 3: ("A FULL STOMACH", "PUSHES UP", "RIGHT ON THAT MUSCLE", ORA, "fizzy"),
        4: ("CHARLES OSBORNE", "68 YEARS", "FROM 1922 TO 1990", YEL, "68"), 5: ("BABIES HICCUP TOO", "BEFORE BIRTH", "SUBSCRIBE, NEW ONE EVERY DAY", CYA, "before")}
globals().update(build(INFO, {1: "twitched", 2: "shut", 3: "fizzy", 4: "68", 5: "before"}, ["twitched", "shut", "68"], lambda ctx: [("whoosh", ctx.w("suck")), ("heart", ctx.w("before"), ctx.w("born") + .8, .6)]))

UPLOAD = {
    "title": "Inside You When You Get Hiccups 😳",
    "description": "A muscle twitches by itself, air rushes in and your vocal cords slam shut. That is the hic!\n\nCharles Osborne hiccupped from 1922 to 1990, a world record of 68 years.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #hiccups #anatomy #science #shorts",
    "tags": ["human body", "inside your body", "hiccups", "why do we hiccup", "diaphragm", "vocal cords", "charles osborne", "body facts", "inside you lab"],
    "pinned": "What stops your hiccups? 👇",
}
