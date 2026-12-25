"""Deep Field44 — Short 23: What If Oxygen Vanished for Just 5 Seconds?"""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-23-no-oxygen-5s"
TITLE = "What If Oxygen Vanished for Just 5 Seconds?"
HOOK = "NO OXYGEN FOR 5 SECONDS"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "SURPRISED BY CONCRETE?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="world",
        world="earth",
        act="weigh",
        name="SECOND 1: YOU CAN STILL BREATHE",
        sub="holding your breath for 5s is easy... right?",
        kg=21,
        show="0% OXYGEN",
        squash=0.75,
        col=GOLD,
        count=0.8,
        lines=[
            "You can hold your breath for five seconds easily, right? So losing oxygen for five seconds sounds harmless.",
            "Wrong. Breathing isn't even the problem.",
        ],
    ),
    dict(
        kind="versus_scale",
        left=dict(name="CONCRETE BUILDINGS", show="INSTANT DUST", sub="oxygen binds cement", col=RED, r=140, at="concrete"),
        right=dict(name="THE SKY & OCEANS", show="PITCH BLACK", sub="water turns to gas", col=BLUE, r=140, at="oceans"),
        mid="+",
        mid_at="oceans",
        ratio="EARTH'S CRUST CRUMBLES 45%",
        ratio_at="crust",
        ratio_col=RED,
        lines=[
            "Oxygen is the chemical glue holding concrete together. Every bridge, dam and skyscraper turns straight into dust.",
            "Every car engine stalls, the sky turns pitch black, and Earth's oceans start evaporating into hydrogen gas.",
            "Worse: Earth's crust is forty-five percent oxygen — the ground beneath your feet literally crumbles.",
        ],
    ),
]

UPLOAD = {
    "title": "What If Oxygen Vanished for Just 5 Seconds? 🌍😱 #shorts",
    "description": (
        "Holding your breath for 5 seconds is easy — but oxygen isn't just in the air you breathe. "
        "It binds concrete together, makes up 1/3 of water molecules, shields us in the ozone layer, "
        "and accounts for roughly 45% of Earth's crust by mass.\n\n"
        "#science #whatif #earth #physics #shorts"
    ),
    "tags": [
        "what if oxygen disappeared",
        "no oxygen for 5 seconds",
        "earth science",
        "what if",
        "deep field44",
        "shorts",
    ],
    "pinned": "Which one shocked you most — concrete turning to dust, or the sky turning pitch black? 👇",
}
