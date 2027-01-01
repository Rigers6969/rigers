"""Maps Gone Wrong #23 - whole planets and moons dropped on the USA at true size. Checked: Mars 6,779 km wide; Mercury 4,879; the 48 states about 4,500 km coast to coast; Jupiter's moon Europa 3,122; Saturn's moon Mimas 396 km, Colorado about 610 x 450 km. Marks on the discs are simplified."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, plate, poly, size

SLUG = "maps-gone-wrong-023-mars-usa"
NUM = 23
OPENING_TEMPLATE = "mars-over-usa"
TITLE = ('WHAT IF MARS', 'LANDED ON THE USA?')
TITLE_SIZE = 108
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='What if Mars landed on the USA? Goodbye, North America!', shots=[1]),
    dict(text="Mercury is a planet, but it's barely wider than the United States.", shots=[2]),
    dict(text="Jupiter's moon Europa? Coast to coast, it doesn't even fill the country.", shots=[3]),
    dict(text='And this moon, Mimas, fits inside Colorado!', shots=[4]),
    dict(text='So what should land here next?', shots=[5]),
]
KEYS = ['mars', 'usa', 'goodbye', 'north', 'america', 'mercury', 'planet', 'barely', 'wider', 'united', 'states', "jupiter's", 'moon', 'europa', 'coast', "doesn't", 'fill', 'country', 'mimas', 'fits', 'inside', 'colorado', 'next']
PUNCH = ['landed', 'mercury', 'europa', 'mimas']
SHOT = {1: ("us", (0, -100), (.095, .078), "mars", (0, -100), (206, 104, 66), "landed", "MARS", "6,779 KM WIDE"),
        2: ("us", (0, 0), (.105, .112), "mercury", (-60, 0), (158, 150, 142), "mercury", "MERCURY", "4,879 KM WIDE"),
        3: ("us", (0, -200), (.155, .170), "europa", (0, -260), (226, 214, 196), "europa", "EUROPA", "3,122 KM WIDE"),
        4: ("co", (-740, -40), (.70, .92), "mimas", (-744, -41), (172, 174, 182), "mimas", "MIMAS", "396 KM WIDE")}
FINALE = [("mars", (206, 104, 66), 330, 740, .056, -.05), ("mercury", (158, 150, 142), 790, 740, .070, .1), ("europa", (226, 214, 196), 310, 1060, .10, .1), ("mimas", (172, 174, 182), 790, 1060, .72, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT A PLANET", LABEL="AT REAL SIZE"))

UPLOAD = {
    "title": 'What If Mars Landed on the USA? 🔴🇺🇸',
    "description": "Mars would cover North America, Mercury is only a little wider than the USA, Jupiter's moon Europa is smaller than the USA, and Saturn's moon Mimas fits inside Colorado.\n\nWhat should land here next? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth, US Census.\n\n#maps #space #mars #usa #shorts",
    "tags": ['maps', 'geography', 'mars vs usa', 'how big is mars', 'mercury size', 'europa moon', 'mimas', 'space size comparison', 'true size'],
    "pinned": 'What should land on the USA next? 👇',
}
