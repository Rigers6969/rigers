"""THE Archive — Short 21: A Spiteful Chef Accidentally Invented Potato Chips."""
from draw import GOLD, GREEN, RED, WHITE

SLUG = "the-archive-short-21-potato-chips"
TITLE = "A Spiteful Chef Accidentally Invented Potato Chips"
HOOK = "INVENTED OUT OF PURE SPITE"
CHANNEL = "THE ARCHIVE"
PILL = "#8A2B1E"
CTA = "BEST REVENGE EVER?"
THEME = "archive"
MUSIC = "doc"
BPM = 82
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="archive_reveal",
        year="NEW YORK · 1853",
        name="SARATOGA SPRINGS",
        badge="1853",
        facts=[
            dict(text="A PICKY DINER SENT HIS FRIES BACK TWICE", at="twice", col=RED),
            dict(text="'TOO THICK! TOO SOGGY!'", at="thick", col=GOLD),
        ],
        lines=[
            "In 1853, a picky diner at a New York resort sent his fried potatoes back to the kitchen twice.",
            "He complained they were too thick and too soggy.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="THE CHEF'S REVENGE",
        name="PAPER-THIN & BURNT",
        badge="CRISP",
        glow="#F2B632",
        facts=[
            dict(text="SLICED RAZOR-THIN SO A FORK COULDN'T STAB THEM", at="fork", col=GOLD),
            dict(text="FRIED ROCK-CRISP AND BURIED IN SALT", at="salt", col=RED),
        ],
        lines=[
            "Furious, the chef sliced a potato paper-thin so you couldn't even stab it with a fork, fried it crisp, and buried it in salt.",
            "He expected the customer to hate them.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="INSTANT OBSESSION",
        name="THE POTATO CHIP",
        badge="$35B+",
        glow="#3DDC84",
        facts=[
            dict(text="THE DINER LOVED THEM AND ORDERED MORE", at="loved", col=GREEN),
            dict(text="TODAY A $35 BILLION GLOBAL SNACK EMPIRE", at="billion", col=GOLD),
        ],
        lines=[
            "Instead, the customer loved them and ordered another plate — launching a thirty-five billion dollar snack empire out of pure spite.",
        ],
    ),
]

UPLOAD = {
    "title": "A Spiteful Chef Accidentally Invented Potato Chips 🥔🧂 #shorts",
    "description": (
        "According to culinary legend in 1853 Saratoga Springs, New York, a frustrated chef sliced "
        "potatoes paper-thin and over-salted them for a picky guest — accidentally creating the Saratoga chip.\n\n"
        "#history #foodhistory #inventions #thearchive #shorts"
    ),
    "tags": ["potato chip invention", "saratoga chips", "food history", "accidental inventions", "the archive", "shorts"],
    "pinned": "Plain salted, barbecue, or sour cream & onion — what's the #1 chip flavor? 👇",
}
