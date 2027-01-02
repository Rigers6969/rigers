"""How Big Really #28 - the Great Pyramid of Giza. Checked: 146.6 m when new (about 138 today), sides about 230 m = 5.3 hectares, 7.4 soccer pitches of 105 x 68 m; Statue of Liberty 93 m with its base; about 2.3 million blocks, 2.5 t on average, a car about 1.5 t; covered in smooth white limestone; tallest building for about 3,800 years."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-028-great-pyramid"
NUM = 28
OPENING_TEMPLATE = "pyramid-vs-liberty"
TITLE = ['HOW BIG IS THE GREAT', 'PYRAMID REALLY?']
TITLE_SIZE = 108
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text='The Statue of Liberty looks tiny next to the Great Pyramid!', shots=[1]),
    dict(text='7 whole soccer fields fit under it.', shots=[2]),
    dict(text='It took over 2 million blocks. And one block weighs more than a car!', shots=[3]),
    dict(text='When it was new, it was smooth, and shining white.', shots=[4]),
    dict(text='And for almost 4 thousand years, nothing on Earth was taller. So how big is it, really?', shots=[5]),
]
KEYS = ['statue', 'liberty', 'tiny', 'next', 'great', 'pyramid', '7', 'whole', 'soccer', 'fields', 'fit', 'under', 'over', '2', 'million', 'blocks', 'one', 'block', 'weighs', 'more', 'car', 'new', 'smooth', 'shining', 'white', 'almost', '4', 'thousand', 'years', 'nothing', 'earth', 'taller', 'big', 'really']
PUNCH = ['tiny', 'fields', 'car', 'white', 'taller']
TAIL = 0.9
INFO = {1: ('WHEN IT WAS NEW', '147 METERS', 'LIBERTY: 93', YEL, 'tiny'), 2: ('IT COVERS', '7 FIELDS', 'ONE SIDE IS 230 METERS', GRN, 'fields'), 3: ('ONE BLOCK', '2.5 TONS', 'AND THERE ARE 2.3 MILLION', ORA, 'weighs'), 4: ('4,500 YEARS AGO', 'PURE WHITE', 'COVERED IN SMOOTH STONE', CYA, 'shining'), 5: ('TALLEST FOR', '3,800 YEARS', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'years')}
globals().update(build(INFO, {1: 'tiny', 2: 'fields', 3: 'weighs', 4: 'shining'}, ['tiny', 'fields', 'car'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("shining"), .8), ("shimmer", ctx.w("white"))]))

UPLOAD = {
    "title": 'How Big Is the Great Pyramid REALLY? 🔺😱',
    "description": 'The Great Pyramid was 147 meters tall, covers more than 7 soccer fields and is made of about 2.3 million blocks. It was the tallest building on Earth for about 3,800 years.\n\nWhat should we measure next? Tell me in the comments.\n\nSimplified pictures. Sizes are the best known estimates.\n\n#pyramid #egypt #history #size #shorts',
    "tags": ['great pyramid', 'pyramid of giza', 'egypt', 'how big is the pyramid', 'statue of liberty height', 'tallest building', 'ancient egypt', 'size comparison', 'how big really'],
    "pinned": 'What should we measure next? 👇',
}
