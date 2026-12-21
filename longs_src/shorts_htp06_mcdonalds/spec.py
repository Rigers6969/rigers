"""How They Profit Short #6 - McDonald's is a landlord. Template Short."""
from draw import RED, GREEN, GOLD, MUTED, INK
SLUG = "how-they-profit-short-006-mcdonalds-landlord"
TITLE = "McDonald's isn't a burger company"
HOOK = "McDonald's isn't really a burger company"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 100

SCENES = [
    dict(kind="statement", dark=True, lead=0.05, heads=[dict(text="NOT A BURGER COMPANY?", at=0.1, hl={"burger": RED})],
         lines=["Most people think McDonald's makes its money selling burgers."]),
    dict(kind="counter", dark=True, value=95, suffix="%", label="OF RESTAURANTS RUN BY FRANCHISEES", col=GOLD, at="ninety-five",
         lines=["But about ninety-five percent of its restaurants are run by franchisees."]),
    dict(kind="statement", dark=True, icon="store", icon_size=220, icon_at=0.1,
         heads=[dict(text="THEY PAY RENT + FEES", at="rent", hl={"rent": GOLD})],
         lines=["They pay McDonald's rent and fees, based on how much they sell."]),
    dict(kind="quote", dark=True, text="We are not technically in the food business. We are in the real estate business.",
         who="HARRY SONNEBORN, EARLY McDONALD'S FINANCE CHIEF", at=0.3, who_at="estate",
         lines=["An early finance chief, Harry Sonneborn, famously said: we are not technically in the food business, we are in the real estate business."]),
    dict(kind="statement", dark=True, heads=[dict(text="BURGERS PAY THE RENT", at=0.1, hl={"rent": GREEN})],
         lines=["The burgers pay the rent. And the rent pays McDonald's.", "Follow for how they really profit."]),
]
UPLOAD = {"title": "McDonald's Isn't Really a Burger Company 🍔 #shorts",
          "description": "About 95% of McDonald's restaurants are run by franchisees, who pay rent and fees. That's the real business.\n\nSources: McDonald's annual report (10-K); Harry Sonneborn quote as widely reported.\n\n#mcdonalds #business #realestate #money #shorts",
          "tags": ["mcdonalds", "mcdonalds real estate", "franchise", "business", "money", "how they profit"],
          "pinned": "Did you know McDonald's was a landlord? 🍔👇"}
