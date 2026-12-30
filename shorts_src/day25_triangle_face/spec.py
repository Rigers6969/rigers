"""Day 25 - Why You Should NEVER Pop a Pimple Inside This Triangle (Deep Field44 · Upgraded Voice)"""

SLUG = "what-if-lab-025-danger-triangle-of-the-face"
NUM = 25
TITLE = ("NEVER POP A PIMPLE", "INSIDE THIS TRIANGLE")
TITLE_SIZE = 92
HUD = "FACIAL VEIN MAP · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+12%"
PITCH = "-3Hz"

LINES = [
    dict(text="Never pop a pimple inside this triangle on your face — doctors call it the Danger Triangle.", shots=[1]),
    dict(text="It stretches from the bridge of your nose down to both corners of your mouth.", shots=[2]),
    dict(text="Unlike normal skin, the veins right here have almost zero one-way valves.", shots=[3]),
    dict(text="And they drain straight backward into a blood pocket directly behind your eyes — right next to your brain.", shots=[4]),
    dict(text="When you squeeze hard, you don't just push bacteria out — you can force it deeper into those veins.", shots=[5]),
    dict(text="In rare cases, that infection travels backward and triggers dangerous swelling near the brain.", shots=[6]),
    dict(text="Today antibiotics make serious cases very rare — but dermatologists still say use a warm compress instead.", shots=[7]),
    dict(text="So next time you see one right on your nose, hands off — and that is why you should...", shots=[8]),
]
KEYS = ["never", "triangle", "danger", "nose", "mouth", "veins", "zero", "valves",
        "eyes", "brain", "squeeze", "bacteria", "rare", "antibiotics", "compress"]
PUNCH = ["never", "danger", "zero", "brain", "deeper", "rare", "off"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        return dict(label="DANGER ZONE", value="NOSE → LIPS", size=105, color=RED, vcolor=RED, sub="BRIDGE OF NOSE TO CORNERS OF MOUTH")
    if s == 3:
        return dict(label="VEIN VALVES", value="ZERO", size=145, color=ORG, vcolor=ORG, sub="BLOOD CAN FLOW IN BOTH DIRECTIONS")
    if s == 4:
        return dict(label="DIRECT PATH", value="BRAIN", size=140, color=RED, vcolor=RED, sub="CAVERNOUS SINUS BEHIND YOUR EYES")
    if s == 5:
        return dict(label="SQUEEZE PRESSURE", value="INWARD", size=125, color=RED, vcolor=RED, sub="BACTERIA FORCED INTO BLOODSTREAM")
    if s == 6:
        return dict(label="RARE RISK", value="INFECTION", size=115, color=RED, vcolor=RED, sub="DOCUMENTED IN MEDICAL CASE REPORTS")
    if s == 7:
        return dict(label="SAFE MOVE", value="WARM CLOTH", size=105, color=GRN, vcolor=GRN, sub="LET IT DRAIN NATURALLY")
    if s == 8:
        return dict(label="RULE #1", value="HANDS OFF", size=120, color=YEL, vcolor=YEL, sub="ESPECIALLY ON YOUR NOSE")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[4].start + 0.35, 0.6), (sh[5].start + 0.35, 0.75)],
        "flash": [(sh[1].start + 0.25, 0.3), (sh[4].start + 0.35, 0.35), (sh[7].start + 0.3, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.55, 50),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.35, 0.85, 44),
        ("glitch", sh[5].start + 0.35),
        ("boom", sh[6].start + 0.3, 0.7, 48),
        ("beep", sh[7].start + 0.3, 1174.6, 0.25),
        ("shimmer", sh[7].start + 0.35),
        ("riser", sh[8].start, 0.8),
    ]


UPLOAD = {
    "title": "Why You Should NEVER Pop a Pimple Here ⚠️🧠 #shorts",
    "description": (
        "Doctors call the area from the bridge of your nose to the corners of your mouth the 'Danger Triangle' "
        "because veins here connect toward the cavernous sinus behind your eyes. Serious complications are rare "
        "thanks to modern antibiotics, but dermatologists still recommend a warm compress instead of squeezing. "
        "Simplified science explainer; not medical advice.\n\n"
        "#whatif #science #humanbody #facts #shorts"
    ),
    "tags": ["danger triangle of the face", "never pop a pimple here", "human body facts", "what if", "deep field44", "shorts"],
    "pinned": "Be honest — did you know about the Danger Triangle before today? ⚠️👇",
}
