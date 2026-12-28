"""Maps Gone Wrong #8 - countries dropped on the USA at true size. Checked (km2): China 9.6M, the 48 lower states 8.1M. Algeria 2.38M = 3.4 times Texas (696k).
New Zealand 1,440 km tall here, Seattle to San Diego 1,730 km. United Kingdom 244k, Oregon 255k."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, GRN, ORA, RED, drop

SLUG = "maps-gone-wrong-008-china-usa"
NUM = 8
OPENING_TEMPLATE = "country-on-usa"
TITLE = ('WHAT IF CHINA', 'LANDED ON THE USA?')
TITLE_SIZE = 108
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if China landed on the USA? It would cover almost everything!", shots=[1]),
    dict(text="Algeria? You could fit three Texases inside it.", shots=[2]),
    dict(text="New Zealand would cover most of the West Coast.", shots=[3]),
    dict(text="But the whole UK? Smaller than Oregon.", shots=[4]),
    dict(text="So which country should land next?", shots=[5]),
]
KEYS = ["china", "usa", "everything", "algeria", "three", "texases", "inside", "zealand", "west", "coast", "whole", "uk", "smaller", "oregon", "next"]
PUNCH = ["landed", "three", "coast", "smaller"]
SHOT = {1: ("us", (-20, 200), (.185, .20), "china", (-20, 60), RED, "landed", "CHINA", "BIGGER THAN 48 STATES"),
        2: ("us", (-150, 500), (.27, .30), "algeria", (-190, 700), GRN, "algeria", "ALGERIA", "3.4 TIMES TEXAS"),
        3: ("us", (-1500, -150), (.32, .35), "newzealand", (-1960, -330), CYA, "cover", "NEW ZEALAND", "1,400 KM TOP TO BOTTOM"),
        4: ("us", (-1600, -650), (.40, .44), "uk", (-1800, -790), ORA, "uk", "THE WHOLE UK", "SMALLER THAN OREGON")}
FINALE = [("china", RED, 330, 740, .115, -.05), ("algeria", GRN, 830, 730, .17, .1), ("newzealand", CYA, 300, 1010, .22, .1), ("uk", ORA, 800, 1010, .26, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT YOUR COUNTRY"))


UPLOAD = {
    "title": "What If China Landed on the USA? 🇨🇳🇺🇸",
    "description": "China is bigger than the 48 lower states, Algeria is more than 3 times the size of Texas, and the whole UK is smaller than Oregon. Here they are, dropped at their real size.\n\nWhich country should land next? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth, US Census.\n\n#maps #geography #china #usa #shorts",
    "tags": ["maps", "geography", "true size", "china vs usa", "algeria vs texas", "new zealand size", "uk vs oregon", "country size comparison", "map facts"],
    "pinned": "Which country should land on the USA next? 👇",
}
