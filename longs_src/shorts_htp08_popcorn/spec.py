"""How They Profit - cinema popcorn. AMC annual report 2025: food & beverage revenue 1,671.3M, its cost 327.0M; film exhibition
costs 1,275.2M; per guest: tickets 12.09, food and drink 7.62."""
from draw import RED, GREEN, GOLD
SLUG = "how-they-profit-short-008-cinema-popcorn"
TITLE = "Why cinema popcorn costs so much"
HOOK = "Why is cinema popcorn so expensive?"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100
SCENES = [
    dict(kind="stampicon", dark=True, lead=0.05, icon="popcorn", size=640, y=540, icon_at=0.0,
         notes=[dict(text="THE REAL PRODUCT", at="real", y=930, col=RED, size=46)],
         lines=["Movie theaters don't really live on movies. The real product is this."]),
    dict(kind="math", dark=True, title="AMC  ·  PER GUEST, 2025", rows=[
        dict(left="TICKET", right="$12.09", at=0.3), dict(left="FOOD + DRINK", right="$7.62", at="seven", col=RED)],
         lines=["At AMC, the average guest pays about twelve dollars for the ticket, and over seven for food and drinks."]),
    dict(kind="statement", dark=True, heads=[dict(text="ALMOST HALF", at=0.2, size=170, col=RED), dict(text="GOES TO THE STUDIOS", at="studios", size=100)],
         lines=["But almost half of that ticket money goes straight to the film studios."]),
    dict(kind="counter", dark=True, value=80, prefix="", suffix="¢", label="KEPT FROM EVERY FOOD DOLLAR", sub="before staff, rent and other bills", col=GREEN, at=0.3, count=2.4,
         lines=["From every dollar of popcorn and soda, they keep about eighty cents, before staff and rent."]),
    dict(kind="statement", dark=True, icon="popcorn", icon_size=280, heads=[dict(text="THE MOVIE IS THE BAIT", at="movie", hl={"bait": GOLD})],
         lines=["So the movie is the bait. The popcorn is the business."]),
]
UPLOAD = {"title": "Why Is Cinema Popcorn So Expensive? 🍿 #shorts",
          "description": "The movie brings you in. The popcorn pays the bills.\n\nSource: AMC Entertainment annual report, 2025 (food and beverage revenue $1,671.3M, cost $327.0M; film exhibition costs $1,275.2M).\n\n#business #movies #popcorn #money #shorts",
          "tags": ["movie theater popcorn", "amc", "why popcorn is expensive", "business", "money", "how they profit"],
          "pinned": "Do you buy the popcorn or sneak in snacks? 🍿👇"}
