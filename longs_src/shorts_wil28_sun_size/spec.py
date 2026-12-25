"""Deep Field44 — Short 28: How Many Earths Fit Inside the Sun vs. the Biggest Star?"""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-28-sun-size"
TITLE = "How Many Earths Fit Inside the Sun vs. the Biggest Star?"
HOOK = "EARTH VS SUN VS BIGGEST STAR"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "WE ARE A SPECK OF DUST"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        left=dict(name="EARTH", show="1x", sub="our whole world", col=BLUE, r=36, at="earth", world="earth"),
        right=dict(name="THE SUN", show="1.3M EARTHS", sub="fits inside the Sun", col=GOLD, r=165, at="million", world="sun"),
        mid="VS",
        mid_at="million",
        ratio="1,300,000 EARTHS INSIDE 1 SUN",
        ratio_at="inside",
        ratio_col=GOLD,
        lines=[
            "Earth feels huge until you put it next to the Sun.",
            "You could pack one point three million Earths inside our Sun.",
        ],
    ),
    dict(
        kind="versus_scale",
        left=dict(name="OUR SUN", show="1 SUN", sub="barely a pixel", col=GOLD, r=30, at="sun", world="sun"),
        right=dict(name="STEPHENSON 2-18", show="10B SUNS", sub="known giant star", col=RED, r=182, at="ten", world="sun"),
        mid="VS",
        mid_at="ten",
        ratio="10 BILLION SUNS INSIDE 1 STAR",
        ratio_at="billion",
        ratio_col=RED,
        lines=[
            "Now put our Sun next to Stephenson two-eighteen, one of the largest stars ever discovered.",
            "It could swallow roughly ten billion Suns — making Earth smaller than a grain of dust.",
        ],
    ),
]

UPLOAD = {
    "title": "How Many Earths Fit Inside the Sun vs. the Biggest Star? ☀️🌌 #shorts",
    "description": (
        "About 1.3 million Earths could fit inside the Sun — and roughly 10 billion Suns "
        "could fit inside the red supergiant Stephenson 2-18.\n\n"
        "#space #stars #sun #science #shorts"
    ),
    "tags": ["biggest star", "stephenson 2-18", "sun vs earth", "space scale", "deep field44", "shorts"],
    "pinned": "Does knowing how tiny Earth is make you feel amazed or terrified? 👇",
}
