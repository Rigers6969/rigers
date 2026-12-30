"""Maps Gone Wrong #18 - European countries dropped on single US states at true size. Checked: Germany 358k km2, Texas 696k; Turkey 784k; Italy about 1,180 km long, California about 1,240 km; Poland 313k, New Mexico 315k km2."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kit"))
from maps import CYA, GRN, ORA, RED, drop

SLUG = "maps-gone-wrong-018-germany-texas"
NUM = 18
OPENING_TEMPLATE = "country-on-one-state"
TITLE = ('WHAT IF GERMANY', 'LANDED ON TEXAS?')
TITLE_SIZE = 112
HUD = HUD_LABEL = "MAPS GONE WRONG"
MOOD = "wonder"
LOOP_TITLE = True
M = json.loads((HERE / "map.json").read_text())
LINES = [
    dict(text="What if Germany landed on Texas? You'd have room for almost two!", shots=[1]),
    dict(text='Turkey? Now that one is bigger than Texas.', shots=[2]),
    dict(text='Italy is nearly as long as California.', shots=[3]),
    dict(text='And Poland is the same size as New Mexico.', shots=[4]),
    dict(text='So which country fits your state?', shots=[5]),
]
KEYS = ['germany', 'texas', 'room', 'almost', 'two', 'turkey', 'bigger', 'italy', 'nearly', 'long', 'california', 'poland', 'same', 'size', 'new', 'mexico', 'country', 'fits', 'state']
PUNCH = ['landed', 'bigger', 'california', 'mexico']
SHOT = {1: ("us", (-190, 780), (.40, .44), "germany", (-330, 830), RED, "landed", "GERMANY", "HALF OF TEXAS"),
        2: ("us", (-190, 780), (.38, .42), "turkey", (-150, 800), CYA, "turkey", "TURKEY", "784,000 KM²"),
        3: ("us", (-1850, 0), (.40, .44), "italy", (-2010, 10), GRN, "italy", "ITALY", "ABOUT 1,200 KM LONG"),
        4: ("us", (-834, 420), (.46, .52), "poland", (-834, 471), ORA, "poland", "POLAND", "313,000 KM²")}
FINALE = [("germany", RED, 330, 750, .30, -.05), ("turkey", CYA, 790, 740, .22, .1), ("italy", GRN, 310, 1060, .24, .1), ("poland", ORA, 790, 1060, .36, -.1)]
globals().update(drop(SHOT, M, FINALE, 'COMMENT YOUR STATE'))

UPLOAD = {
    "title": 'What If Germany Landed on Texas? 🇩🇪🤠',
    "description": 'Texas is almost two Germanys. Turkey is bigger than Texas, Italy is nearly as long as California and Poland is the same size as New Mexico.\n\nWhich country fits your state? Tell me in the comments.\n\nTrue size on an equal-area map. Map data: Natural Earth, US Census.\n\n#maps #geography #germany #texas #shorts',
    "tags": ['maps', 'geography', 'true size', 'germany vs texas', 'turkey vs texas', 'italy vs california', 'poland vs new mexico', 'country size comparison', 'map facts'],
    "pinned": 'Which country should land on your state? 👇',
}
