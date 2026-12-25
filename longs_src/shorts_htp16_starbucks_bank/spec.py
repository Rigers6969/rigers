"""How Do They Profit — Pilot #1 (Editorial Graphic-Novel / Zelva Style).

Why Starbucks Holds More Cash Than Most US Banks.
Native 1080x1920, 30 fps, fast illustrated cuts, bold bright-yellow 1-3 word
outlined captions, zero top banner, smooth 2.5D Ken Burns camera motion & foley SFX.
"""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-16-starbucks-bank"
TITLE = "Why Starbucks Holds More Cash Than Most US Banks"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#FFE02E"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+8%", "+0Hz"
BPM = 104
NATIVE_1080 = True
CAPTION_STYLE = "zelva"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="cinematic",
        image="frames/01_hook_coffee_vault.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["coins", "steam", "light_sweep"],
        sfx="boom",
        lead=0.04,
        gap=0.07,
        hold=0.06,
        lines=["You think Starbucks sells coffee. Really, they run a billion-dollar bank."],
    ),
    dict(
        kind="cinematic",
        image="frames/02_customer_loading_app.jpg",
        motion="pan_right",
        transition="whip_left",
        fx=["coins", "sparkles"],
        sfx="pop",
        lead=0.04,
        gap=0.07,
        hold=0.06,
        lines=["Every morning, millions of customers load cash onto the Starbucks app before buying a single cup."],
    ),
    dict(
        kind="cinematic",
        image="frames/03_giant_coin_pile.jpg",
        motion="zoom_in",
        transition="whip_zoom",
        fx=["coins", "light_sweep", "speed_lines"],
        sfx="whoosh",
        impact_at="billion",
        impact_sfx="stamp",
        lead=0.04,
        gap=0.07,
        hold=0.06,
        callout="$1.8 BILLION",
        callout_sub="MORE THAN MOST US BANKS",
        callout_at="billion",
        callout_col=GOLD,
        callout_y=250,
        lines=["Add it up, and Starbucks sits on roughly one point eight billion dollars — more deposits than most small American banks."],
    ),
    dict(
        kind="cinematic",
        image="frames/04_zero_interest.jpg",
        motion="zoom_out",
        transition="whip_right",
        fx=["gold_dust", "speed_lines"],
        impact_at="zero",
        impact_sfx="boom",
        sfx="pop",
        callout="0.0% INTEREST",
        callout_at="zero",
        callout_col=RED,
        callout_y=250,
        lead=0.04,
        gap=0.07,
        hold=0.06,
        lines=["The catch? A real bank pays you interest. Starbucks pays you zero."],
    ),
    dict(
        kind="cinematic",
        image="frames/05_rocket_expansion.jpg",
        motion="tilt_up",
        transition="whip_zoom",
        fx=["rocket_fire", "coins", "speed_lines"],
        sfx="riser",
        lead=0.04,
        gap=0.07,
        hold=0.06,
        lines=["They use that free zero-interest loan to expand stores globally — and over two hundred million dollars a year sits on forgotten cards forever."],
    ),
    dict(
        kind="price_split",
        tag="UNSPENT GIFT CARD BREAKAGE",
        price="$200M+ / YR",
        sub="pure profit — zero coffee beans roasted",
        glow="#FFE02E",
        rows=[
            dict(label="CASH KEPT FROM LOST CARDS", v=100, show="100% PROFIT", col=GOLD, at="profit"),
            dict(label="COFFEE BEANS ACTUALLY USED", v=1, show="$0 COST", col=BLUE, at="zero"),
        ],
        verdict="YOU'RE FUNDING THEIR BANK",
        verdict_at="bank",
        verdict_col=GREEN,
        lead=0.04,
        gap=0.07,
        hold=0.18,
        lines=[
            "That turns straight into pure profit, with zero coffee beans roasted.",
            "Next time you reload the app, remember — you're not just buying a latte, you're funding a bank.",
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
