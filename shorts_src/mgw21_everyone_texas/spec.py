"""Maps Gone Wrong #21 - all 8.2 billion people in one US state. Checked: Texas land 676,600 km2 = 12,200 people per km2, New York City about 11,000; California 403,500 km2 = 20,400, Paris about 20,000; Nebraska 199,000 km2 = 41,500, Manila about 43,000 to 45,000; Rhode Island land 2,680 km2 = 3 people per square metre."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, plate, poly, size

SLUG = "maps-gone-wrong-021-everyone-texas"
NUM = 21
OPENING_TEMPLATE = "people-fill-texas"
TITLE = ('WHAT IF EVERYONE', 'LIVED IN TEXAS?')
TITLE_SIZE = 116
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='What if everyone on Earth lived in Texas? It would feel like New York City!', shots=[1]),
    dict(text='Pack us in like Paris, and we all fit in California.', shots=[2]),
    dict(text='Like Manila, one of the most crowded cities? Nebraska is enough.', shots=[3]),
    dict(text='Shoulder to shoulder, all 8 billion of us fit in Rhode Island!', shots=[4]),
    dict(text='So where should everyone live next?', shots=[5]),
]
KEYS = ['everyone', 'earth', 'texas', 'new', 'york', 'city', 'pack', 'paris', 'fit', 'california', 'manila', 'crowded', 'nebraska', 'enough', 'shoulder', 'billion', 'rhode', 'island', 'next']
PUNCH = ['texas', 'paris', 'manila', 'billion']
SHOT = {1: ("us", (-250, 760), (.36, .46), "texas", (-288, 860), (190, 60, 60), "texas", "TEXAS", "8 BILLION PEOPLE"),
        2: ("us", (-1780, -40), (.40, .50), "california", (-1918, -66), (40, 110, 190), "paris", "CALIFORNIA", "AS PACKED AS PARIS"),
        3: ("us", (-223, -270), (.55, .72), "nebraska", (-223, -289), (30, 140, 90), "manila", "NEBRASKA", "AS PACKED AS MANILA"),
        4: ("ne", (9, 0), (3.2, 5.2), "rhode", (9, 2), (130, 70, 200), "billion", "RHODE ISLAND", "3 PEOPLE PER M²")}
FINALE = [("texas", (190, 60, 60), 330, 740, .24, -.05), ("california", (40, 110, 190), 800, 740, .24, .1), ("nebraska", (30, 140, 90), 310, 1060, .40, .1), ("rhode", (130, 70, 200), 790, 1060, 2.9, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT YOUR STATE", LABEL="EVERYONE FITS IN"))

UPLOAD = {
    "title": 'What If Everyone on Earth Lived in Texas? 🤠🌍',
    "description": 'All 8 billion people would fit in Texas with about the same crowd as New York City. As packed as Paris we fit in California, as packed as Manila in Nebraska, and shoulder to shoulder in Rhode Island.\n\nWhere should everyone live next? Tell me in the comments.\n\nCalculated from land area and average city density. True size on an equal-area map. Map data: Natural Earth, US Census.\n\n#maps #geography #texas #population #shorts',
    "tags": ['maps', 'geography', 'everyone in texas', 'world population', 'population density', '8 billion people', 'how much space do humans need', 'rhode island', 'map facts'],
    "pinned": 'Would you live there? 👇',
}
