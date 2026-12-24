"""THE Archive — Short 18: A Melted Chocolate Bar Invented the Microwave."""
from draw import GOLD, GREEN, RED, WHITE

SLUG = "the-archive-short-18-microwave"
TITLE = "A Melted Chocolate Bar Invented the Microwave"
HOOK = "A MELTED CANDY BAR INVENTED THIS"
CHANNEL = "THE ARCHIVE"
PILL = "#8A2B1E"
CTA = "WHAT ELSE WAS AN ACCIDENT?"
THEME = "archive"
MUSIC = "doc"
BPM = 76
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="archive_reveal",
        year="MASSACHUSETTS · 1945",
        name="PERCY SPENCER",
        badge="1945",
        facts=[
            dict(text="TESTING A MILITARY RADAR TUBE", at="radar", col=GOLD),
            dict(text="THE PEANUT BAR IN HIS POCKET MELTED", at="pocket", col=RED),
        ],
        lines=[
            "In 1945, self-taught engineer Percy Spencer stood in front of an active radar tube.",
            "Seconds later, the peanut chocolate bar in his shirt pocket turned into warm goo.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="THE NEXT TEST",
        name="POPCORN & AN EGG",
        badge="POP!",
        glow="#F2B632",
        facts=[
            dict(text="UNPOPPED CORN KERNELS EXPLODED IN SECONDS", at="popcorn", col=GOLD),
            dict(text="THE EGG BURST RIGHT IN A COWORKER'S FACE", at="egg", col=RED),
        ],
        lines=[
            "Curious, he held raw popcorn kernels near the beam. They exploded all over the lab.",
            "Next he tried an egg — it cooked so fast from the inside that it popped in a skeptical colleague's face.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="1947 · RADARANGE",
        name="THE MICROWAVE",
        badge="90%+",
        glow="#3DDC84",
        facts=[
            dict(text="FIRST MODEL: 750 POUNDS AND $5,000", at="pounds", col=GOLD),
            dict(text="TODAY IN OVER 90% OF US KITCHENS", at="candy", col=GREEN),
        ],
        lines=[
            "The first commercial unit weighed seven hundred and fifty pounds and cost five thousand dollars.",
            "All because one engineer kept a candy bar in his pocket.",
        ],
    ),
]

UPLOAD = {
    "title": "A Melted Chocolate Bar Invented the Microwave 🍫 #shorts",
    "description": (
        "In 1945, Raytheon engineer Percy Spencer noticed a peanut cluster bar melting in his pocket "
        "while standing beside an active magnetron radar tube. After testing popcorn kernels and an egg, "
        "he patented the microwave oven.\n\n"
        "Sources: National Inventors Hall of Fame, Raytheon Historical Archives, Smithsonian Magazine.\n\n"
        "#history #inventions #microwave #thearchive #shorts"
    ),
    "tags": [
        "microwave invention",
        "percy spencer",
        "accidental inventions",
        "hidden history",
        "the archive",
        "shorts",
    ],
    "pinned": "Could you survive a whole month without a microwave? Yes or no? 👇",
}
