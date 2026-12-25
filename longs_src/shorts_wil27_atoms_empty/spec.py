"""Deep Field44 — Short 27: Remove All Empty Space From Humanity."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-27-atoms-empty"
TITLE = "Remove Empty Space From All 8 Billion Humans: How Big?"
HOOK = "YOU ARE 99.9999999% EMPTY SPACE"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "MIND BLOWN?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="world",
        world="earth",
        act="weigh",
        name="EVERY ATOM IS ALMOST EMPTY",
        sub="if a nucleus were a marble, electrons orbit a stadium away",
        kg=99.9,
        show="99.9999999% EMPTY",
        squash=0.35,
        col=GOLD,
        count=1.0,
        lines=[
            "Every atom in your body is ninety-nine point nine nine nine nine nine nine nine percent empty space.",
            "If an atom's nucleus were a marble on a football field, its electrons would orbit in the outer stands.",
        ],
    ),
    dict(
        kind="versus_scale",
        left=dict(name="ALL 8 BILLION HUMANS", show="400M TONS", sub="every person on Earth", col=BLUE, r=165, at="eight", world="earth"),
        right=dict(name="NO EMPTY SPACE", show="1 SUGAR CUBE", sub="same 400M ton weight", col=RED, r=42, at="sugar"),
        mid="=",
        mid_at="sugar",
        ratio="ALL OF HUMANITY IN ONE SUGAR CUBE",
        ratio_at="cube",
        ratio_col=RED,
        lines=[
            "Squeeze that empty space out of all eight billion humans on Earth.",
            "Every single person alive would shrink down to the size of one tiny sugar cube — still weighing four hundred million tons.",
        ],
    ),
]

UPLOAD = {
    "title": "Remove Empty Space From All 8 Billion Humans: How Big? 🧊⚛️ #shorts",
    "description": (
        "Atoms are overwhelmingly empty space between the nucleus and electron cloud. "
        "Removing that empty space from all ~8 billion humans would compress humanity's matter "
        "into roughly the volume of a single sugar cube (weighing ~400 million tons).\n\n"
        "#physics #atoms #science #whatif #shorts"
    ),
    "tags": ["atoms empty space", "all humans sugar cube", "quantum physics", "what if", "deep field44", "shorts"],
    "pinned": "If we're 99.9999999% empty space, why don't you fall straight through your chair? Drop your guess 👇",
}
