"""THE Archive — Short 20: A Walk With His Dog Invented Velcro."""
from draw import GOLD, GREEN, RED, WHITE

SLUG = "the-archive-short-20-velcro-dog"
TITLE = "A Walk With His Dog Invented Velcro"
HOOK = "A DOG WALK INVENTED VELCRO"
CHANNEL = "THE ARCHIVE"
PILL = "#8A2B1E"
CTA = "NATURE ALWAYS WINS"
THEME = "archive"
MUSIC = "doc"
BPM = 78
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="archive_reveal",
        year="SWITZERLAND · 1941",
        name="GEORGE DE MESTRAL",
        badge="1941",
        facts=[
            dict(text="CAME HOME COVERED IN PRICKLY BURRS", at="burrs", col=GOLD),
            dict(text="PUT ONE UNDER HIS MICROSCOPE", at="microscope", col=GREEN),
        ],
        lines=[
            "In 1941, Swiss engineer George de Mestral came home from hunting with his dog covered in annoying prickly burrs.",
            "Instead of just brushing them off, he put one under his microscope.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="TINY NATURAL HOOKS",
        name="HOOK & LOOP",
        badge="HOOK",
        glow="#F2B632",
        facts=[
            dict(text="HUNDREDS OF MICROSCOPIC HOOKS", at="hooks", col=GOLD),
            dict(text="SNAPPED ONTO TINY LOOPS IN FUR & CLOTH", at="loops", col=GREEN),
        ],
        lines=[
            "He saw hundreds of microscopic hooks grabbing onto the tiny loops in his dog's fur and his wool trousers.",
            "He spent eight years copying nature in nylon.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="FROM SHOES TO APOLLO",
        name="VELCRO",
        badge="NASA",
        glow="#3DDC84",
        facts=[
            dict(text="FASHION DESIGNERS LAUGHED AT FIRST", at="laughed", col=RED),
            dict(text="NASA USED IT TO HOLD GEAR IN ZERO GRAVITY", at="gravity", col=GREEN),
        ],
        lines=[
            "Fashion designers laughed at it — until NASA adopted it to stop tools floating away in zero gravity.",
            "All because one man stayed curious after walking his dog.",
        ],
    ),
]

UPLOAD = {
    "title": "A Walk With His Dog Invented Velcro 🐕🔬 #shorts",
    "description": (
        "In 1941, Swiss engineer George de Mestral inspected burdock burrs stuck to his dog under a "
        "microscope, discovered microscopic hooks, and invented Velcro — later made famous by NASA.\n\n"
        "Sources: National Inventors Hall of Fame, Smithsonian Magazine.\n\n"
        "#history #inventions #velcro #thearchive #shorts"
    ),
    "tags": ["velcro invention", "george de mestral", "biomimicry", "accidental inventions", "the archive", "shorts"],
    "pinned": "Sneakers with laces or Velcro — which one is secretly superior? 👇",
}
