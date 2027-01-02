"""How Big Really #26 - Quetzalcoatlus northropi. Checked: wings about 10 to 11 m (an F-16 is about 10 m); about as tall as a giraffe when standing (around 5 m); most estimates 200 to 250 kg; probably walked on folded wings, hunted small animals on the ground and took off by vaulting with its arms; a pterosaur, not a dinosaur; lived about 68 million years ago."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-026-quetzalcoatlus"
NUM = 26
OPENING_TEMPLATE = "flyer-vs-giraffe"
TITLE = ['HOW BIG WAS THE', 'BIGGEST FLYER REALLY?']
TITLE_SIZE = 104
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "dark"
LOOP_TITLE = True
LINES = [
    dict(text='This animal could really fly. And it was as tall as a giraffe!', shots=[1]),
    dict(text='Its wings were 10 meters wide, like a fighter jet!', shots=[2]),
    dict(text='It walked on its wings, and could swallow a baby dinosaur whole.', shots=[3]),
    dict(text='It weighed over 200 kilos. And it still jumped into the sky!', shots=[4]),
    dict(text="It's called Quetzalcoatlus, and it's not even a dinosaur. Would you ride it?", shots=[5]),
]
KEYS = ['animal', 'really', 'fly', 'tall', 'giraffe', 'wings', '10', 'meters', 'wide', 'fighter', 'jet', 'walked', 'swallow', 'baby', 'dinosaur', 'whole', 'weighed', '200', 'kilos', 'still', 'jumped', 'sky', 'called', 'quetzalcoatlus', 'not', 'would', 'ride']
PUNCH = ['giraffe', 'jet', 'swallow', 'jumped']
TAIL = 0.9
INFO = {1: ('IT STOOD', '5 METERS TALL', 'LIKE A GIRAFFE', YEL, 'giraffe'), 2: ('ITS WINGS', '10 METERS', 'LIKE A FIGHTER JET', CYA, 'jet'), 3: ('ON THE MENU', 'BABY DINOSAURS', 'PROBABLY EATEN WHOLE', RED, 'swallow'), 4: ('IT WEIGHED', '200+ KILOS', 'AND IT COULD FLY', YEL, 'kilos'), 5: ('68 MILLION YEARS AGO', 'A PTEROSAUR', 'SUBSCRIBE, NEW ONE EVERY DAY', YEL, 'dinosaur')}
globals().update(build(INFO, {1: 'giraffe', 2: 'jet', 3: 'swallow', 4: 'jumped'}, ['giraffe', 'jet', 'swallow'], lambda ctx: [("whoosh", .05), ("riser", ctx.w("jumped"), .8), ("shimmer", ctx.w("ride"))]))

UPLOAD = {
    "title": 'How Big Was the Biggest Flying Animal REALLY? 🦒😱',
    "description": 'Quetzalcoatlus stood as tall as a giraffe, its wings were about 10 meters wide like a fighter jet, and it weighed over 200 kilos. It still flew.\n\nWould you ride it? Tell me in the comments.\n\nSimplified pictures. Sizes are the best known estimates.\n\n#dinosaurs #quetzalcoatlus #animals #size #shorts',
    "tags": ['quetzalcoatlus', 'pterosaur', 'biggest flying animal', 'dinosaurs', 'giraffe size', 'fighter jet size', 'size comparison', 'how big really', 'animals'],
    "pinned": 'Would you ride it? 👇',
}
