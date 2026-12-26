"""Day 21 - What Happens If You Hold Your Breath?  (What If Lab, sim 021)"""

SLUG = "what-if-lab-021-what-happens-if-you-hold-your-breath"
NUM = 21
TITLE = ("WHAT HAPPENS IF YOU", "HOLD YOUR BREATH?")
TITLE_SIZE = 96
HUD = "BLOOD O₂ / CO₂ · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What actually happens inside your body when you hold your breath?", shots=[1]),
    dict(text="For the first 30 seconds, your oxygen levels barely drop at all.", shots=[2]),
    dict(text="At 60 seconds, carbon dioxide builds up — and THAT triggers the urge to gasp, not low oxygen.", shots=[3]),
    dict(text="Your heart rate slows down automatically in a reflex shared with diving whales.", shots=[4]),
    dict(text="At two minutes, your spleen squeezes extra red blood cells straight into your bloodstream.", shots=[5]),
    dict(text="Past three minutes, your brain starts rationing oxygen to protect itself.", shots=[6]),
    dict(text="That is why you cannot hold your breath forever — your brain overrides you.", shots=[7]),
    dict(text="Trained freedivers reach over 10 minutes. What is your personal best?", shots=[8]),
]
KEYS = ["body", "breath", "30", "oxygen", "60", "carbon", "gasp", "heart",
        "whales", "two", "spleen", "three", "brain", "10", "best"]
PUNCH = ["30", "60", "THAT", "whales", "spleen", "three", "overrides", "10"]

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
        v = int(30 * ease(u * 1.25))
        return dict(label="0:30 · OXYGEN", value="99%", color=GRN, vcolor=GRN, sub=f"{v} SECONDS IN · STILL FULL")
    if s == 3:
        v = 30 + int(30 * ease(u * 1.2))
        return dict(label="CO₂ SPIKE", value=f"{v} SEC", bar=v / 120, color=ORG, vcolor=ORG, sub="CO₂ CAUSES THE GASP URGE")
    if s == 4:
        bpm = 72 - int(18 * ease(u * 1.2))
        return dict(label="MAMMALIAN DIVE REFLEX", value=f"{bpm} BPM", color=CYN, vcolor=CYN, sub="HEART SLOWS TO CONSERVE O₂")
    if s == 5:
        return dict(label="2:00 · SPLEEN BOOST", value="+10% RBC", size=120, color=YEL, vcolor=YEL, sub="EXTRA OXYGEN CELLS RELEASED")
    if s == 6:
        return dict(label="3:00+ · RATION MODE", value="BRAIN FIRST", size=110, color=RED, vcolor=RED, sub="BLOOD SHIFTS TO CORE ORGANS")
    if s == 7:
        return dict(label="FAILSAFE", value="OVERRIDE", size=125, color=GRN, vcolor=GRN, sub="BRAIN FORCES YOU TO BREATHE")
    if s == 8:
        return dict(label="FREEDIVER RECORD", value="11+ MIN", size=130, color=YEL, vcolor=YEL, sub="NEVER PRACTICE ALONE IN WATER")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[3].start + 0.4, 0.45), (sh[6].start + 0.35, 0.7)],
        "flash": [(sh[5].start + 0.35, 0.3), (sh[7].start + 0.35, 0.28)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 52),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.3, 0.6, 46),
        ("shimmer", sh[5].start + 0.35),
        ("boom", sh[6].start + 0.35, 0.8, 42),
        ("beep", sh[7].start + 0.35, 1174.6, 0.25),
        ("riser", sh[8].start, 0.9),
    ]


UPLOAD = {
    "title": "What Happens If You Hold Your Breath? 🫁⏱️ #shorts",
    "description": (
        "Most people think low oxygen makes you gasp — it's actually rising carbon dioxide. "
        "Meanwhile your body triggers an ancient mammalian dive reflex and even squeezes your spleen. "
        "Simplified science explainer; never practice breath-holding in water. Not medical advice.\n\n"
        "#whatif #science #humanbody #breath #shorts"
    ),
    "tags": ["what happens if you hold your breath", "holding breath science", "mammalian dive reflex", "human body", "deep field44", "shorts"],
    "pinned": "How long can you comfortably hold your breath? Drop your time below 👇🫁",
}
