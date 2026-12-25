"""How Do They Profit — Short 18: How All-You-Can-Eat Buffets Beat You (Even After 5 Plates)."""
from draw import BLUE, GOLD, GREEN, RED, WHITE

SLUG = "how-they-profit-short-18-buffet-math"
TITLE = "How All-You-Can-Eat Buffets Beat You (Even After 5 Plates)"
HOOK = "HOW BUFFETS BEAT YOU EVERY TIME"
CHANNEL = "HOW DO THEY PROFIT"
PILL = "#1E7F5C"
CTA = "WHAT'S YOUR PLATE RECORD?"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+6%", "+0Hz"
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    dict(
        kind="price_split",
        tag="THE $24 BUFFET PLATE",
        price="$24 ENTRY",
        sub="why the layout is engineered before you grab a fork",
        rows=[
            dict(label="FIRST ROW: RICE, PASTA & BREAD", v=14, show="$0.40 COST", col=GOLD, at="carbs"),
            dict(label="LAST ROW: STEAK & SHRIMP", v=75, show="TINY TONGS", col=RED, at="steak"),
            dict(label="SOFT DRINKS SOLD EXTRA", v=92, show="90% MARGIN", col=GREEN, at="soda"),
        ],
        verdict="YOUR STOMACH IS FULL BY ROW 3",
        verdict_at="heavy",
        verdict_col=RED,
        lines=[
            "Think you can bankrupt a twenty-four-dollar buffet by eating five plates?",
            "Look at the order: cheap carbs like rice, pasta and bread sit right at the start with giant spoons.",
            "Steak and shrimp hide at the very end behind tiny tongs — after your plate is already heavy.",
            "And the soda they sell on top carries a ninety percent profit margin.",
        ],
    ),
    dict(
        kind="versus_scale",
        stars=False,
        bg0="#071210",
        bg1="#10251F",
        left=dict(name="AVG GUEST FOOD COST", show="$5.50", sub="what most people eat", col=GOLD, r=95, at="five"),
        right=dict(name="TICKET + DRINK", show="$28.00", sub="paid at the door", col=GREEN, r=175, at="twenty"),
        mid="VS",
        mid_at="twenty",
        ratio="EVEN 5 PLATES STILL LOSES",
        ratio_at="average",
        ratio_col=GREEN,
        lines=[
            "The average guest eats barely five dollars fifty worth of wholesale food.",
            "Even if you crush five full plates, the twenty eight dollar table average next to you pays for it twice over.",
        ],
    ),
]

UPLOAD = {
    "title": "How All-You-Can-Eat Buffets Beat You (Even After 5 Plates) 🍽️ #shorts",
    "description": (
        "All-you-can-eat buffets aren't gambling on your appetite — they engineer plate sizes, "
        "serving spoons, food placement (high-margin carbs first, costly proteins last), and high-margin "
        "drinks so the average table costs a fraction of the entry price.\n\n"
        "Educational business breakdown only — not financial advice.\n\n"
        "#buffet #business #profitmath #howdotheyprofit #shorts"
    ),
    "tags": [
        "how buffets make money",
        "all you can eat math",
        "restaurant economics",
        "profit math",
        "business explained",
        "how do they profit",
        "shorts",
    ],
    "pinned": "What is the most plates you've ever cleared at a buffet? Be honest 👇",
}
