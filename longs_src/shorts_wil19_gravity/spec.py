"""What If Lab - gravity turned up step by step. 70 kg person: the scale shows 70 x the multiplier.
Chosen by analytics_bot.py (Dec 22): our best format is the weighing Short (x3.9), and a rival's "100x gravity" got 312K views with 213 subs.
Facts: untrained people usually black out at about 5 g (standing, head to foot); trained pilots in g-suits reach about 9 g.
A big African bull elephant is about 6-7 tonnes; 70 kg x 100 = 7,000 kg."""
SLUG = "what-if-lab-019-what-if-gravity-kept-getting-stronger"
TITLE = "What if gravity kept getting stronger?"
HOOK = "What if gravity got 100x stronger?"
CHANNEL = "WHAT IF LAB"
PILL = "#2B6CF0"
VOICE = "kokoro:am_michael@1.08"
BPM = 108
DAY = ("#0B2A5C", "#7FB6EE")
SCENES = [
    dict(kind="world", act="weigh", world="earth", name="2X GRAVITY", kg=140, sky=DAY, stars=False, lead=0.05, squash=.95,
         lines=["Gravity just doubled. You now weigh a hundred and forty kilos."]),
    dict(kind="world", act="weigh", world="earth", name="5X GRAVITY", sub="MOST PEOPLE BLACK OUT", kg=350, sky=("#2A2350", "#B58FC9"), stars=False, squash=.8,
         lines=["At five times, your heart can't push blood up to your brain. Most people black out."]),
    dict(kind="world", act="weigh", world="earth", name="9X GRAVITY", sub="FIGHTER PILOT LIMIT", kg=630, sky=("#40202E", "#D98A62"), stars=False, squash=.62,
         lines=["Nine times is the limit for fighter pilots, and only for seconds, in a special suit."]),
    dict(kind="world", act="weigh", world="earth", name="20X GRAVITY", kg=1400, sky=("#4A1A14", "#E0743A"), stars=False, squash=.4, col="#FF9A4F",
         lines=["At twenty times, you weigh as much as a car. You can't even breathe in."]),
    dict(kind="world", act="weigh", world="earth", name="100X GRAVITY", kg=7000, sky=("#3A0808", "#F2541E"), stars=False, squash=.06, col="#FF5A4F",
         lines=["And at a hundred times, you weigh seven tonnes. That's a big elephant.",
                "Your own body would crush you flat."]),
]
UPLOAD = {"title": "What If Gravity Got 100x Stronger? 😱 #shorts",
          "description": "A 70 kg person stands on a scale while gravity goes up: 2x, 5x, 9x, 20x and 100x.\n\nMost untrained people black out at around 5 g. Fighter pilots can take about 9 g for a few seconds, with a g-suit and training.\n\n#gravity #space #physics #whatif #shorts",
          "tags": ["what if gravity", "100x gravity", "gravity", "g force", "fighter pilot g force", "physics", "space facts", "what if lab"],
          "pinned": "How many G could you survive? Guess before you look it up 👇"}
