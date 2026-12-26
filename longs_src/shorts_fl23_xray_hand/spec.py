"""THE Archive — Cinematic Pixar 3D Short: A Glowing Screen Let Him See His Wife's Bones (1895)."""
from draw import GOLD, GREEN, WHITE

SLUG = "the-archive-short-23-xray-hand"
TITLE = "A Glowing Screen Let Him See His Wife's Bones (1895)"
HOOK = "HE SAW HIS WIFE'S BONES BY ACCIDENT"
CHANNEL = "THE ARCHIVE"
PILL = "#D49A45"
CTA = "WOULD YOU HAVE TRUSTED THAT RAY?"
THEME = "archive"
MUSIC = "doc"
BPM = 78
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
NATIVE_1080 = True
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="cinematic",
        image="frames/01_glowing_screen.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["gold_dust", "light_sweep"],
        warm_cut=True,
        sfx="glass",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        callout="GERMANY · 1895",
        callout_at=0.25,
        callout_y=210,
        callout_sfx="shutter",
        lines=[
            "In a pitch-black lab in 1895, Wilhelm Rontgen saw a paper screen glowing across the room.",
            "The weird part? His glass tube was completely sealed in thick black cardboard.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/02_cathode_tube.jpg",
        motion="pan_right",
        warm_cut=True,
        sfx="whoosh",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        impact_at="invisible",
        impact_sfx="boom",
        lines=[
            "No ordinary light could escape that box.",
            "Something completely invisible was passing straight through solid matter.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="NOV 8, 1895",
        headline="X-RAYS",
        sub="X FOR UNKNOWN · 15-MINUTE EXPOSURE",
        accent=GOLD,
        sfx="riser",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        lines=[
            "He called the mystery beam X-rays — X for unknown.",
            "Then he asked his wife Anna to rest her hand on a photo plate for fifteen minutes.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/04_hand_bones.jpg",
        motion="zoom_out",
        transition="whip_zoom",
        fx=["sparkles", "light_sweep"],
        sfx="riser",
        lead=0.06,
        gap=0.10,
        hold=0.10,
        callout="FIRST X-RAY",
        callout_at="bones",
        callout_col=GOLD,
        callout_y=310,
        callout_sfx="stamp",
        lines=[
            "When the glass developed, they saw her hand's bones — and her solid gold wedding ring.",
            "Anna stared at the image in disbelief. Never before had anyone seen inside a living person.",
        ],
    ),
    dict(
        kind="cinematic",
        image="frames/05_nobel_hospital.jpg",
        motion="tilt_up",
        warm_cut=True,
        sfx="heartbeat",
        lead=0.06,
        gap=0.10,
        hold=0.22,
        callout="1901 NOBEL PRIZE",
        callout_sub="REFUSED TO PATENT IT",
        callout_at="patent",
        callout_col=GREEN,
        callout_y=310,
        callout_sfx="ding",
        lines=[
            "Rontgen won the first Nobel Prize in Physics, and refused to patent X-rays so hospitals everywhere could use them free.",
            "Would you have given away a billion-dollar discovery?",
        ],
    ),
]

UPLOAD = {
    "title": "A Glowing Screen Let Him See His Wife's Bones (1895) ✨ #shorts",
    "description": (
        "In November 1895, Wilhelm Rontgen noticed a fluorescent screen glowing across a dark room "
        "from a covered cathode tube. When he placed his wife Anna's hand on a photographic plate, "
        "humanity got its very first X-ray — and Rontgen refused to patent it.\n\n"
        "Sources: Nobel Prize Archive (1901 Physics), Deutsches Rontgen-Museum.\n"
        "Stylized 3D illustrations for historical storytelling.\n\n"
        "#history #science #xray #thearchive #shorts"
    ),
    "tags": ["wilhelm rontgen", "first xray", "accidental discoveries", "hidden history", "the archive", "shorts"],
    "pinned": "Rontgen refused to patent X-rays so the whole world could use them for free. Would you have done the same? 👇",
}
