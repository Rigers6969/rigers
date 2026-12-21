"""How They Profit Short #5 - Costco gas, Visa and wages. Scenes 43, 44, 45 of htp01_costco."""
from shortcut import episode
src = episode("htp01_costco")
globals().update(src.look())
SCENES = src.pick(44, 45)
SLUG = "how-they-profit-short-005-costco-gas-visa"
TITLE = "Costco's hidden extras"
HOOK = "Costco only takes one credit card. Here's why."
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
UPLOAD = {"title": "Why Costco Only Takes One Credit Card 💳 #shorts",
          "description": "One credit card network and higher wages: Costco's hidden extras.\n\nSources: Costco annual report, fiscal 2025-2026.\n\n#costco #business #money #howtheyprofit #shorts",
          "tags": ["costco", "costco visa", "business", "money", "how they profit"],
          "pinned": "Would you switch cards just for Costco? 💳👇"}
