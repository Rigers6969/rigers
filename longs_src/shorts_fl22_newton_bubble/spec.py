"""THE Archive — Short 22: How Isaac Newton Lost $4 Million in One Stock Bubble."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "the-archive-short-22-newton-bubble"
TITLE = "How Isaac Newton Lost $4 Million in One Stock Bubble"
HOOK = "GENIUS AT PHYSICS. WRECKED BY FOMO."
CHANNEL = "THE ARCHIVE"
PILL = "#8A2B1E"
CTA = "WOULD YOU HAVE SOLD EARLY?"
THEME = "archive"
MUSIC = "doc"
BPM = 78
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#140E09",
        bg1="#261A10",
        left=dict(name="FIRST TRADE", show="+100%", sub="doubled his money early", col=GREEN, r=115, at="doubled"),
        right=dict(name="FOMO BUYBACK", show="-$4 MILLION", sub="in today's money", col=RED, r=178, at="four"),
        mid="→",
        mid_at="four",
        ratio="SMARTEST MAN ALIVE BOUGHT THE TOP",
        ratio_at="top",
        ratio_col=RED,
        lines=[
            "In 1720, Sir Isaac Newton bought South Sea Company stock, doubled his money, and smartly cashed out.",
            "Then he watched his friends keep getting richer — gave in to FOMO, bought back in near the top, and lost roughly four million dollars in today's money.",
        ],
    ),
    dict(
        kind="archive_reveal",
        year="LONDON · 1720",
        name="ISAAC NEWTON",
        badge="1720",
        glow="#F2B632",
        facts=[
            dict(text="INVENTED CALCULUS AND EXPLAINED GRAVITY", at="gravity", col=GOLD),
            dict(text="'I CAN CALCULATE THE STARS, NOT HUMAN MADNESS'", at="madness", col=RED),
        ],
        lines=[
            "The man who invented calculus and explained gravity reportedly sighed: I can calculate the motions of the heavenly bodies, but not the madness of people.",
            "He forbade anyone from even saying 'South Sea' in his presence for the rest of his life.",
        ],
    ),
]

UPLOAD = {
    "title": "How Isaac Newton Lost $4 Million in One Stock Bubble 📉🧠 #shorts",
    "description": (
        "In the 1720 South Sea Bubble, Sir Isaac Newton doubled his money early, exited, then "
        "re-entered near the peak out of FOMO — losing roughly £20,000 (millions in today's purchasing power).\n\n"
        "Sources: Royal Society Archives, Financial History of the South Sea Bubble.\n"
        "Historical story only — not financial advice.\n\n"
        "#history #isaacnewton #southseabubble #thearchive #shorts"
    ),
    "tags": ["isaac newton", "south sea bubble", "history of finance", "hidden history", "the archive", "shorts"],
    "pinned": "Even Isaac Newton couldn't beat FOMO — what's the worst financial decision you've ever seen? 👇",
}
