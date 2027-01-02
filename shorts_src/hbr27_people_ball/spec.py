"""How Big Really #27 - everyone in one ball. Computed: 8.2 billion people x about 50 to 60 kg at the density of water gives 0.41 to 0.49 km3, a ball 0.92 to 0.98 km wide; Burj Khalifa 828 m; Empire State Building 443 m with its tip; Grand Canyon about 4,170 km3 (US National Park Service), about 10,000 balls; all ants weigh about 20% of all people (2022 study), a ball about 58% as wide."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-027-people-ball"
NUM = 27
OPENING_TEMPLATE = "ball-of-everyone"
TITLE = ['ALL 8 BILLION PEOPLE', 'IN ONE BALL?']
TITLE_SIZE = 110
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='Put all 8 billion people into one ball, and this is it!', shots=[1]),
    dict(text="It's not even one kilometer wide. Just a bit taller than the Burj Khalifa.", shots=[2]),
    dict(text='In New York, it would be twice as tall as the Empire State Building.', shots=[3]),
    dict(text='And the Grand Canyon could hold about 10 thousand of them!', shots=[4]),
    dict(text='Now all the ants on Earth. Their ball is more than half as wide! What should we roll up next?', shots=[5]),
]
KEYS = ['8', 'billion', 'people', 'one', 'ball', 'this', 'not', 'even', 'kilometer', 'wide', 'taller', 'burj', 'khalifa', 'new', 'york', 'twice', 'empire', 'state', 'building', 'grand', 'canyon', 'hold', '10', 'thousand', 'all', 'ants', 'earth', 'more', 'half', 'roll', 'up', 'next']
PUNCH = ['this', 'khalifa', 'twice', 'hold', 'ants']
TAIL = 0.9
INFO = {1: ('EVERYONE ON EARTH', '8 BILLION', 'IN ONE BALL', YEL, 'this'), 2: ('THE BALL', 'UNDER 1 KM', 'BURJ KHALIFA: 828 M', CYA, 'khalifa'), 3: ('IN NEW YORK', '2X TALLER', 'THAN THE EMPIRE STATE', YEL, 'twice'), 4: ('THE GRAND CANYON', '10,000 BALLS', 'WOULD FIT INSIDE', ORA, 'thousand'), 5: ('ALL THE ANTS', 'HALF AS WIDE', 'SUBSCRIBE, NEW ONE EVERY DAY', RED, 'half')}
globals().update(build(INFO, {1: 'this', 2: 'burj', 3: 'twice', 4: 'thousand', 5: 'ants'}, ['khalifa', 'twice', 'hold'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("thousand"), .8), ("shimmer", ctx.w("roll"))]))

UPLOAD = {
    "title": 'All 8 Billion People in ONE Ball? 🌍⚽',
    "description": 'Everyone on Earth in one ball would be less than one kilometer wide. It is a bit taller than the Burj Khalifa, and the Grand Canyon could hold about 10,000 of them.\n\nWhat should we roll up next? Tell me in the comments.\n\nSimplified pictures. Sizes are the best known estimates.\n\n#people #size #newyork #comparison #shorts',
    "tags": ['8 billion people', 'all humans in one ball', 'human ball', 'burj khalifa', 'empire state building', 'grand canyon', 'all the ants on earth', 'size comparison', 'how big really'],
    "pinned": 'What should we roll up next? 👇',
}
