"""Maps Gone Wrong #14 - countries dropped on Australia at true size. Checked: 48 lower states about 8.1M km2 with lakes, Australia 7.69M km2. France (in Europe) 551k + Spain 506k + Germany 358k + Italy 302k = 1.72M, 22 percent. Bangladesh 148k km2 and about 175M people, Australia about 28M (6 times). Island of Ireland 84k km2, Tasmania 68k km2."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, GRN, ORA, RED, drop

SLUG = "maps-gone-wrong-014-usa-australia"
NUM = 14
OPENING_TEMPLATE = "country-on-australia"
TITLE = ('WHAT IF THE USA', 'LANDED ON AUSTRALIA?')
TITLE_SIZE = 104
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if the USA landed on Australia? They're almost the same size!", shots=[1]),
    dict(text='France, Spain, Germany and Italy together? Not even a quarter.', shots=[2]),
    dict(text='This tiny spot is Bangladesh. It has six times more people than all of Australia.', shots=[3]),
    dict(text='And Ireland? Just a bit bigger than Tasmania.', shots=[4]),
    dict(text='So which country should land next?', shots=[5]),
]
KEYS = ['usa', 'australia', 'almost', 'same', 'size', 'france', 'spain', 'germany', 'italy', 'quarter', 'tiny', 'bangladesh', 'six', 'times', 'people', 'ireland', 'bigger', 'tasmania', 'next']
PUNCH = ['landed', 'quarter', 'six', 'tasmania']
SHOT = {1: ("au", (0, 150), (.200, .215), "usa", (0, 0), RED, "landed", "THE USA", "WITHOUT ALASKA AND HAWAII"),
        2: ("au", (0, 150), (.215, .23), "four", (0, -100), CYA, "together", "4 COUNTRIES", "ONLY 22% OF AUSTRALIA"),
        3: ("au", (0, 0), (.24, .30), "bangladesh", (0, -150), GRN, "tiny", "BANGLADESH", "175 MILLION PEOPLE"),
        4: ("au", (1230, 1560), (.80, .90), "ireland", (1500, 1700), ORA, "ireland", "IRELAND", "84,000 KM²")}
FINALE = [("usa", RED, 330, 740, .10, -.05), ("four", CYA, 820, 740, .15, .1), ("bangladesh", GRN, 300, 1050, .42, .1), ("ireland", ORA, 800, 1050, .62, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT YOUR COUNTRY"))

UPLOAD = {
    "title": 'What If the USA Landed on Australia? 🇺🇸🇦🇺',
    "description": 'The 48 lower states and Australia are almost the same size. France, Spain, Germany and Italy together cover less than a quarter of it, and tiny Bangladesh has about six times more people.\n\nWhich country should land next? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth. The island of Ireland is shown whole.\n\n#maps #geography #usa #australia #shorts',
    "tags": ['maps', 'geography', 'true size', 'usa vs australia', 'how big is australia', 'bangladesh population', 'ireland vs tasmania', 'country size comparison', 'map facts'],
    "pinned": 'Which country should land on Australia next? 👇',
}
