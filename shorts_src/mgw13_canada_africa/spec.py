"""Maps Gone Wrong #13 - big-looking northern countries dropped on Africa at true size. Checked: Canada 9.98M km2 (with lakes), Africa 30.4M km2 (a third). Mongolia 1.56M, Libya 1.76M. Sweden 450k, Cameroon 475k. Spain 506k, Madagascar 587k."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, GRN, ORA, RED, drop

SLUG = "maps-gone-wrong-013-canada-africa"
NUM = 13
OPENING_TEMPLATE = "country-on-africa-2"
TITLE = ('WHAT IF CANADA', 'LANDED ON AFRICA?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='What if Canada landed on Africa? It only covers one third!', shots=[1]),
    dict(text="Mongolia looks endless? It's smaller than Libya.", shots=[2]),
    dict(text='Sweden? Smaller than Cameroon.', shots=[3]),
    dict(text='And all of Spain is smaller than Madagascar.', shots=[4]),
    dict(text='So which country should land next?', shots=[5]),
]
KEYS = ['canada', 'africa', 'only', 'one', 'third', 'mongolia', 'endless', 'smaller', 'libya', 'sweden', 'cameroon', 'spain', 'madagascar', 'next']
PUNCH = ['landed', 'libya', 'cameroon', 'madagascar']
SHOT = {1: ("af", (0, 0), (.118, .128), "canada", (150, -1000), RED, "landed", "CANADA", "ONE THIRD OF AFRICA"),
        2: ("af", (-60, -2100), (.30, .33), "mongolia", (-60, -2500), ORA, "endless", "MONGOLIA", "1.6 MILLION KM²"),
        3: ("af", (-900, -350), (.34, .38), "sweden", (-1330, -260), CYA, "sweden", "SWEDEN", "450,000 KM²"),
        4: ("af", (2750, 2350), (.40, .44), "spain", (2940, 2400), GRN, "spain", "SPAIN", "506,000 KM²")}
FINALE = [("canada", RED, 330, 740, .085, -.05), ("mongolia", ORA, 810, 740, .17, .1), ("sweden", CYA, 300, 1060, .21, .15), ("spain", GRN, 780, 1060, .33, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT YOUR COUNTRY"))

UPLOAD = {
    "title": 'What If Canada Landed on Africa? 🇨🇦🌍',
    "description": 'Canada looks as big as Africa on most maps, but it only covers about one third of it. Mongolia is smaller than Libya, Sweden is smaller than Cameroon and Spain is smaller than Madagascar.\n\nWhich country should land next? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth.\n\n#maps #geography #canada #africa #shorts',
    "tags": ['maps', 'geography', 'true size', 'canada vs africa', 'how big is africa', 'mongolia size', 'spain vs madagascar', 'country size comparison', 'map facts'],
    "pinned": 'Which country should land on Africa next? 👇',
}
