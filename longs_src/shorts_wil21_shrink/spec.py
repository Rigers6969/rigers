"""What If Lab - Earth keeps its mass but shrinks; surface weight = 70 kg x (6371 / r)^2. Half 280 kg, quarter 1,120 kg, tenth 7,000 kg,
r = 10 km: 28,400 t (Eiffel Tower about 10,000 t), r = 8.9 mm: black hole (Schwarzschild radius). Format of our winners Weigh / Earth spin."""
SLUG = "what-if-lab-021-your-weight-as-earth-shrinks"
TITLE = "Your weight as Earth shrinks to a marble"
HOOK = "Your weight as Earth shrinks to a marble"
CHANNEL = "WHAT IF LAB"
PILL = "#2B6CF0"
VOICE = "kokoro:am_michael@1.08"
BPM = 110
SCENES = [
    dict(kind="world", act="weigh", world="earth", name="HALF SIZE", sub="SAME MASS, SMALLER BALL", kg=280, r=(1500, 760), squash=.92, sky=("#0B2A5C", "#7FB6EE"), stars=False, lead=0.05,
         lines=["Squeeze Earth to half its size, and you weigh four times more. Two hundred and eighty kilos."]),
    dict(kind="world", act="weigh", world="earth", name="A QUARTER", sub="SMALLER THAN THE MOON", kg=1120, r=(760, 430), squash=.7, sky=("#40202E", "#D98A62"), stars=False,
         lines=["Squeeze it to a quarter, and you weigh as much as a small car."]),
    dict(kind="world", act="weigh", world="earth", name="A TENTH", sub="1,270 KM WIDE", kg=7000, r=(430, 260), squash=.4, sky=("#0A1024", "#2B3F7A"), col="#FF9A3C",
         lines=["At a tenth, seven tonnes. You're heavier than most elephants."]),
    dict(kind="world", act="weigh", world="neutron", name="CITY SIZE", sub="20 KM WIDE", kg=28400, show="28,400 TONNES", r=(260, 150), squash=.08, col="#FF5A4F",
         lines=["At the size of a city, almost three Eiffel Towers. You're thinner than paper."]),
    dict(kind="world", act="weigh", world="hole", name="MARBLE SIZE", sub="LESS THAN 2 CM WIDE", kg=0, show="BLACK HOLE", r=(150, 74), squash=.05, col="#FF5A4F",
         lines=["And at the size of a marble? No scale can help you. Earth is a black hole."]),
]
UPLOAD = {"title": "Your Weight as Earth Shrinks to a Marble 🌍➡️⚫ #shorts",
          "description": "Same mass, smaller Earth. A 70 kg person stands on it at half size, a quarter, a tenth, 20 km wide, and finally smaller than 2 cm, where Earth would be a black hole.\n\nSurface gravity grows with 1 / radius squared. Simplified: nothing we know could squeeze Earth like this.\n\n#earth #blackhole #space #physics #shorts",
          "tags": ["what if earth shrank", "earth black hole", "gravity", "weight", "physics", "space facts", "what if lab"],
          "pinned": "At which size would you give up? 👇"}
