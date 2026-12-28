"""Maps Gone Wrong #11 - long and big countries dropped on Europe at true size. Checked: Mexico 1.96M km2; France in Europe 551k + Spain 506k + Germany 358k + Italy 302k = 1.72M.
Argentina 3,700 km from top to bottom: from Oslo it reaches the Sahara. Vietnam about 1,650 km, Italy about 1,200 km. Cuba about 1,200 km; London to Berlin 930 km."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, GRN, ORA, RED, drop

SLUG = "maps-gone-wrong-011-mexico-europe"
NUM = 11
OPENING_TEMPLATE = "country-on-europe-2"
TITLE = ('WHAT IF MEXICO', 'LANDED ON EUROPE?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if Mexico landed on Europe? It beats France, Spain, Germany and Italy together!", shots=[1]),
    dict(text="Argentina would reach from Norway to the Sahara.", shots=[2]),
    dict(text="Vietnam looks tiny? It's longer than Italy.", shots=[3]),
    dict(text="And little Cuba would reach from London past Berlin.", shots=[4]),
    dict(text="So which country should land next?", shots=[5]),
]
KEYS = ["mexico", "europe", "france", "spain", "germany", "italy", "together", "argentina", "norway", "sahara", "vietnam", "tiny", "longer", "cuba", "london", "past", "berlin", "next"]
PUNCH = ["landed", "sahara", "longer", "berlin"]
SHOT = {1: ("eu", (-150, 250), (.24, .26), "mexico", (-150, 250), GRN, "landed", "MEXICO", "BIGGER THAN ALL FOUR"),
        2: ("eu", (300, 330), (.195, .20), "argentina", (300, 640), CYA, "argentina", "ARGENTINA", "3,700 KM TOP TO BOTTOM"),
        3: ("eu", (330, 500), (.36, .40), "vietnam", (250, 560), RED, "tiny", "VIETNAM", "LONGER THAN ITALY"),
        4: ("eu", (-60, -350), (.52, .57), "cuba", (-10, -350), ORA, "cuba", "CUBA", "1,200 KM LONG")}
FINALE = [("mexico", GRN, 330, 720, .17, -.05), ("argentina", CYA, 850, 800, .11, .1), ("vietnam", RED, 300, 1010, .17, .1), ("cuba", ORA, 760, 1060, .34, -.1)]
globals().update(drop(SHOT, M, FINALE, "COMMENT YOUR COUNTRY"))


UPLOAD = {
    "title": "What If Mexico Landed on Europe? 🇲🇽🌍",
    "description": "Mexico is bigger than France, Spain, Germany and Italy together. Argentina would reach from Norway to the Sahara, and Cuba from London past Berlin.\n\nWhich country should land next? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth. France means France in Europe.\n\n#maps #geography #mexico #europe #shorts",
    "tags": ["maps", "geography", "true size", "mexico vs europe", "argentina size", "vietnam vs italy", "cuba size", "country size comparison", "map facts"],
    "pinned": "Which country should land on Europe next? 👇",
}
