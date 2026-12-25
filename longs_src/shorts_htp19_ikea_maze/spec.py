"""How Do They Profit — Short 19: Why IKEA's $1 Hot Dog Makes Them Billions."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-19-ikea-maze"
TITLE = "Why IKEA's $1 Hot Dog Makes Them Billions"
HOOK = "IKEA LOSES MONEY ON PURPOSE"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "DID YOU EVER LEAVE WITH JUST 1 ITEM?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="price_split",
        tag="THE IKEA MAZE EFFECT",
        price="$1 HOT DOG",
        sub="cheap food at the exit rewires your memory of the bill",
        rows=[
            dict(label="WHAT YOU PLANNED TO BUY", v=25, show="1 LAMP ($20)", col=BLUE, at="lamp"),
            dict(label="WHAT YOU WALK OUT WITH", v=100, show="$180 CART", col=GREEN, at="hundred"),
        ],
        verdict="THE ONE-WAY MAZE WINS",
        verdict_at="maze",
        verdict_col=RED,
        lines=[
            "You walk into IKEA planning to buy one twenty-dollar lamp.",
            "Instead, their one-way showroom maze forces you past every room in the house — and you walk out with a hundred-and-eighty-dollar cart.",
        ],
    ),
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#071210",
        bg1="#10251F",
        left=dict(name="HOT DOG PROFIT", show="~$0", sub="sold at cost at exit", col=GOLD, r=70, at="exit"),
        right=dict(name="IKEA FOOD + STORE", show="$45B+ / YR", sub="global sales machine", col=GREEN, r=175, at="billions"),
        mid="→",
        mid_at="billions",
        ratio="CHEAP EXIT = HAPPY MEMORY",
        ratio_at="memory",
        ratio_col=GREEN,
        lines=[
            "Then right after checkout, they hand you a one-dollar hot dog at the exit.",
            "Psychologists call it the peak-end rule: your brain forgets the big bill and leaves with a cheap, happy memory — driving billions in repeat visits.",
        ],
    ),
]

UPLOAD = {
    "title": "Why IKEA's $1 Hot Dog Makes Them Billions 🌭🛋️ #shorts",
    "description": (
        "IKEA's one-way showroom layout and ultra-cheap bistro food at the exit use the peak-end "
        "effect so shoppers remember the trip as a bargain even after filling their cart.\n\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#ikea #business #profitmath #howdotheyprofit #shorts"
    ),
    "tags": ["ikea business model", "ikea hot dog", "ikea maze", "profit math", "how do they profit", "shorts"],
    "pinned": "Be honest — have you EVER walked out of IKEA with only the one thing you came for? 👇",
}
