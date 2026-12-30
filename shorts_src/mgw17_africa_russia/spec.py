"""Maps Gone Wrong #17 - big places dropped on Russia at true size. Checked: Russia 17.1M km2, Africa 30.4M (1.8 times), Antarctica 14.2M, Egypt 1.0M (17 times), New Zealand 268k and the Kamchatka peninsula about 270k km2."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, GRN, ORA, RED, drop

SLUG = "maps-gone-wrong-017-africa-russia"
NUM = 17
OPENING_TEMPLATE = "continent-on-russia"
TITLE = ('WHAT IF AFRICA', 'LANDED ON RUSSIA?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if Africa landed on Russia? It's almost twice as big!", shots=[1]),
    dict(text='Antarctica? The whole frozen continent is smaller than Russia.', shots=[2]),
    dict(text='But Egypt would fit inside it 17 times.', shots=[3]),
    dict(text='And New Zealand is just as big as this little corner.', shots=[4]),
    dict(text='So what should land next?', shots=[5]),
]
KEYS = ['africa', 'russia', 'almost', 'twice', 'big', 'antarctica', 'whole', 'frozen', 'continent', 'smaller', 'egypt', 'fit', '17', 'times', 'new', 'zealand', 'little', 'corner', 'next']
PUNCH = ['landed', 'smaller', '17', 'corner']
SHOT = {1: ("ru", (0, -300), (.098, .106), "africa", (0, -300), GRN, "landed", "AFRICA", "30 MILLION KM²"),
        2: ("ru", (-100, -500), (.115, .123), "antarctica", (-100, -500), CYA, "antarctica", "ANTARCTICA", "14 MILLION KM²"),
        3: ("ru", (-300, -500), (.15, .175), "egypt", (-300, -500), ORA, "egypt", "EGYPT", "1 MILLION KM²"),
        4: ("ru", (3000, -900), (.30, .34), "newzealand", (2350, -520), RED, "zealand", "NEW ZEALAND", "SAME AS KAMCHATKA")}
FINALE = [("africa", GRN, 330, 760, .052, -.05), ("antarctica", CYA, 790, 740, .070, .1), ("egypt", ORA, 310, 1060, .22, .1), ("newzealand", RED, 790, 1050, .22, -.1)]
globals().update(drop(SHOT, M, FINALE, 'COMMENT YOUR COUNTRY'))

UPLOAD = {
    "title": 'What If Africa Landed on Russia? 🌍🇷🇺',
    "description": 'On most maps Russia looks bigger than Africa, but Africa is almost twice as big. Antarctica is smaller than Russia, Egypt fits inside it 17 times and New Zealand is as big as the Kamchatka peninsula.\n\nWhat should land next? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth.\n\n#maps #geography #africa #russia #shorts',
    "tags": ['maps', 'geography', 'true size', 'africa vs russia', 'how big is africa', 'antarctica vs russia', 'egypt size', 'country size comparison', 'map facts'],
    "pinned": 'What should land on Russia next? 👇',
}
