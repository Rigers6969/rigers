"""How Do They Profit — Short 21: A $3,000 Designer Bag Costs $57 to Make."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-21-luxury-margin"
TITLE = "A $3,000 Designer Bag Costs $57 to Make — Here's Why"
HOOK = "$57 TO MAKE. $3,000 TO BUY."
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "WORTH IT OR PURE STATUS?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="price_split",
        tag="LUXURY HANDBAG BREAKDOWN",
        price="$3,000 TAG",
        sub="court & industry estimates for a luxury leather bag",
        rows=[
            dict(label="LEATHER, HARDWARE & LABOR", v=6, show="~$57 COST", col=BLUE, at="fifty"),
            dict(label="BRAND, STORES & PURE MARGIN", v=100, show="$2,943 GAP", col=GOLD, at="thousand"),
        ],
        verdict="50x MANUFACTURING COST",
        verdict_at="times",
        verdict_col=RED,
        lines=[
            "Italian court filings revealed a luxury designer handbag retailing for nearly three thousand dollars cost roughly fifty seven dollars to assemble.",
            "That is over fifty times its manufacturing cost — nearly three thousand dollars of pure brand gap.",
        ],
    ),
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#071210",
        bg1="#10251F",
        left=dict(name="NORMAL BRANDS", show="LOWER PRICE", sub="more buyers", col=BLUE, r=95, at="normal"),
        right=dict(name="LUXURY BRANDS", show="RAISE PRICE", sub="EVEN MORE DEMAND", col=GOLD, r=175, at="higher"),
        mid="VS",
        mid_at="higher",
        ratio="VEBLEN GOOD: HIGHER PRICE = MORE DESIRE",
        ratio_at="desire",
        ratio_col=GOLD,
        lines=[
            "Normal brands cut prices to sell more. Luxury brands do the exact opposite.",
            "Economists call it a Veblen good: the higher the price climbs, the more people desire the status signal.",
        ],
    ),
]

UPLOAD = {
    "title": "A $3,000 Designer Bag Costs $57 to Make — Here's Why 👜💸 #shorts",
    "description": (
        "Why do luxury fashion houses command 50x markups? Because Veblen goods invert normal "
        "supply-and-demand economics — scarcity and high prices are the product.\n\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#luxury #business #profitmath #howdotheyprofit #shorts"
    ),
    "tags": ["luxury brand margins", "designer bag cost", "veblen goods", "profit math", "how do they profit", "shorts"],
    "pinned": "If you won $10,000 today, would you spend $3,000 on a designer bag — yes or never? 👇",
}
