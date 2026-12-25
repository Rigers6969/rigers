"""THE Archive — Short 19: The Failed Glue That Made Billions (Post-it Notes)."""
from draw import GOLD, GREEN, RED, WHITE

SLUG = "the-archive-short-19-postit-glue"
TITLE = "The Failed Glue That Made Billions (Post-it Notes)"
HOOK = "A TOTAL FAILURE MADE BILLIONS"
CHANNEL = "THE ARCHIVE"
PILL = "#8A2B1E"
CTA = "WHAT'S YOUR FAVORITE ACCIDENT?"
THEME = "archive"
MUSIC = "doc"
BPM = 78
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="archive_reveal",
        year="3M LABS · 1968",
        name="SPENCER SILVER",
        badge="FAIL",
        facts=[
            dict(text="GOAL: SUPER-STRONG AEROSPACE GLUE", at="strong", col=GOLD),
            dict(text="RESULT: SO WEAK IT PEELED RIGHT OFF", at="weak", col=RED),
        ],
        lines=[
            "In 1968, chemist Spencer Silver tried to invent a super strong glue for airplanes.",
            "Instead, he failed completely — his glue was so weak it peeled straight off without leaving a mark.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="SIX YEARS LATER · 1974",
        name="ART FRY'S CHOIR BOOK",
        badge="1974",
        glow="#F2B632",
        facts=[
            dict(text="HIS PAPER BOOKMARKS KEPT FALLING OUT", at="bookmarks", col=GOLD),
            dict(text="HE COATED THEM WITH THE 'USELESS' GLUE", at="useless", col=GREEN),
        ],
        lines=[
            "For six years nobody wanted it — until his coworker Art Fry got annoyed that bookmarks kept falling out of his church choir book.",
            "He brushed that useless weak glue onto yellow scrap paper.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="1980 · WORLDWIDE HIT",
        name="POST-IT NOTES",
        badge="50B+",
        glow="#3DDC84",
        facts=[
            dict(text="OVER 50 BILLION NOTES SOLD EVERY YEAR", at="billion", col=GREEN),
            dict(text="ALL FROM ONE 'FAILED' EXPERIMENT", at="failed", col=GOLD),
        ],
        lines=[
            "Today, over fifty billion Post-it Notes are sold every single year — all because nobody threw away a failed experiment.",
        ],
    ),
]

UPLOAD = {
    "title": "The Failed Glue That Made Billions (Post-it Notes) 🟨 #shorts",
    "description": (
        "In 1968, 3M chemist Spencer Silver accidentally created a weak, reusable adhesive. "
        "Six years later, colleague Art Fry used it to keep bookmarks in his hymnal — inventing Post-it Notes.\n\n"
        "Sources: 3M Innovation Archive, National Inventors Hall of Fame.\n\n"
        "#history #inventions #postit #thearchive #shorts"
    ),
    "tags": ["post it notes invention", "spencer silver", "art fry", "accidental inventions", "the archive", "shorts"],
    "pinned": "What is the best 'mistake' invention ever — Post-it Notes, the microwave, or penicillin? 👇",
}
