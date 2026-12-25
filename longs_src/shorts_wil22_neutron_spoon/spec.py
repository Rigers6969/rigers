"""Deep Field44 — Short 22: A Teaspoon of Neutron Star vs. Every Human on Earth."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-22-neutron-spoon"
TITLE = "A Teaspoon of Neutron Star vs. Every Human on Earth"
HOOK = "1 TEASPOON HEAVIER THAN HUMANITY"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "GUESS WHAT HAPPENS IF YOU DROP IT"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        left=dict(name="ALL 8 BILLION HUMANS", show="400M TONS", sub="every person on Earth", col=BLUE, r=145, at="billion", world="earth"),
        right=dict(name="1 TEASPOON", show="1 BILLION TONS", sub="of neutron star", col=GOLD, r=52, at="teaspoon", world="neutron"),
        mid="VS",
        mid_at="teaspoon",
        ratio="2.5x HEAVIER THAN ALL HUMANITY",
        ratio_at="twice",
        ratio_col=RED,
        lines=[
            "Put all eight billion humans on one giant scale — we weigh about four hundred million tons.",
            "Now scoop up a single teaspoon of a neutron star. That tiny spoon weighs over a billion tons.",
            "More than twice the weight of every human alive.",
        ],
    ),
    dict(
        kind="world",
        world="neutron",
        act="weigh",
        name="IF YOU DROPPED IT ON EARTH",
        sub="density: 100 trillion times denser than steel",
        kg=1000000000,
        show="STRAIGHT TO THE CORE",
        squash=0.1,
        col=RED,
        count=1.1,
        lines=[
            "Why? Because gravity crushed all the empty space out of its atoms.",
            "If you dropped that spoon on the floor, it wouldn't stop — it would slice straight through solid rock to the center of Earth.",
        ],
    ),
]

UPLOAD = {
    "title": "A Teaspoon of Neutron Star vs. Every Human on Earth ⭐⚖️ #shorts",
    "description": (
        "Neutron stars pack more mass than our Sun into a city-sized sphere about 20 km wide. "
        "One single teaspoon of neutron star matter weighs roughly 1 billion tons — more than "
        "double the combined mass of all 8 billion humans on Earth.\n\n"
        "#space #physics #neutronstar #whatif #shorts"
    ),
    "tags": [
        "neutron star",
        "teaspoon of neutron star",
        "space physics",
        "what if space",
        "deep field44",
        "shorts",
    ],
    "pinned": "If a teaspoon weighs 1 billion tons, how far through Earth do you think it would fall before stopping? 👇",
}
