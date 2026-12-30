"""Inside You Lab #15 - wrinkly fingers in water. Checked: nerves narrow the vessels under the skin, the pulp shrinks and the skin folds (not just soaking); starts after about 5 minutes in warm water; wet objects were moved faster with wrinkled fingers (Kareklas 2013); fingers with a cut nerve do not wrinkle (known since the 1930s)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "inside-you-lab-015-wrinkly-fingers"
NUM = 15
OPENING_TEMPLATE = "fingertip-wrinkles"
TITLE = ['INSIDE YOU WHEN YOUR', 'FINGERS WRINKLE']
TITLE_SIZE = 108
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Your fingers don't wrinkle because they soak up water. Your nerves do it on purpose!", shots=[1]),
    dict(text='They squeeze the blood vessels, so the skin sinks into folds.', shots=[2]),
    dict(text='The folds work like a tire. Water runs out, and you grip better.', shots=[3]),
    dict(text='Cut that nerve, and the finger stays smooth.', shots=[4]),
    dict(text='So wrinkly fingers are your grip mode, switched on.', shots=[5]),
]
KEYS = ['fingers', 'wrinkle', 'soak', 'water', 'nerves', 'purpose', 'squeeze', 'blood', 'vessels', 'skin', 'sinks', 'folds', 'tire', 'runs', 'grip', 'better', 'cut', 'nerve', 'smooth', 'wrinkly', 'mode', 'switched']
PUNCH = ['purpose', 'sinks', 'tire', 'smooth', 'grip']
TAIL = 0.9
INFO = {1: ("IT TAKES ABOUT", "5 MINUTES", "IN WARM WATER", CYA, "nerves"), 2: ("BLOOD VESSELS", "SHRINK", "THE SKIN SINKS IN", RED, "sinks"), 3: ("THE FOLDS ARE", "TIRE TREADS", "WET GRIP GETS BETTER", YEL, "tire"),
        4: ("NERVE CUT", "NO WRINKLES", "DOCTORS USE THIS AS A TEST", ORA, "smooth"), 5: ("GRIP MODE", "ON", "SUBSCRIBE, NEW ONE EVERY DAY", GRN, "grip")}
globals().update(build(INFO, {1: 'purpose', 2: 'sinks', 3: 'tire', 4: 'cut', 5: 'grip'}, ['purpose', 'sinks', 'cut'], lambda ctx: [("subdrop", ctx.w("purpose")), ("whoosh", ctx.w("runs")), ("shimmer", ctx.w("grip"))]))

UPLOAD = {
    "title": 'Inside You When Your Fingers Wrinkle 🛁😳',
    "description": "Your fingers don't just soak up water. Nerves shrink the blood vessels, the skin sinks into folds, and wet things get easier to hold.\n\nSimplified pictures for a short video. Not medical advice.\n\n#humanbody #fingers #anatomy #science #shorts",
    "tags": ['human body', 'inside your body', 'wrinkly fingers', 'why do fingers wrinkle in water', 'pruney fingers', 'nerves', 'anatomy', 'body facts', 'inside you lab'],
    "pinned": 'How long do you stay in the bath? 👇',
}
