"""THE Archive — Cinematic 3D-Keyframe Short: One Unwashed Dish Saved 500 Million Lives.

Native 1080x1920, 30 fps full-bleed Pixar/3D-style keyframe storytelling with
smooth Ken Burns motion, fast 3-5s cuts, clean minimal captions, and foley SFX.
"""
from draw import GOLD, GREEN, WHITE

SLUG = "the-archive-short-16-penicillin"
TITLE = "One Unwashed Dish Saved 500 Million Lives"
HOOK = "ONE UNWASHED DISH SAVED 500M LIVES"
CHANNEL = "THE ARCHIVE"
PILL = "#D49A45"
CTA = "WOULD YOU HAVE THROWN IT OUT?"
THEME = "archive"
MUSIC = "doc"
BPM = 76
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
NATIVE_1080 = True
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="cinematic",
        image="frames/01_messy_lab.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["gold_dust", "light_sweep"],
        warm_cut=True,
        sfx="glass",
        lead=0.08,
        gap=0.10,
        hold=0.10,
        lines=[
            "In 1928, a scientist forgot to wash one glass dish.",
            "That single mistake saved half a billion lives.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/02_vacation_exit.jpg",
        motion="pan_right",
        warm_cut=True,
        sfx="whoosh",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        callout="LONDON · 1928",
        callout_at=0.2,
        callout_y=200,
        callout_sfx="shutter",
        lines=[
            "Alexander Fleming left his cluttered London lab for a two-week holiday.",
            "He didn't clean his bench. He didn't even close the window.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/03_petri_halo.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["gold_dust", "light_sweep"],
        warm_cut=True,
        sfx="glass",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        impact_at="ring",
        impact_sfx="boom",
        lines=[
            "When he came back, fuzzy blue mold had ruined a dish of deadly bacteria.",
            "Except around that mold, there was a crystal-clear ring.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/04_eureka_microscope.jpg",
        motion="zoom_out",
        warm_cut=True,
        sfx="whoosh",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        lines=[
            "Every bacterium touching the ring was completely gone.",
            "Fleming whispered four famous words: That's funny.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/05_bacteria_dissolve.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["sparkles", "speed_lines"],
        sfx="riser",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        callout="PENICILLIN",
        callout_at="penicillin",
        callout_col=GREEN,
        callout_y=320,
        callout_sfx="ding",
        lines=[
            "The mold was secreting a chemical shield that tore bacteria apart.",
            "He named it penicillin.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/06_golden_vials.jpg",
        motion="tilt_up",
        warm_cut=True,
        sfx="whoosh",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        callout="500,000,000+",
        callout_sub="ESTIMATED LIVES SAVED",
        callout_at="hundred",
        callout_col=GOLD,
        callout_y=310,
        callout_sfx="stamp",
        lines=[
            "Before that dish, a simple scratch could kill you.",
            "Today, antibiotics born from that mold have saved over five hundred million lives.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/07_dish_above_trash.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["gold_dust", "light_sweep"],
        warm_cut=True,
        sfx="heartbeat",
        lead=0.06,
        gap=0.10,
        hold=0.25,
        lines=[
            "Most people would have tossed that moldy dish in the bin.",
            "Would you have noticed?",
        ],
    ),
]

UPLOAD = {
    "title": "One Unwashed Dish Saved 500 Million Lives 🧪 #shorts",
    "description": (
        "In September 1928, Alexander Fleming returned from holiday to a messy London lab "
        "and noticed a single moldy petri dish with a clear bacteria-free halo around it. "
        "Instead of throwing it away, he investigated — giving the world penicillin, the first "
        "widely used antibiotic.\n\n"
        "Sources: Nobel Prize Archive (1945 Physiology or Medicine), St Mary's Hospital Museum, "
        "American Chemical Society National Historic Chemical Landmark.\n"
        "Stylized 3D illustrations for historical storytelling.\n\n"
        "#history #science #penicillin #thearchive #shorts"
    ),
    "tags": [
        "alexander fleming",
        "penicillin discovery",
        "accidental inventions",
        "hidden history",
        "science history",
        "the archive",
        "shorts",
    ],
    "pinned": "Be honest — if you saw mold on a dirty lab dish, would you inspect it or toss it straight in the trash? 👇",
}
