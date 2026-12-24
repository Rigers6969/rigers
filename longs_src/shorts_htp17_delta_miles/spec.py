"""How Do They Profit — Short 17: Why Airlines Make More From Credit Cards Than Flights."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-17-delta-miles"
TITLE = "Why Airlines Make More From Credit Cards Than Flights"
HOOK = "AIRLINES DON'T MAKE MONEY FLYING"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "WORTH THE ANNUAL FEE?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#071210",
        bg1="#10251F",
        left=dict(name="FLYING PASSENGERS", show="~2%", sub="razor-thin ticket margin", col=RED, r=85, at="flying"),
        right=dict(name="SELLING MILES", show="$7 BILLION", sub="paid by Amex to Delta", col=GREEN, r=175, at="seven"),
        mid="VS",
        mid_at="seven",
        ratio="A CREDIT CARD COMPANY WITH WINGS",
        ratio_at="wings",
        ratio_col=GREEN,
        lines=[
            "Flying a jet across the ocean is brutally expensive — airlines barely scrape a two percent margin on tickets.",
            "Yet Delta collected around seven billion dollars a year simply selling frequent-flyer miles to American Express.",
            "Modern airlines aren't really travel companies. They are credit card companies with wings.",
        ],
    ),
    dict(
        kind="price_split",
        tag="THE MILEAGE MONEY MACHINE",
        price="1¢ -> 0.5¢",
        sub="banks pay cash today; airlines deliver empty seats later",
        rows=[
            dict(label="CASH BANKS PAY PER MILE TODAY", v=100, show="UPFRONT CASH", col=GREEN, at="cash"),
            dict(label="COST OF AN EMPTY SEAT LATER", v=18, show="NEARLY FREE", col=GOLD, at="empty"),
        ],
        verdict="VALUED HIGHER THAN THE AIRLINE",
        verdict_at="loyalty",
        verdict_col=BLUE,
        lines=[
            "Every time you swipe an airline card, the bank buys miles from the airline in cold hard cash today.",
            "Months later, the airline hands you a seat that would have flown empty anyway.",
            "That's why major airline loyalty programs are worth more on paper than the actual airplanes.",
        ],
    ),
]

UPLOAD = {
    "title": "Why Airlines Make More From Credit Cards Than Flights ✈️💳 #shorts",
    "description": (
        "Jet fuel, planes, and crews leave airlines with razor-thin ticket margins — yet co-branded "
        "credit card partnerships bring in billions in upfront high-margin cash every year (Delta's "
        "American Express partnership alone exceeded $7B annually).\n\n"
        "Sources: Delta Air Lines Investor Day & Form 10-K filings.\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#airlines #business #profitmath #howdotheyprofit #shorts"
    ),
    "tags": [
        "how airlines make money",
        "delta american express",
        "frequent flyer miles business",
        "profit math",
        "business explained",
        "how do they profit",
        "shorts",
    ],
    "pinned": "Do you actually use airline miles — or do you prefer straight cash back? 👇",
}
