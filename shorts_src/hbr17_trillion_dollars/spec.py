"""How Big Really #17 - a trillion dollars in 100 dollar bills. Checked: a bill is 156 x 66.3 x 0.109 mm (1.13 cm3); 10 billion bills = 11,300 m3 = a cube of 22.4 m; a billion = 11.3 m3 = 2.24 m cube; a million = 11.3 litres (a backpack); one pile = 1,092 km high, space station about 400 km; 1 trillion seconds = 31,700 years."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-017-trillion-dollars"
NUM = 17
OPENING_TEMPLATE = "cash-cube-tiny-you"
TITLE = ('HOW BIG IS A TRILLION', 'DOLLARS REALLY?')
TITLE_SIZE = 96
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='This is a trillion dollars in cash. And that tiny dot is you!', shots=[1]),
    dict(text='A billion? Just a cube, a bit taller than you.', shots=[2]),
    dict(text='And a million fits in your backpack.', shots=[3]),
    dict(text='Stack the trillion in one pile, and it goes way past the space station.', shots=[4]),
    dict(text="Count one dollar every second, and you're done in 31 thousand years.", shots=[5]),
]
KEYS = ['trillion', 'dollars', 'cash', 'tiny', 'dot', 'you', 'billion', 'cube', 'taller', 'million', 'fits', 'backpack', 'stack', 'pile', 'past', 'space', 'station', 'count', 'one', 'dollar', 'every', 'second', 'done', '31', 'thousand', 'years']
PUNCH = ['trillion', 'taller', 'backpack', 'space', 'years']
TAIL = 0.9
INFO = {1: ("ALL IN $100 BILLS", "22 M CUBE", "LIKE A 7-FLOOR BUILDING", GRN, "cash"), 2: ("$1 BILLION", "2.2 METERS", "ONE CUBE OF CASH", CYA, "taller"), 3: ("$1 MILLION", "11 LITERS", "100 BUNDLES OF BILLS", YEL, "fits"), 4: ("ONE PILE", "1,092 KM", "SPACE STATION: 400 KM", RED, "past"), 5: ("COUNTING IT", "31,000 YEARS", "SUBSCRIBE FOR MORE", ORA, "done")}
globals().update(build(INFO, {1: 'dot', 2: 'taller', 3: 'backpack', 4: 'past', 5: 'done'}, ['trillion', 'backpack', 'past'], lambda ctx: [("subdrop", ctx.w("trillion")), ("whoosh", ctx.w("billion")), ("riser", ctx.w("past"), .9), ("shimmer", ctx.w("done"))]))

UPLOAD = {
    "title": 'How Big Is a Trillion Dollars REALLY? 💵😱',
    "description": 'In $100 bills a million fits in a backpack, a billion is a cube a bit taller than you, and a trillion is a cube as big as a 7-floor building. One pile of it would reach far past the space station.\n\nSimulated pictures.\n\n#money #trillion #size #math #shorts',
    "tags": ['how big', 'size comparison', 'trillion dollars', 'how much is a trillion', 'million vs billion vs trillion', 'one trillion dollars in cash', 'money size', 'big numbers', 'how big really'],
    "pinned": 'What would you buy first? 👇',
}
