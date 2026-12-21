"""How They Profit Short #2 - Costco earns 2 cents per dollar. Scenes from htp01_costco."""
from shortcut import episode
src = episode("htp01_costco")
globals().update(src.look())
SCENES = src.pick(7, 8, 9, 11, 15, 16)
SLUG = "how-they-profit-short-002-costco-two-cents"
TITLE = "Costco makes 2 cents per dollar"
HOOK = "Costco earns 2 cents per dollar. So how does it make billions?"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
UPLOAD = {"title": "Costco Makes Just 2 Cents Per Dollar. So Where Do the Billions Come From? 💳 #shorts",
          "description": "Costco's stores barely make money. The real profit comes from somewhere else.\n\nSources: Costco annual report, fiscal 2026.\n\n#costco #business #money #howtheyprofit #shorts",
          "tags": ["costco", "how costco makes money", "costco membership", "business", "money", "how they profit"],
          "pinned": "Did you know the card was the real business? 💳👇"}
