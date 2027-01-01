"""How Big Really #25 - Titanic against a modern cruise ship. Checked: Titanic 269 m, 46,328 gross tons, biggest ship in the world in 1912; Icon of the Seas about 365 m, 248,663 gross tons (5.4 times); Titanic's outer propellers about 7.2 m wide; wreck at about 3,800 m. Ships are simplified drawings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-025-titanic"
NUM = 25
OPENING_TEMPLATE = "titanic-vs-cruise-ship"
TITLE = ['HOW BIG WAS THE', 'TITANIC REALLY?']
TITLE_SIZE = 124
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='Titanic was the biggest ship in the world. Now look at a cruise ship today!', shots=[1]),
    dict(text='Titanic was 269 meters long. Icon of the Seas? 365!', shots=[2]),
    dict(text='And inside, it has room for 5 Titanics!', shots=[3]),
    dict(text="But Titanic's propellers were huge too: 4 times taller than you.", shots=[4]),
    dict(text='Today it lies almost 4 kilometers down. So how big was it, really?', shots=[5]),
]
KEYS = ['titanic', 'biggest', 'ship', 'world', 'look', 'cruise', 'today', '269', 'meters', 'long', 'icon', 'seas', '365', 'inside', 'room', '5', 'titanics', 'propellers', 'huge', '4', 'times', 'taller', 'lies', 'almost', 'kilometers', 'down', 'really']
PUNCH = ['cruise', 'icon', '5', 'taller', 'down']
TAIL = 0.9
INFO = {1: ('BIGGEST SHIP OF 1912', 'TITANIC', 'IN FRONT, AT REAL SIZE', YEL, 'cruise'), 2: ('ICON OF THE SEAS', '365 METERS', 'TITANIC: 269', CYA, '365'), 3: ('SPACE INSIDE', '5 TITANICS', 'IN GROSS TONS', YEL, 'titanics'), 4: ('ONE PROPELLER', '7 METERS', 'IT HAD TWO LIKE THIS', ORA, 'huge'), 5: ('THE WRECK', '3,800 M DEEP', 'SUBSCRIBE, NEW ONE EVERY DAY', CYA, 'kilometers')}
globals().update(build(INFO, {1: 'cruise', 2: 'icon', 3: 'titanics', 4: 'taller'}, ['cruise', 'icon', 'titanics'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("titanics"), .8), ("subdrop", ctx.w("lies"))]))

UPLOAD = {
    "title": 'How Big Was the Titanic REALLY? 🚢😱',
    "description": "In 1912 Titanic was the biggest ship in the world: 269 meters. Icon of the Seas is about 365 meters, and inside it is about 5 times bigger.\n\nTitanic's side propellers were about 7 meters wide.\n\nSimplified drawings. Sizes are from public ship records.\n\n#titanic #ships #history #size #shorts",
    "tags": ['titanic', 'how big was the titanic', 'titanic vs cruise ship', 'icon of the seas', 'biggest ship', 'ships', 'titanic wreck', 'size comparison', 'how big really'],
    "pinned": 'Would you sail on the new one? 👇',
}
