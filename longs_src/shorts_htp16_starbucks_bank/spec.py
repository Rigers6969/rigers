"""How Do They Profit — Short 16: Why Starbucks Holds More Cash Than Most US Banks."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-16-starbucks-bank"
TITLE = "Why Starbucks Holds More Cash Than Most US Banks"
HOOK = "STARBUCKS IS SECRETLY A BANK"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "HOW MUCH IS ON YOUR APP?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="price_split",
        tag="STARBUCKS APP BALANCE",
        price="$1.8 BILLION",
        sub="loaded by customers before a single cup is poured",
        rows=[
            dict(label="PREPAID APP & GIFT CARD CASH", v=1.8, show="$1.8B", col=GREEN, at="billion"),
            dict(label="INTEREST STARBUCKS PAYS YOU", v=0.05, show="0.0%", col=RED, at="zero"),
        ],
        verdict="A $1.8B ZERO-INTEREST LOAN",
        verdict_at="loan",
        verdict_col=GREEN,
        lines=[
            "Starbucks holds around one point eight billion dollars on its app and gift cards.",
            "That is more deposits than most small American banks — and Starbucks pays you zero percent interest.",
            "Customers hand them a massive zero-interest loan.",
        ],
    ),
    dict(
        kind="price_split",
        tag="BREAKAGE · UNSPENT CARDS",
        price="$200M+ / YR",
        sub="gift card money that is NEVER redeemed",
        glow="#F2B632",
        rows=[
            dict(label="CASH KEPT WHEN CARDS ARE LOST", v=100, show="100% PROFIT", col=GOLD, at="profit"),
            dict(label="COFFEE BEANS ACTUALLY USED", v=1, show="$0 COST", col=BLUE, at="zero"),
        ],
        verdict="FREE MONEY WITHOUT A SINGLE CUP",
        verdict_at="bank",
        verdict_col=RED,
        lines=[
            "Even better: over two hundred million dollars a year sits on forgotten gift cards that never get spent.",
            "That turns straight into pure profit — with zero coffee beans used.",
            "No wonder they push the app so hard. You aren't just buying a latte, you're funding their bank.",
        ],
    ),
]

UPLOAD = {
    "title": "Why Starbucks Holds More Cash Than Most US Banks ☕💳 #shorts",
    "description": (
        "Starbucks holds roughly $1.8 billion in stored-value card and mobile app balances — an "
        "interest-free float larger than deposits at many US community banks, plus roughly $200M/year "
        "in unredeemed card breakage.\n\n"
        "Sources: Starbucks Form 10-K filings (Stored Value Card Liability & Breakage).\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#starbucks #business #profitmath #howdotheyprofit #shorts"
    ),
    "tags": [
        "starbucks business model",
        "starbucks bank",
        "how starbucks makes money",
        "profit math",
        "business explained",
        "how do they profit",
        "shorts",
    ],
    "pinned": "Check your Starbucks app right now — how much unused money are you lending them? 👇",
}
