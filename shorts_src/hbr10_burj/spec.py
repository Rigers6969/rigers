"""How Big Really #10 - Burj Khalifa. Checked: 828 m; Eiffel Tower 330 m (2.5 times); Great Pyramid 138.5 m today (6 times); the sun sets a few minutes later at the top;
Everest 8,849 m = 10.7 towers; Jeddah Tower, planned to pass 1,000 m, is being built."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-010-burj-khalifa"
NUM = 10
OPENING_TEMPLATE = "tower-in-the-clouds"
TITLE = ('HOW TALL IS THE', 'BURJ KHALIFA REALLY?')
TITLE_SIZE = 104
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="This is the tallest building on Earth. You'd need two and a half Eiffel Towers!", shots=[1]),
    dict(text="The Great Pyramid? You'd have to stack six.", shots=[2]),
    dict(text="It's so tall, you can watch the sunset, take the elevator up, and see it again.", shots=[3]),
    dict(text="But next to Everest, it's a toothpick.", shots=[4]),
    dict(text="And someone is already building a taller one.", shots=[5]),
]
KEYS = ["tallest", "building", "earth", "eiffel", "towers", "great", "pyramid", "stack", "six", "sunset", "elevator", "again", "everest", "toothpick", "already", "taller"]
PUNCH = ["eiffel", "six", "again", "everest", "taller"]
TAIL = 0.9
INFO = {1: ("BURJ KHALIFA", "828 M", "2.5 EIFFEL TOWERS", CYA, "eiffel"), 2: ("GREAT PYRAMID", "138 M", "SIX IN A STACK", YEL, "six"),
        3: ("THE SAME EVENING", "TWO SUNSETS", "A FEW MINUTES APART", ORA, "again"), 4: ("EVEREST", "8,849 M", "ALMOST 11 TOWERS", CYA, "everest"),
        5: ("JEDDAH TOWER", "1,000+ M", "SUBSCRIBE FOR MORE", GRN, "taller")}
globals().update(build(INFO, {1: "eiffel", 2: "six", 3: "elevator", 4: "everest", 5: "taller"}, ["eiffel", "six", "everest", "taller"], lambda ctx: [("riser", ctx.w("again"), .9), ("shimmer", ctx.w("again"))]))

UPLOAD = {
    "title": "How Tall Is the Burj Khalifa REALLY? 🏙️😱",
    "description": "Two and a half Eiffel Towers, six Great Pyramids, and two sunsets in one evening. But next to Everest it's a toothpick.\n\nHeights are to scale in each picture. The Jeddah Tower, planned to be over 1,000 m tall, is being built in Saudi Arabia.\n\n#burjkhalifa #buildings #dubai #sizecomparison #shorts",
    "tags": ["burj khalifa", "tallest building in the world", "burj khalifa vs eiffel tower", "great pyramid height", "building size comparison", "jeddah tower", "everest", "size comparison"],
    "pinned": "Would you go to the top? 👇",
}
