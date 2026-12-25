"""Inside You Lab #2 - standing up too fast. Facts: on standing, gravity moves roughly 500-800 ml of blood to the legs and belly; pressure dips,
pressure sensors in the neck arteries (carotid baroreceptors) react within a heartbeat or two; the heart speeds up and vessels tighten.
The blood pressure numbers are an example."""
SLUG = "inside-you-lab-002-stand-up-too-fast"
NUM = 2
TITLE = ("INSIDE YOU WHEN YOU", "STAND UP TOO FAST")
TITLE_SIZE = 108
HUD = HUD_LABEL = "INSIDE YOU LAB"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="You stand up too fast, and everything goes dark.", shots=[1]),
    dict(text="Gravity just pulled half a liter of blood down to your legs.", shots=[6]),
    dict(text="For a moment, your brain gets less blood.", shots=[2]),
    dict(text="Sensors in your neck notice within a heartbeat.", shots=[5]),
    dict(text="So your heart speeds up, and your blood vessels squeeze.", shots=[4]),
    dict(text="And the lights come back on. All in a few seconds.", shots=[7]),
]
KEYS = ["fast", "dark", "gravity", "blood", "legs", "brain", "sensors", "neck", "heartbeat", "heart", "squeeze", "lights"]
PUNCH = ["dark", "gravity", "sensors", "speeds", "lights"]
YEL, RED, GRN = (255, 212, 0), (255, 72, 64), (90, 235, 130)
BP = {6: (120, 97), 2: (97, 88), 5: (88, 90), 4: (90, 116), 7: (116, 120)}
SUBS = {6: "BLOOD DROPS TO THE LEGS", 2: "BRAIN GETS LESS BLOOD", 5: "NECK SENSORS: ALARM", 4: "HEART SPEEDS UP", 7: "BACK TO NORMAL"}


def params(k, shot, ctx):
    word = {1: "dark", 2: "less", 5: "sensors", 7: "lights"}.get(shot.id)
    return ([ctx.w(word) - shot.start, 0, 0, 0] if word else []), []


def hud(k, shot, t, T, ctx):
    if shot.id not in BP:
        return None
    a, b = BP[shot.id]
    v = a + (b - a) * min(max(t / max(shot.dur, 1e-3), 0), 1)
    return dict(label="BLOOD PRESSURE", value=f"{v:.0f}", bar=(v - 60) / 70, color=GRN if v > 108 else YEL if v > 95 else RED, vcolor=(255, 255, 255), sub=SUBS[shot.id])


def fx(ctx):
    return {"shake": [(ctx.w("dark"), 0.5), (ctx.w("speeds"), 0.8)], "flash": [(ctx.w("lights"), 0.35)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", 0.1), ("powerdown", ctx.w("dark")), ("subdrop", ctx.w("gravity")), ("gulp", ctx.w("blood")), ("heart", sh[2].start, sh[4].start, 1.05),
            ("beep", ctx.w("sensors")), ("heart", sh[4].start, sh[7].start, 0.55), ("boom", ctx.w("speeds"), 0.8, 50), ("shimmer", ctx.w("lights"))]


UPLOAD = {
    "title": "Inside You When You Stand Up Too Fast 😵‍💫🫀",
    "description": ("Why does everything go dark when you stand up too fast? See it from the inside.\n\n"
                    "Gravity pulls blood to your legs, your blood pressure dips, and sensors in your neck tell your heart to speed up.\n\n"
                    "3D illustrations, simplified for a short video. The numbers are an example. Not medical advice: if it happens a lot or you faint, talk to a doctor.\n\n"
                    "#humanbody #anatomy #heart #blood #shorts"),
    "tags": ["human body", "inside your body", "stand up too fast", "head rush", "blood pressure", "dizzy", "heart", "3d anatomy", "inside you lab"],
    "pinned": "How often does this happen to you? 👇",
}
