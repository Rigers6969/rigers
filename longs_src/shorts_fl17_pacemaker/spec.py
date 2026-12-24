"""THE Archive — Short 17: One Wrong Resistor Invented the Pacemaker."""
from draw import GOLD, GREEN, RED, WHITE

SLUG = "the-archive-short-17-pacemaker"
TITLE = "One Wrong Resistor Invented the Pacemaker"
HOOK = "ONE WRONG PART INVENTED THE PACEMAKER"
CHANNEL = "THE ARCHIVE"
PILL = "#8A2B1E"
CTA = "BEST MISTAKE IN HISTORY?"
THEME = "archive"
MUSIC = "doc"
BPM = 72
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="archive_reveal",
        year="BUFFALO, NEW YORK · 1956",
        name="WILSON GREATBATCH",
        badge="1 MΩ",
        facts=[
            dict(text="HE REACHED FOR A 10,000-OHM RESISTOR", at="ten", col=GOLD),
            dict(text="HE GRABBED A 1,000,000-OHM PART INSTEAD", at="million", col=RED),
        ],
        lines=[
            "In 1956, engineer Wilson Greatbatch grabbed the wrong electronic part out of a box.",
            "Instead of a ten thousand ohm resistor, he soldered in a one million ohm part.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="THE CIRCUIT SPOKE BACK",
        name="1.8 MILLISECONDS",
        badge="♥",
        glow="#E05248",
        facts=[
            dict(text="PULSE... ONE SECOND SILENCE... PULSE", at="pulse", col=GOLD),
            dict(text="THE EXACT RHYTHM OF A HUMAN HEART", at="heart", col=GREEN),
        ],
        lines=[
            "He was trying to build a heart-sound recorder. Instead, the circuit let out a sharp pulse, paused one second, and pulsed again.",
            "It matched the exact rhythm of a human heart.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="1960 · FIRST IMPLANT",
        name="THE PACEMAKER",
        badge="3M+",
        glow="#3DDC84",
        facts=[
            dict(text="SHRUNK FROM A TV CART TO A POCKET DISC", at="shrunk", col=GOLD),
            dict(text="NOW KEEPS MILLIONS OF HEARTS BEATING", at="millions", col=GREEN),
        ],
        lines=[
            "Until then, pacemakers were the size of a television cart plugged into a wall.",
            "Greatbatch's mistake shrunk it to fit inside the chest, keeping millions of hearts beating today.",
        ],
    ),
]

UPLOAD = {
    "title": "One Wrong Resistor Invented the Pacemaker ❤️ #shorts",
    "description": (
        "In 1956, electrical engineer Wilson Greatbatch reached into a resistor box for a 10,000-ohm "
        "part and accidentally soldered in a 1-megaohm resistor instead. The circuit began pulsing "
        "at the exact rhythm of a human heartbeat — leading to the first practical implantable pacemaker.\n\n"
        "Sources: National Inventors Hall of Fame, MIT Lemelson Archive, Smithsonian Institution.\n\n"
        "#history #inventions #science #thearchive #shorts"
    ),
    "tags": [
        "pacemaker invention",
        "wilson greatbatch",
        "accidental inventions",
        "hidden history",
        "medical history",
        "the archive",
        "shorts",
    ],
    "pinned": "Penicillin or the pacemaker — which accidental discovery changed the world more? 👇",
}
