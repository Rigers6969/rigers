"""What If Lab - the 100 m drop race. Real-time fall under constant surface gravity, no air: t = sqrt(200 / g)."""
SLUG = "what-if-lab-018-drop-a-ball-on-six-worlds"
TITLE = "Drop a ball on 6 worlds. Which lands last?"
HOOK = "Drop a ball on 6 worlds. Which lands last?"
CHANNEL = "WHAT IF LAB"
PILL = "#2B6CF0"
VOICE = "kokoro:am_michael@1.08"
BPM = 104
SCENES = [
    dict(kind="drop", at=1.4, lead=0.05, rows=[
        dict(world="moon", name="MOON", g=1.62, col="#DADADA"), dict(world="jupiter", name="JUPITER", g=24.8, col="#F0B878"),
        dict(world="pluto", name="PLUTO", g=0.62, col="#D9C2F0"), dict(world="sun", name="SUN", g=274, col="#FFC530"),
        dict(world="earth", name="EARTH", g=9.81, col="#58A6FF"), dict(world="mars", name="MARS", g=3.71, col="#FF7A4A")],
         lines=["One ball, six worlds. The Sun wins, in under a second.",
                "Jupiter takes almost three. Then Earth, at four and a half.",
                "Mars needs seven seconds, because its gravity is just over a third of ours.",
                "The Moon takes eleven.",
                "And Pluto? Still falling. Gravity there is so weak that the ball needs eighteen seconds."]),
]
UPLOAD = {"title": "Drop a Ball on 6 Worlds. Which Lands LAST? 🪐 #shorts",
          "description": "A 100 metre drop on six worlds, shown in real time. No air, surface gravity only.\n\n#space #gravity #planets #physics #shorts",
          "tags": ["gravity comparison", "planets", "ball drop", "physics", "space facts", "what if lab"],
          "pinned": "Did you guess the right one? Be honest 👇"}
