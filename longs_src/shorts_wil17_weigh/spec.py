"""What If Lab - your weight on every world. A 70 kg person on a bathroom scale: 70 x g / 9.81."""
SLUG = "what-if-lab-017-what-would-you-weigh-on-every-world"
TITLE = "What would the scale say on every world?"
HOOK = "What would you weigh on every world?"
CHANNEL = "WHAT IF LAB"
PILL = "#2B6CF0"
VOICE = "kokoro:am_michael@1.08"
BPM = 104
SCENES = [
    dict(kind="world", act="weigh", world="earth", name="EARTH", kg=70, show="70 KG", sky=("#0B2A5C", "#7FB6EE"), stars=False, lead=0.05,
         lines=["Say your scale reads seventy kilos on Earth."]),
    dict(kind="world", act="weigh", world="moon", name="THE MOON", kg=11.6, col="#3DDC84", lines=["On the Moon, it reads less than twelve."]),
    dict(kind="world", act="weigh", world="mars", name="MARS", kg=26.5, col="#3DDC84", sky=("#3A1C12", "#C98A5E"), stars=False,
         lines=["On Mars, about twenty-six."]),
    dict(kind="world", act="weigh", world="jupiter", name="JUPITER", sub="AT THE CLOUD TOPS", kg=177, squash=.82, sky=("#3B2414", "#C99A6B"), stars=False,
         lines=["At Jupiter's cloud tops, it jumps to a hundred and seventy-seven. You could hardly stand up."]),
    dict(kind="world", act="weigh", world="sun", name="THE SUN", sub="IF YOU DIDN'T BURN", kg=1957, squash=.35, count=1.3, col="#FFFFFF", sky=("#4A1604", "#F28A1E"), stars=False,
         lines=["On the Sun, almost two tonnes. That's heavier than most cars."]),
    dict(kind="world", act="weigh", world="neutron", name="A NEUTRON STAR", sub="A DEAD STAR THE SIZE OF A CITY", kg=1e13, show="10,000,000,000,000 KG", squash=.02, count=.7, col="#FF5A4F",
         lines=["And on a neutron star, the scale would read over ten trillion kilos.",
                "You'd be crushed flatter than a sheet of paper, instantly."]),
]
UPLOAD = {"title": "What Would You Weigh on Every World? ⚖️ #shorts",
          "description": "A 70 kg person steps on a bathroom scale on six different worlds.\n\nThe scale shows 70 kg x local gravity. Your mass never changes, only your weight.\n\n#space #planets #gravity #neutronstar #shorts",
          "tags": ["weight on other planets", "gravity", "neutron star", "planets", "space facts", "what if lab"],
          "pinned": "Type your weight on Earth and I'll tell you your weight on Jupiter 👇"}
