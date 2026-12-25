"""How Do They Profit — Short 20: Why a $10 Razor Costs You $500."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-20-razor-trap"
TITLE = "Why a $10 Razor Handle Costs You $500 Over Time"
HOOK = "THE $10 RAZOR TRAP"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "WHAT OTHER PRODUCT DOES THIS?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+7%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#071210",
        bg1="#10251F",
        left=dict(name="THE HANDLE", show="$10 ONCE", sub="sold near cost", col=BLUE, r=70, at="ten"),
        right=dict(name="REFILL BLADES", show="$500+", sub="over a few years", col=RED, r=178, at="five"),
        mid="→",
        mid_at="five",
        ratio="4,000% MARKUP ON BLADES",
        ratio_at="markup",
        ratio_col=RED,
        lines=[
            "Ever wonder why a brand-new razor handle costs just ten dollars — sometimes even mailed free?",
            "Because once you own that handle, you are locked into five hundred dollars of proprietary refill blades.",
            "Those tiny cartridges cost pennies to stamp out, carrying a massive markup.",
        ],
    ),
    dict(
        kind="price_split",
        tag="THE RAZOR-AND-BLADE MODEL",
        price="LOCK-IN MATH",
        sub="same trick across printers, coffee pods & game consoles",
        rows=[
            dict(label="CHEAP HARDWARE (THE HOOK)", v=12, show="NEAR $0 PROFIT", col=BLUE, at="hardware"),
            dict(label="PROPRIETARY REFILLS", v=100, show="80%+ MARGIN", col=GREEN, at="refills"),
        ],
        verdict="GIVE THE HANDLE, SELL THE BLADES",
        verdict_at="blades",
        verdict_col=GREEN,
        lines=[
            "Printers with ink, coffee machines with pods, consoles with games — the hardware is just the hook.",
            "The real empire is built on the refills: give away the handle, sell the blades forever.",
        ],
    ),
]

UPLOAD = {
    "title": "Why a $10 Razor Handle Costs You $500 Over Time 🪒💵 #shorts",
    "description": (
        "The razor-and-blade model sells durable hardware near cost to lock customers into "
        "high-margin proprietary refills — used across razors, printers, coffee pods, and consoles.\n\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#business #profitmath #economics #howdotheyprofit #shorts"
    ),
    "tags": ["razor and blade model", "gillette business model", "profit math", "business explained", "how do they profit", "shorts"],
    "pinned": "Which subscription or refill trap annoys you the most — razor blades, printer ink, or coffee pods? 👇",
}
