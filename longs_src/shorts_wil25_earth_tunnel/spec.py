"""Deep Field44 — Short 25: Jump Through a Tunnel Straight Through Earth."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-25-earth-tunnel"
TITLE = "Fall Through a Tunnel Straight Through Earth: How Long?"
HOOK = "FALL STRAIGHT THROUGH EARTH"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "WOULD YOU JUMP IN?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="drop",
        at="drop",
        rows=[
            dict(name="MOON", world="moon", g=1.62, col="#C9C9C9"),
            dict(name="MARS", world="mars", g=3.71, col="#E07A4A"),
            dict(name="EARTH", world="earth", g=9.81, col="#4C8FE0"),
            dict(name="JUPITER", world="jupiter", g=24.8, col="#F2B632"),
        ],
        lines=[
            "Drop a ball with no air and gravity pulls it straight down.",
            "Now imagine drilling a hollow vacuum tunnel straight through the center of Earth and jumping in.",
        ],
    ),
    dict(
        kind="versus_scale",
        left=dict(name="TOP SPEED AT CORE", show="29,000 KM/H", sub="at the exact center", col=GOLD, r=145, at="core", world="earth"),
        right=dict(name="TOTAL TRIP TIME", show="38 MINUTES", sub="pole to opposite pole", col=GREEN, r=145, at="thirty", world="earth"),
        mid="=",
        mid_at="thirty",
        ratio="38 MINUTES TO THE OTHER SIDE",
        ratio_at="stop",
        ratio_col=GREEN,
        lines=[
            "Gravity accelerates you to twenty-nine thousand kilometers an hour at the core.",
            "Then it slows you down symmetrically until you pop out on the other side in just thirty-eight minutes.",
            "If nobody grabs your hand, you fall right back and stop never.",
        ],
    ),
]

UPLOAD = {
    "title": "Fall Through a Tunnel Straight Through Earth: How Long? 🌍🕳️ #shorts",
    "description": (
        "Ignoring heat and air resistance, falling through a gravity tunnel straight through Earth "
        "takes roughly 38 minutes (using Earth's real non-uniform density profile, vs. 42 minutes for a uniform sphere).\n\n"
        "#physics #earth #whatif #science #shorts"
    ),
    "tags": ["tunnel through earth", "gravity tunnel", "earth core", "what if", "deep field44", "shorts"],
    "pinned": "38 minutes to the exact opposite side of Earth — would you take that commute? 👇",
}
