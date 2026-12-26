"""Inside You Lab #3 - eating a hot chili. Checked: capsaicin binds TRPV1, the receptor that normally opens at about 43 C and above, so the brain reads it as heat;
the mouth is not actually burned by it; the body reacts with sweating, a runny nose and watery eyes; milk protein (casein) helps carry capsaicin away, plain water barely helps.
The temperature readout shows what the sensors "feel", not a real temperature."""
SLUG = "inside-you-lab-003-hot-chili"
NUM = 3
TITLE = ("INSIDE YOU WHEN YOU", "EAT A HOT CHILI")
TITLE_SIZE = 108
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="You bite a hot chili, and your mouth is on fire.", shots=[1]),
    dict(text="But nothing is actually burning.", shots=[2]),
    dict(text="The spicy stuff just flips open the heat sensors on your tongue.", shots=[3]),
    dict(text="So your brain thinks you're really on fire.", shots=[4]),
    dict(text="It tries to cool you down. You sweat. Your nose runs. Your eyes water.", shots=[5]),
    dict(text="Water barely helps. Milk does. It carries the spicy stuff away.", shots=[6]),
]
KEYS = ["chili", "mouth", "fire", "nothing", "burning", "sensors", "tongue", "brain", "sweat", "nose", "eyes", "water", "milk"]
PUNCH = ["fire", "flips", "sweat", "milk"]
YEL, RED, GRN, CYA, WHITE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (110, 225, 255), (255, 255, 255)
INFO = {2: ("REAL TEMPERATURE", "37°C", "NOTHING IS BURNING", GRN), 3: ("HEAT SENSORS", "OPEN", "THEY NORMALLY OPEN ABOVE 43°C", RED),
        4: ("WHAT YOUR BRAIN THINKS", "FIRE!", "FALSE ALARM", RED), 5: ("YOUR BODY", "COOL DOWN!", "SWEAT, RUNNY NOSE, TEARS", CYA), 6: ("BEST FIX", "MILK", "NOT WATER", WHITE)}


def params(k, shot, ctx):
    word = {1: "fire", 2: "burning", 3: "flips", 4: "thinks"}.get(shot.id)
    return ([ctx.w(word) - shot.start, 0, 0, 0] if word else []), []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id == 3 and t < params(k, shot, ctx)[0][0]):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE)


def fx(ctx):
    return {"shake": [(ctx.w("fire"), 0.8), (ctx.w("thinks"), 0.7)], "flash": [(ctx.w("fire"), 0.2), (ctx.w("flips"), 0.2)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", 0.05), ("boom", ctx.w("fire"), 0.9, 44), ("subdrop", sh[2].start), ("beep", ctx.w("flips")), ("boom", ctx.w("thinks"), 0.8, 42),
            ("heart", sh[4].start, sh[6].start, 0.6), ("gulp", ctx.w("milk")), ("shimmer", ctx.w("away"))]


UPLOAD = {
    "title": "Inside You When You Eat a Hot Chili 🌶️🔥",
    "description": ("Why does a hot chili feel like fire when nothing is burning? See it from the inside.\n\n"
                    "The spicy stuff in chili (capsaicin) opens the heat sensors on your tongue. Your brain believes it, so you sweat, your nose runs and your eyes water.\n\n"
                    "3D illustrations, simplified for a short video. Not medical advice.\n\n"
                    "#humanbody #spicy #chili #anatomy #shorts"),
    "tags": ["human body", "inside your body", "hot chili", "spicy food", "why is spicy food hot", "capsaicin", "spicy challenge", "3d anatomy", "inside you lab"],
    "pinned": "What's the hottest thing you ever ate? 🌶️👇",
}
