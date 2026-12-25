"""Deep Field44 — Short 24: Drop a Phone Into the Mariana Trench."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-24-mariana-phone"
TITLE = "Drop a Phone Into the Mariana Trench: What Survives?"
HOOK = "PHONE IN THE MARIANA TRENCH"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "GUESS WHAT DEPTH IT CRACKS"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#030B1A",
        bg1="#071F3D",
        left=dict(name="WATERPROOF LIMIT", show="6 METERS", sub="normal phone rating", col=BLUE, r=72, at="six"),
        right=dict(name="MARIANA TRENCH", show="11,000 M", sub="16,000 PSI crushing pressure", col=RED, r=178, at="eleven"),
        mid="VS",
        mid_at="eleven",
        ratio="1,000x SEA LEVEL PRESSURE",
        ratio_at="thousand",
        ratio_col=RED,
        lines=[
            "Your phone survives about six meters underwater before water forces past the seals.",
            "Now drop it into the Mariana Trench — eleven thousand meters straight down.",
            "At the bottom, pressure hits over a thousand times sea level.",
        ],
    ),
    dict(
        kind="world",
        world="earth",
        act="weigh",
        name="16,000 POUNDS PER SQUARE INCH",
        sub="like 50 jumbo jets stacked on one screen",
        kg=16000,
        show="INSTANTLY CRUSHED",
        squash=0.14,
        col=RED,
        count=1.0,
        lines=[
            "By five hundred meters, the glass shatters and the battery floods.",
            "By the bottom, it's like stacking fifty jumbo jets on your screen — only the solid metal chip survives.",
        ],
    ),
]

UPLOAD = {
    "title": "Drop a Phone Into the Mariana Trench: What Survives? 📱🌊 #shorts",
    "description": (
        "Consumer smartphones are rated for a few meters of water — Challenger Deep in the "
        "Mariana Trench sits nearly 11,000 meters down at roughly 16,000 PSI (over 1,000 atmospheres).\n\n"
        "#science #ocean #marianatrench #physics #shorts"
    ),
    "tags": ["mariana trench", "deep ocean pressure", "what if", "physics", "deep field44", "shorts"],
    "pinned": "At what depth did you think the screen would shatter — 50m, 500m, or 5,000m? 👇",
}
