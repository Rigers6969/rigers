"""Maps Gone Wrong #19 - worlds peeled flat. Checked: Pluto 2,377 km wide, surface 17.7M km2, Russia 17.1M; Moon surface 37.9M, Africa 30.4M + Australia 7.7M; Ceres surface 2.77M, Argentina 2.78M. A peeled world is drawn as a disc of twice its radius: the same area as its whole surface."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, EDGE, GRN, INK, LAND, ORA, PUR, RED, WHITE, YEL, drop, ease, plate, poly, size

SLUG = "maps-gone-wrong-019-pluto-russia"
NUM = 19
OPENING_TEMPLATE = "pluto-over-russia"
TITLE = ('WHAT IF PLUTO', 'LANDED ON RUSSIA?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text='What if Pluto landed on Russia? A whole world, sitting on one country!', shots=[1]),
    dict(text='Now peel it like an orange. Its skin is as big as Russia!', shots=[2]),
    dict(text='Peel the Moon, and you get Africa plus Australia.', shots=[3]),
    dict(text='Peel the dwarf planet Ceres? You only get Argentina.', shots=[4]),
    dict(text='So which world should we peel next?', shots=[5]),
]
KEYS = ['pluto', 'russia', 'whole', 'world', 'one', 'country', 'peel', 'orange', 'skin', 'big', 'moon', 'africa', 'australia', 'dwarf', 'planet', 'ceres', 'only', 'argentina', 'next']
PUNCH = ['landed', 'skin', 'moon', 'argentina']
SHOT = {1: ("ru", (0, -300), (.120, .150), "pluto", (0, -250), (214, 168, 132), "landed", "PLUTO", "2,377 KM WIDE"),
        2: ("ru", (0, -300), (.125, .108), "plutoskin", (0, -300), (214, 168, 132), "peel", "ALL OF PLUTO", "17.7 MILLION KM²"),
        3: ("af", (0, 0), (.082, .090), "moonskin", (0, 0), (190, 192, 200), "moon", "ALL OF THE MOON", "38 MILLION KM²"),
        4: ("ar", (0, 0), (.20, .24), "ceresskin", (0, 0), (152, 149, 146), "ceres", "ALL OF CERES", "2.8 MILLION KM²")}
FINALE = [("pluto", (214, 168, 132), 330, 740, .16, -.05), ("moonskin", (190, 192, 200), 790, 740, .055, .1), ("ceresskin", (152, 149, 146), 310, 1050, .19, .1), ("plutoskin", (214, 168, 132), 790, 1050, .075, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT A PLANET", LABEL="AT REAL SIZE"))

UPLOAD = {
    "title": 'What If Pluto Landed on Russia? 🇷🇺🪐',
    "description": "Pluto fits on Russia, and if you peel it flat its whole surface is as big as Russia. The Moon's surface is Africa plus Australia, and Ceres is only Argentina.\n\nWhich world should we peel next? Tell me in the comments.\n\nTrue area on an equal-area map. The flat worlds are drawn as discs with the same area as their real surface; their marks are simplified. Map data: Natural Earth.\n\n#maps #space #pluto #russia #shorts",
    "tags": ['maps', 'geography', 'true size', 'pluto vs russia', 'how big is pluto', 'moon surface area', 'ceres vs argentina', 'space size comparison', 'map facts'],
    "pinned": 'Which world should we peel next? 👇',
}
