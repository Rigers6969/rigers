"""How Do They Profit — Short 22: How Amazon Uses Suppliers' Money to Grow for Free."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-22-amazon-float"
TITLE = "How Amazon Uses Suppliers' Money to Grow for Free"
HOOK = "AMAZON'S FREE MONEY TRICK"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "GENIUS OR UNFAIR?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="money",
        at="instant",
        goal=100,
        rows=[
            dict(name="YOU PAY AMAZON", sec=2, col=GREEN, at="seconds"),
            dict(name="AMAZON PAYS SUPPLIER", sec=60, col=RED, at="sixty"),
        ],
        lines=[
            "Watch what happens the instant you click Buy Now on Amazon.",
            "Your card pays Amazon in seconds — but Amazon doesn't pay the supplier for roughly sixty days.",
        ],
    ),
    dict(
        kind="price_split",
        tag="NEGATIVE WORKING CAPITAL",
        price="60-DAY FLOAT",
        sub="billions of dollars sitting in Amazon's bank before bills are due",
        rows=[
            dict(label="CASH COLLECTED FROM SHOPPERS", v=100, show="DAY 1", col=GREEN, at="day"),
            dict(label="SUPPLIER INVOICE PAID", v=20, show="DAY 60", col=GOLD, at="later"),
        ],
        verdict="SUPPLIERS FUND AMAZON'S GROWTH",
        verdict_at="growth",
        verdict_col=GREEN,
        lines=[
            "Every single order hands Amazon cash on day one while the bill isn't due until two months later.",
            "In finance, that's negative working capital — meaning suppliers literally fund Amazon's growth for free.",
        ],
    ),
]

UPLOAD = {
    "title": "How Amazon Uses Suppliers' Money to Grow for Free 📦💰 #shorts",
    "description": (
        "Amazon collects customer payments immediately while paying suppliers weeks later — "
        "creating a negative working capital cycle that generates billions in free operating float.\n\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#amazon #business #profitmath #howdotheyprofit #shorts"
    ),
    "tags": ["amazon business model", "negative working capital", "how amazon makes money", "profit math", "how do they profit", "shorts"],
    "pinned": "Is waiting 60 days to pay suppliers pure business genius or unfair to small sellers? 👇",
}
