"""Deep Field44 — Short 26: How Fast Is Light? Earth vs. Moon vs. Mars."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "deep-field-short-26-speed-of-light"
TITLE = "How Fast Is Light? Earth vs. Moon vs. Mars"
HOOK = "LIGHT IS FAST... UNTIL SPACE"
CHANNEL = "DEEP FIELD44"
PILL = "#2350A8"
CTA = "SPACE IS WAY BIGGER THAN YOU THINK"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        left=dict(name="AROUND EARTH", show="7.5x / SEC", sub="in a single heartbeat", col=BLUE, r=125, at="seven", world="earth"),
        right=dict(name="TO THE MOON", show="1.3 SECONDS", sub="384,000 km away", col=GOLD, r=90, at="moon", world="moon"),
        mid="→",
        mid_at="moon",
        ratio="300,000 KM EVERY SECOND",
        ratio_at="fast",
        ratio_col=GOLD,
        lines=[
            "Light circles Earth seven and a half times in a single second.",
            "To reach the Moon takes just one point three seconds — insanely fast.",
        ],
    ),
    dict(
        kind="versus_scale",
        left=dict(name="SUN TO EARTH", show="8 MINUTES", sub="we see the past", col=GOLD, r=155, at="eight", world="sun"),
        right=dict(name="TO NEAREST STAR", show="4.2 YEARS", sub="even at light speed", col=RED, r=155, at="four", world="neutron"),
        mid="→",
        mid_at="four",
        ratio="AT COSMIC SCALE, LIGHT CRAWLS",
        ratio_at="crawls",
        ratio_col=RED,
        lines=[
            "Yet from the Sun to your eyes takes eight full minutes.",
            "And to the nearest star beyond our Sun? Four point two years — at cosmic scale, even light crawls.",
        ],
    ),
]

UPLOAD = {
    "title": "How Fast Is Light? Earth vs. Moon vs. Mars ⚡🪐 #shorts",
    "description": (
        "At 299,792 km/s, light circles Earth 7.5 times per second and reaches the Moon in 1.3 seconds — "
        "yet still takes 8 minutes from the Sun and 4.24 years to reach Proxima Centauri.\n\n"
        "#space #speedoflight #physics #science #shorts"
    ),
    "tags": ["speed of light", "space scale", "earth moon mars", "physics", "deep field44", "shorts"],
    "pinned": "If you could travel at light speed for one day, where in the universe would you go first? 👇",
}
