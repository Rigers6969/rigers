"""How They Profit Short #1 - Costco's $1.50 hot dog. Template Short: only library scenes, no custom drawing.
Facts are from the checked long episode htp01_costco (see its UPLOAD sources)."""
from draw import RED, GREEN

SLUG = "how-they-profit-short-001-costco-hot-dog"
TITLE = "Why Costco's hot dog is still $1.50"
HOOK = "This hot dog costs the same as in 1985"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100

SCENES = [
    dict(kind="tag", dark=True, item="hotdog", price="$1.50", at="fifty", stamp="SINCE 1985", stamp_at="1985", lead=0.05,
         lines=["Costco's hot dog and drink costs a dollar fifty.", "The same price as in 1985."]),
    dict(kind="counter", dark=True, value=245, suffix=" MILLION", label="HOT DOG COMBOS SOLD", sub="fiscal year 2025",
         icon="hotdog", col=RED, at="two",
         lines=["They sold about two hundred and forty-five million of them in one year."]),
    dict(kind="quote", dark=True, text="If you raise the effing hot dog, I will kill you.",
         who="JIM SINEGAL, COSTCO CO-FOUNDER", who_sub="as told by former CEO Craig Jelinek", at=0.2, who_at="kill",
         lines=["When the CEO wanted to raise the price, the co-founder said: if you raise the effing hot dog, I will kill you."]),
    dict(kind="statement", dark=True, heads=[dict(text="CHEAP HOT DOG = BAIT", at=0.1, hl={"bait": RED})],
         lines=["Because the hot dog isn't the business. It's the bait."]),
    dict(kind="counter", dark=True, value=5.9, dec=1, prefix="$", suffix=" BILLION", label="MEMBERSHIP FEES IN ONE YEAR",
         col=GREEN, at="six",
         lines=["The real money? Membership cards. Almost six billion dollars a year.", "Follow for how they really profit."]),
]

UPLOAD = {
    "title": "Why Costco's Hot Dog Is Still $1.50 🌭 #shorts",
    "description": (
        "Costco's hot dog combo has cost $1.50 since 1985. Here's why they refuse to raise it.\n\n"
        "Sources: Costco annual reports (fiscal 2025); Craig Jelinek's account of Jim Sinegal's quote.\n\n"
        "#costco #business #money #howtheyprofit #shorts"
    ),
    "tags": ["costco", "costco hot dog", "how costco makes money", "business", "money", "how they profit"],
    "pinned": "Would you pay $65 a year just for the hot dog? 🌭👇",
}
