"""Maps Gone Wrong #16 - things from other worlds dropped on the USA at true size. Checked: Jupiter's Great Red Spot about 14,000 km wide now (it shrinks), Earth 12,742 km; Mars's canyon Valles Marineris about 4,000 km long, up to 200 km wide, 7 km deep; Ceres 940 km (disc 0.69M km2, Texas 0.696M); Saturn's moon Enceladus 504 km, Arizona 295k km2."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import drop

SLUG = "maps-gone-wrong-016-storm-usa"
NUM = 16
OPENING_TEMPLATE = "storm-over-usa"
TITLE = ("WHAT IF JUPITER'S STORM", 'HIT THE USA?')
TITLE_SIZE = 104
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if Jupiter's storm landed on the USA? It would swallow the whole planet!", shots=[1]),
    dict(text='The giant canyon on Mars? Almost coast to coast.', shots=[2]),
    dict(text='This dwarf planet, Ceres, is the size of Texas.', shots=[3]),
    dict(text="And Saturn's moon Enceladus fits inside Arizona.", shots=[4]),
    dict(text='So what should land here next?', shots=[5]),
]
KEYS = ["jupiter's", 'storm', 'usa', 'swallow', 'whole', 'planet', 'giant', 'canyon', 'mars', 'coast', 'dwarf', 'ceres', 'size', 'texas', "saturn's", 'moon', 'enceladus', 'fits', 'inside', 'arizona', 'next']
PUNCH = ['landed', 'coast', 'texas', 'arizona']
SHOT = {1: ("us", (0, 0), (.115, .066), "spot", (0, 0), (236, 176, 120), "swallow", "RED SPOT", "WIDER THAN THE EARTH"),
        2: ("us", (-20, 60), (.190, .205), "canyon", (-20, 60), (214, 98, 48), "mars", "MARS CANYON", "4,000 KM LONG"),
        3: ("us", (-190, 750), (.38, .42), "ceres", (-190, 854), (152, 149, 146), "ceres", "CERES", "940 KM ACROSS"),
        4: ("us", (-1200, 350), (.50, .56), "enceladus", (-1344, 416), (232, 244, 250), "enceladus", "ENCELADUS", "504 KM ACROSS")}
FINALE = [("spot", (236, 176, 120), 330, 740, .030, -.05), ("canyon", (214, 98, 48), 790, 740, .105, .1), ("ceres", (152, 149, 146), 310, 1050, .26, .1), ("enceladus", (232, 244, 250), 790, 1050, .38, -.1)]
globals().update(drop(SHOT, M, FINALE, 'COMMENT WHAT IS NEXT'))

UPLOAD = {
    "title": "What If Jupiter's Storm Landed on the USA? 🌪️🇺🇸",
    "description": "Jupiter's red storm is wider than the whole Earth, the canyon on Mars would reach almost from coast to coast, Ceres is the size of Texas and Enceladus fits inside Arizona.\n\nWhat should land here next? Tell me in the comments.\n\nTrue size on an equal-area map. Simplified shapes. Map data: Natural Earth, US Census.\n\n#maps #space #jupiter #usa #shorts",
    "tags": ['maps', 'geography', 'true size', 'jupiter red spot', 'great red spot vs earth', 'mars canyon vs usa', 'ceres vs texas', 'enceladus', 'space size comparison'],
    "pinned": 'What should land on the USA next? 👇',
}
