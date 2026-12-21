"""How They Profit Short #4 - the $4.99 chicken at the back. Scenes from htp01_costco."""
from shortcut import episode
src = episode("htp01_costco")
globals().update(src.look())
SCENES = src.pick(30, 31, 32)
SLUG = "how-they-profit-short-004-costco-chicken"
TITLE = "Why Costco's chicken is at the back"
HOOK = "Why the $4.99 chicken is at the back of the store"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
UPLOAD = {"title": "Why Costco's $4.99 Chicken Is at the Back of the Store 🍗 #shorts",
          "description": "157 million rotisserie chickens a year at $4.99. And you walk past everything else to get one.\n\nSources: Costco annual report, fiscal 2025.\n\n#costco #business #marketing #money #shorts",
          "tags": ["costco", "costco chicken", "rotisserie chicken", "store layout", "marketing", "how they profit"],
          "pinned": "Be honest: do you ever leave Costco with just the chicken? 🍗👇"}
