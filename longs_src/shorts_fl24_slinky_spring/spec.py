"""THE Archive — Cinematic Pixar 3D Short: One Dropped Spring Made $250 Million (The Slinky)."""
from draw import GOLD, GREEN, WHITE

SLUG = "the-archive-short-24-slinky-spring"
TITLE = "One Dropped Spring Made $250 Million (The Slinky)"
HOOK = "HE DROPPED A SPRING AND MADE MILLIONS"
CHANNEL = "THE ARCHIVE"
PILL = "#D49A45"
CTA = "DID YOU EVER OWN A SLINKY?"
THEME = "archive"
MUSIC = "doc"
BPM = 82
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
NATIVE_1080 = True
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="cinematic",
        image="frames/01_dropped_spring.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["gold_dust", "light_sweep"],
        warm_cut=True,
        sfx="glass",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        callout="SHIPYARD · 1943",
        callout_at=0.25,
        callout_y=210,
        callout_sfx="shutter",
        lines=[
            "In 1943, naval engineer Richard James was trying to build a spring to steady ship instruments.",
            "Then he accidentally knocked one right off the shelf.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/02_walks_books.jpg",
        motion="pan_right",
        transition="whip_zoom",
        fx=["sparkles"],
        warm_cut=True,
        sfx="whoosh",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        impact_at="walked",
        impact_sfx="boom",
        lines=[
            "Instead of crashing to the floor, the steel coil gracefully stepped down a stack of books.",
            "It literally walked across the room and stood back upright.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="1945 · PHILADELPHIA",
        headline="SLINKY",
        sub="$500 LOAN → 400 STEEL SPRINGS",
        accent=GOLD,
        sfx="whoosh",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        lines=[
            "He brought it home to his wife Betty, who flipped through a dictionary and found the perfect name: Slinky.",
            "They borrowed five hundred dollars and made four hundred springs.",
        ],
    ),
    dict(
        kind="versus_scale",
        left_label="STOCK AT GIMBELS",
        left_val="400",
        right_label="SOLD OUT IN",
        right_val="90 MIN",
        right_col=GREEN,
        sfx="riser",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        lines=[
            "Store owners thought nobody would buy a piece of wire — until Richard set up a ramp at Gimbels.",
            "Every single Slinky sold out in ninety minutes.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/05_hero_300m.jpg",
        motion="tilt_up",
        warm_cut=True,
        sfx="heartbeat",
        lead=0.06,
        gap=0.10,
        hold=0.22,
        callout="300,000,000+",
        callout_sub="SOLD WORLDWIDE",
        callout_at="three",
        callout_col=GOLD,
        callout_y=310,
        callout_sfx="ding",
        lines=[
            "Since that clumsy drop, over three hundred million Slinkys have been sold worldwide.",
            "Did you ever get one tangled in ten seconds flat?",
        ],
    ),
]

UPLOAD = {
    "title": "One Dropped Spring Made $250 Million (The Slinky) 🌀 #shorts",
    "description": (
        "In 1943, naval engineer Richard James accidentally knocked a steel tension spring off a shelf "
        "and watched it step end-over-end across his workshop. Named 'Slinky' by his wife Betty, "
        "it sold out in 90 minutes at Gimbels and went on to sell over 300 million units.\n\n"
        "Sources: National Toy Hall of Fame, MIT Lemelson Inventor of the Week Archive.\n"
        "Stylized 3D illustrations for historical storytelling.\n\n"
        "#history #inventions #slinky #thearchive #shorts"
    ),
    "tags": ["slinky invention", "richard james slinky", "accidental inventions", "hidden history", "the archive", "shorts"],
    "pinned": "Be honest — how many seconds did your Slinky survive before getting permanently tangled? 🌀👇",
}
