"""What If Lab - the scale while Earth spins faster (person at the equator). Same format as our winner (weigh, x2.3 and up).
Effective weight = 70 x (1 - n^2 x 0.00346) (centrifugal share at the equator = 0.346% of g today; oblateness ignored).
5x 64 kg, 10x 46 kg, 15x 15.5 kg, 17x 0. Day length = 24 h / n: 4.8 h, 2.4 h, 1.6 h, 1 h 25 min."""
SLUG = "what-if-lab-020-your-weight-if-earth-spun-faster"
TITLE = "Your weight if Earth spun faster and faster"
HOOK = "What if Earth spun faster and faster?"
CHANNEL = "WHAT IF LAB"
PILL = "#2B6CF0"
VOICE = "kokoro:am_michael@1.08"
BPM = 110
SCENES = [
    dict(kind="world", act="weigh", world="earth", name="5X FASTER", sub="A DAY LASTS 5 HOURS", kg=64, show="64 KG", sky=("#0B2A5C", "#7FB6EE"), stars=False, lead=0.05,
         lines=["Speed up the Earth, and you get lighter. At five times, seventy kilos becomes sixty-four."]),
    dict(kind="world", act="weigh", world="earth", name="10X FASTER", sub="A DAY LASTS 2.4 HOURS", kg=46, show="46 KG", sky=("#40202E", "#D98A62"), stars=False, col="#3DDC84",
         lines=["At ten times, you're down to forty-six. The spin is trying to throw you off."]),
    dict(kind="world", act="weigh", world="earth", name="15X FASTER", sub="THE OCEANS RUSH TO THE EQUATOR", kg=15.5, show="15 KG", sky=("#0B1C38", "#3F78A8"), stars=False, col="#3DDC84",
         lines=["At fifteen, you weigh as much as a small dog. And the oceans are piling up around the equator."]),
    dict(kind="world", act="weigh", world="earth", name="17X FASTER", sub="A DAY LASTS 85 MINUTES", kg=0, show="0 KG", col="#FF5A4F",
         lines=["At seventeen times, the scale says zero. You weigh nothing."]),
    dict(kind="world", act="jump", world="earth", name="18X FASTER", g=0.01, ppm=100, fly=900, once=True,
         lines=["One step more, and the Earth lets go of you."]),
]
UPLOAD = {"title": "Your Weight If Earth Spun Faster and Faster 🌍😱 #shorts",
          "description": "A 70 kg person stands on a scale at the equator while the Earth spins 5x, 10x, 15x and 17x faster.\n\nToday the spin already makes you about 0.3% lighter at the equator. That effect grows with the square of the speed, so at about 17x it cancels gravity there. Simplified: a real planet would change shape long before that.\n\n#earth #space #physics #whatif #shorts",
          "tags": ["what if earth spun faster", "earth spin", "gravity", "weight", "equator", "physics", "space facts", "what if lab"],
          "pinned": "Would you rather weigh nothing or 100x more? 👇"}
