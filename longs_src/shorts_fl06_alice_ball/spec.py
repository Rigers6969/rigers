"""The Forgotten Lab Short #6 - Alice Ball and the leprosy treatment. Template Short."""
from draw import RED, GOLD
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.0"
SLUG = "the-forgotten-lab-short-006-alice-ball"
TITLE = "She found a leprosy treatment. A man took the credit."
HOOK = "She found a leprosy treatment. A man took the credit."

SCENES = [
    dict(kind="portrait_w", dark=True, name=["ALICE", "BALL"], name_size=112, years="1892  –  1916", plate="CHEMIST, HAWAII",
         info=[dict(text="AGE 23", at="twenty-three"), dict(text="LEPROSY TREATMENT", at="leprosy")], lead=0.05,
         lines=["In 1915, a twenty-three-year-old chemist named Alice Ball found a way to treat leprosy."]),
    dict(kind="stampicon", dark=True, icon="microscope", size=480, y=520, icon_at=0.2, title="A TREATMENT YOU COULD INJECT", title_at="injected",
         lines=["She turned oil from the chaulmoogra tree into a form that could be injected."]),
    dict(kind="stampicon", dark=True, icon="headstone", size=460, y=520, icon_at=0.2, title="DIED AT 24", title_at="twenty-four",
         lines=["But she died in 1916, at just twenty-four, before she could publish it."]),
    dict(kind="quote", dark=True, text="The Dean Method", at=0.3, size=110, who="WHAT HER WORK WAS CALLED", who_at="called",
         lines=["Then the president of her college carried on her work, and it was called the Dean Method."]),
    dict(kind="statement", dark=True, heads=[dict(text="IT WAS THE BALL METHOD", at=0.1, hl={"ball": GOLD})],
         lines=["A colleague gave her credit in 1922, but her name was forgotten for decades.", "Today, it's called the Ball Method."]),
]
UPLOAD = {"title": "She Found a Leprosy Treatment. A Man Took the Credit. #shorts",
          "description": "Alice Ball, a 23-year-old chemist in Hawaii, made the first injectable leprosy treatment from chaulmoogra oil. She died at 24, and her work was called the Dean Method.\n\n#history #aliceball #womeninscience #forgottenhistory #shorts",
          "tags": ["alice ball", "ball method", "leprosy", "women in science", "history", "the forgotten lab"],
          "pinned": "How many other discoveries had the wrong name on them? 👇"}
