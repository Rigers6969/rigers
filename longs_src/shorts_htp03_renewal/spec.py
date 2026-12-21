"""How They Profit Short #3 - why nobody cancels Costco. Scenes from htp01_costco."""
from shortcut import episode
src = episode("htp01_costco")
globals().update(src.look())
SCENES = src.pick(20, 21, 22, 18)
SLUG = "how-they-profit-short-003-costco-renewal"
TITLE = "Why nobody cancels Costco"
HOOK = "92% of people pay this fee again. Every year."
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
UPLOAD = {"title": "Why Almost Nobody Cancels Costco 🛒 #shorts",
          "description": "About 92% of Costco members in the US and Canada renew every year. Here's the psychology behind it.\n\nSources: Costco annual report, fiscal 2026.\n\n#costco #psychology #business #money #shorts",
          "tags": ["costco", "costco membership", "renewal rate", "business psychology", "money", "how they profit"],
          "pinned": "Are you a Costco member? Is it worth it? 👇"}
