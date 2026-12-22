"""What If Lab - your jump on every world. Assumes the same push-off speed as a 0.5 m jump on Earth: h = v^2 / 2g."""
SLUG = "what-if-lab-016-how-high-could-you-jump-on-every-world"
TITLE = "How high could you jump on every world?"
HOOK = "How high could you jump on every world?"
CHANNEL = "WHAT IF LAB"
PILL = "#2B6CF0"
VOICE = "kokoro:am_michael@1.08"
BPM = 104
SCENES = [
    dict(kind="world", act="jump", world="earth", name="EARTH", g=9.81, ppm=185, step=0.5, sky=("#0B2A5C", "#7FB6EE"), stars=False, lead=0.05,
         lines=["On Earth, you can jump about fifty centimetres."]),
    dict(kind="world", act="jump", world="mars", name="MARS", g=3.71, ppm=135, sky=("#3A1C12", "#C98A5E"), stars=False,
         lines=["On Mars, the same jump takes you over one metre."]),
    dict(kind="world", act="jump", world="moon", name="THE MOON", g=1.62, ppm=88, once=True,
         lines=["On the Moon, you'd float three metres up, and hang there for almost four seconds."]),
    dict(kind="world", act="jump", world="jupiter", name="JUPITER", sub="IF IT HAD A SURFACE", g=24.8, ppm=185, step=0.5, sky=("#3B2414", "#C99A6B"), stars=False,
         lines=["On Jupiter, if you could stand there, you'd barely leave the ground."]),
    dict(kind="world", act="jump", world="pluto", name="PLUTO", g=0.62, ppm=44, step=2, speed=2, once=True,
         lines=["On Pluto, you'd clear a two-storey house, and take ten seconds to come down."]),
    dict(kind="world", act="jump", world="phobos", name="PHOBOS", sub="A TINY MOON OF MARS", g=0.0057, ppm=100, fly=930,
         lines=["But on Phobos, a tiny moon of Mars, that same jump sends you more than nine hundred metres high.",
                "You wouldn't land for about twenty minutes."]),
]
UPLOAD = {"title": "How High Could You Jump on Every World? 🌕 #shorts",
          "description": "Same jump, six different worlds. Phobos is wild.\n\nAssumes the same push-off speed as a 50 cm jump on Earth, and no heavy spacesuit.\n\n#space #planets #gravity #whatif #shorts",
          "tags": ["jump on every planet", "gravity", "planets", "phobos", "space facts", "what if lab"],
          "pinned": "Which world would you jump on first? 🚀👇"}
