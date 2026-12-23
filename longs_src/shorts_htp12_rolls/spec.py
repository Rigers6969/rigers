"""How They Profit - Rolls-Royce vs Toyota volume. Rolls-Royce 2025 deliveries: 5,664 (BMW Group). Toyota + Lexus 2025 sales: about 10.5 million
= about 1,200 an hour, so 5,664 cars = 4.7 hours. 5,664 / 365 = 15.5 a day. Rival: 'why Rolls-Royce is so expensive' 66K views."""
from draw import RED, GOLD
SLUG = "how-they-profit-short-012-rolls-royce-few-cars"
TITLE = "Why Rolls-Royce sells so few cars"
HOOK = "Why Rolls-Royce sells so few cars"
CHANNEL = "HOW THEY PROFIT"
VOICE = "kokoro:am_michael@1.08"
BPM = 96
SCENES = [
    dict(kind="statement", dark=True, lead=0.05, heads=[dict(text="TOYOTA: 5 HOURS", at=0.0, size=130), dict(text="ROLLS-ROYCE: 1 YEAR", at="year", size=110, hl={"year": GOLD})],
         lines=["Toyota sells more cars in five hours than Rolls-Royce sells in a whole year."]),
    dict(kind="counter", value=5664, label="ROLLS-ROYCES IN 2025", sub="for the whole world", col=RED, at=0.2, count=1.6,
         lines=["Just five thousand, six hundred and sixty-four, for the entire planet. About fifteen a day."]),
    dict(kind="statement", dark=True, icon="tag", icon_size=260, heads=[dict(text="NOT A CAR. A COMMISSION.", at="commission", size=92, hl={"commission": GOLD})],
         lines=["Because it doesn't really sell cars. It sells a commission, like a painting."]),
    dict(kind="checklist", dark=True, icon="hand", title="MADE FOR ONE PERSON", items=[
        dict(text="YOUR OWN PAINT", at="paint"), dict(text="YOUR OWN WOOD", at="wood"), dict(text="STARS IN THE ROOF", at="stars")],
         lines=["Your own paint colour. Your own wood. Even tiny stars in the roof, in the pattern you choose."]),
    dict(kind="statement", dark=True, heads=[dict(text="TOYOTA SELLS MORE", at=0.2), dict(text="ROLLS-ROYCE SELLS RARE", at="rare", hl={"rare": GOLD})],
         lines=["Toyota makes money by selling more. Rolls-Royce makes it by selling rare."]),
]
UPLOAD = {"title": "Toyota Sells More in 5 Hours Than Rolls-Royce in a YEAR 🚗 #shorts",
          "description": "Rolls-Royce delivered 5,664 cars in 2025. Toyota and Lexus sold about 10.5 million, or roughly 1,200 every hour.\n\nSources: BMW Group and Toyota 2025 sales figures.\n\n#business #rollsroyce #toyota #cars #shorts",
          "tags": ["rolls royce", "toyota", "why is rolls royce so expensive", "luxury cars", "business", "how they profit"],
          "pinned": "If you could order one, what colour would it be? 👇"}
