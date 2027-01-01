"""How Big Really #23 - the colossal squid and its eye. Checked: eye about 27 cm across, the largest known; a football is 22 cm; heaviest specimen 495 kg; lives around Antarctica; idea (2012) that the eyes spot glowing water around diving sperm whales; first filmed alive in the deep sea in March 2025."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-023-squid-eye"
NUM = 23
OPENING_TEMPLATE = "eye-vs-football"
TITLE = ['HOW BIG IS THE', 'BIGGEST EYE REALLY?']
TITLE_SIZE = 114
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='This eye is bigger than a soccer ball!', shots=[1]),
    dict(text='It belongs to the colossal squid, deep in the sea around Antarctica.', shots=[2]),
    dict(text='The heaviest one ever caught weighed as much as 6 men!', shots=[3]),
    dict(text='Why such big eyes? Maybe to see its hunter coming in the dark. The sperm whale!', shots=[4]),
    dict(text='And nobody filmed one alive in the deep until 2025. So how big is it, really?', shots=[5]),
]
KEYS = ['eye', 'bigger', 'soccer', 'ball', 'belongs', 'colossal', 'squid', 'deep', 'sea', 'antarctica', 'heaviest', 'caught', 'weighed', '6', 'men', 'big', 'eyes', 'see', 'hunter', 'coming', 'dark', 'sperm', 'whale', 'nobody', 'filmed', 'alive', '2025', 'really']
PUNCH = ['soccer', 'squid', 'men', 'whale', '2025']
TAIL = 0.9
INFO = {1: ('THE BIGGEST EYE', '27 CM WIDE', 'A SOCCER BALL: 22 CM', YEL, 'soccer'), 2: ('COLOSSAL SQUID', 'THE DEEP SEA', 'AROUND ANTARCTICA', CYA, 'deep'), 3: ('THE HEAVIEST', '495 KG', 'LIKE 6 GROWN MEN', ORA, 'weighed'), 4: ('THE HUNTER', 'SPERM WHALE', "THE SQUID'S BIGGEST ENEMY", RED, 'sperm'), 5: ('FILMED ALIVE', 'ONLY IN 2025', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, '2025')}
globals().update(build(INFO, {1: 'soccer', 3: 'men', 4: 'sperm'}, ['soccer', 'men', 'sperm'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("sperm"), .8), ("shimmer", ctx.w("2025"))]))

UPLOAD = {
    "title": 'How Big Is the Biggest Eye REALLY? 👁️🦑',
    "description": 'The colossal squid has the biggest eye known: about 27 cm wide, bigger than a soccer ball. The heaviest one ever caught weighed 495 kg.\n\nWhy so big? One idea is that it helps the squid spot sperm whales in the dark.\n\nSimulated pictures. Sizes are the best estimates of scientists.\n\n#ocean #squid #animals #size #shorts',
    "tags": ['colossal squid', 'biggest eye', 'giant squid', 'sperm whale', 'deep sea', 'ocean animals', 'size comparison', 'sea creatures', 'how big really'],
    "pinned": 'Would you dive down there? 👇',
}
