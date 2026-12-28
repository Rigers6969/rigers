"""How Big Really #9 - Saturn's rings. Checked: main rings about 273,600 km across, the Moon is 384,400 km away (71%). Mostly about 10 m thick. Water ice pieces from dust to house size.
NASA study (2018): the rings rain into Saturn and could be gone in 100 to 300 million years."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-009-saturn-rings"
NUM = 9
OPENING_TEMPLATE = "rings-next-to-earth"
TITLE = ('HOW BIG ARE', "SATURN'S RINGS?")
TITLE_SIZE = 122
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Put Saturn's rings next to Earth, and they'd reach most of the way to the Moon.", shots=[1]),
    dict(text="But turn them sideways. In most places they're only 10 meters thick!", shots=[2]),
    dict(text="That's because they're not solid. They're billions of pieces of ice.", shots=[3]),
    dict(text="Some are like sand. Some are as big as your house.", shots=[4]),
    dict(text="And one day, they'll be gone.", shots=[5]),
]
KEYS = ["saturn's", "rings", "earth", "moon", "sideways", "10", "meters", "thick", "solid", "billions", "ice", "sand", "house", "one", "day", "gone"]
PUNCH = ["moon", "10", "ice", "house", "gone"]
TAIL = 0.9
INFO = {1: ("SATURN'S RINGS", "273,000 KM", "THE MOON IS 384,000 KM AWAY", YEL, "moon"), 2: ("HOW THICK?", "10 METERS", "IN MOST PLACES", RED, "10"),
        3: ("NOT SOLID", "PIECES OF ICE", "BILLIONS OF THEM", CYA, "ice"), 4: ("THE BIG ONES", "HOUSE SIZE", "THE SMALL ONES ARE DUST", ORA, "house"),
        5: ("GONE IN ABOUT", "100 MILLION YRS", "SUBSCRIBE BEFORE THAT", YEL, "gone")}
globals().update(build(INFO, {1: "moon", 2: "10", 3: "ice", 4: "house", 5: "gone"}, ["moon", "10", "house", "gone"], lambda ctx: [("riser", ctx.w("10"), .8), ("shimmer", ctx.w("ice")), ("powerdown", ctx.w("gone"))]))

UPLOAD = {
    "title": "How Big Are Saturn's Rings REALLY? 🪐😨",
    "description": "They would reach most of the way from Earth to the Moon, but in most places they are only about 10 meters thick. And they are slowly disappearing.\n\nScientists think the rings could be gone in 100 to 300 million years. Simulated pictures.\n\n#saturn #space #planets #solarsystem #shorts",
    "tags": ["saturn", "saturn rings", "how big are saturn's rings", "how thick are saturn's rings", "planet size comparison", "saturn vs earth", "space facts", "size comparison"],
    "pinned": "Did you know they are only 10 meters thick? 👇",
}
