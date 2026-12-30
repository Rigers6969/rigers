"""How Big Really #18 - the Andromeda galaxy. Checked: about 3 degrees long on the sky = 6 full Moons (0.5 degree); too faint except its middle; about 152,000 light years wide, Milky Way about 100,000; 2.5 million light years away; approaches at about 110 km/s; a merger is possible in billions of years (2025 study: about 50 percent in the next 10 billion)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-018-andromeda"
NUM = 18
OPENING_TEMPLATE = "galaxy-over-hill"
TITLE = ('HOW BIG IS THE ANDROMEDA', 'GALAXY REALLY?')
TITLE_SIZE = 84
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='This is really in your sky. A galaxy six times wider than the Moon!', shots=[1]),
    dict(text="You just can't see it, because it's too dim.", shots=[2]),
    dict(text="It's even bigger than our own galaxy. We're in this one.", shots=[3]),
    dict(text='Its light left before humans even existed. Over 2 million years ago.', shots=[4]),
    dict(text="And it's coming closer. 110 kilometers every second!", shots=[5]),
]
KEYS = ['really', 'sky', 'galaxy', 'six', '6', 'times', 'wider', 'moon', 'see', 'dim', 'bigger', 'own', 'light', 'left', 'before', 'humans', 'existed', '2', 'million', 'years', 'coming', 'closer', '110', 'kilometers', 'every', 'second']
PUNCH = ['moon', 'dim', 'bigger', 'humans', 'closer']
TAIL = 0.9
INFO = {1: ("ANDROMEDA", "6 MOONS WIDE", "ITS REAL SIZE IN THE SKY", CYA, "wider"), 2: ("TO YOUR EYES", "A FAINT SMUDGE", "ON A VERY DARK NIGHT", YEL, "dim"), 3: ("ANDROMEDA", "152,000", "LIGHT YEARS WIDE", GRN, "bigger"), 4: ("ITS LIGHT IS", "2.5M YEARS", "OLD WHEN YOU SEE IT", ORA, "humans"), 5: ("COMING AT", "110 KM/S", "BILLIONS OF YEARS AWAY, RELAX", RED, "closer")}
globals().update(build(INFO, {1: 'moon', 2: 'dim', 3: 'own', 4: 'humans', 5: 'closer'}, ['moon', 'humans', 'closer'], lambda ctx: [("shimmer", ctx.w("galaxy")), ("whoosh", ctx.w("dim")), ("riser", ctx.w("closer"), .9)]))

UPLOAD = {
    "title": 'How Big Is Andromeda in Our Sky REALLY? 🌌😳',
    "description": "The Andromeda galaxy is about six full Moons wide in our sky. It's just too dim to see. Its light is 2.5 million years old, and the galaxy is coming our way.\n\nSimulated pictures: the galaxy is brightened so you can see its size.\n\n#space #andromeda #galaxy #moon #shorts",
    "tags": ['how big', 'size comparison', 'andromeda galaxy', 'andromeda size in the sky', 'andromeda vs moon', 'galaxy size', 'milky way vs andromeda', 'space facts', 'how big really'],
    "pinned": 'Would you like to see it every night? 👇',
}
