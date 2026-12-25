"""Day 18 - What Actually Happens During a Brain Freeze?  (What If Lab, sim 018)"""

SLUG = "what-if-lab-018-what-happens-during-a-brain-freeze"
NUM = 18
TITLE = ("WHAT HAPPENS DURING", "A BRAIN FREEZE?")
TITLE_SIZE = 96
HUD = "THERMAL NERVE SCAN"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="Why does eating ice cream too fast stab you right in the forehead?", shots=[1]),
    dict(text="First surprise: your brain is not freezing at all.", shots=[2]),
    dict(text="When ice hits the roof of your mouth, blood vessels there slam shut in seconds.", shots=[3]),
    dict(text="Moments later, your body panics and snaps them wide open to warm the area back up.", shots=[4]),
    dict(text="That sudden rush of blood triggers a major facial nerve.", shots=[5]),
    dict(text="Your brain misreads the signal and projects the pain straight to your forehead.", shots=[6]),
    dict(text="The instant fix? Press your warm tongue flat against the roof of your mouth.", shots=[7]),
    dict(text="Have you ever tried that trick?", shots=[8]),
]
KEYS = ["ice", "cream", "forehead", "brain", "freezing", "roof", "mouth", "vessels", "shut", "open",
        "rush", "nerve", "signal", "pain", "fix", "tongue", "warm", "trick"]
PUNCH = ["forehead", "freezing", "shut", "open", "nerve", "pain", "tongue", "trick"]

YEL, RED, GRN, CYN, ICE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (165, 225, 255)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        return dict(label="BRAIN TEMPERATURE", value="37.0°C", color=GRN, vcolor=GRN, sub="YOUR BRAIN NEVER ACTUALLY FREEZES")
    if s == 3:
        v = int(100 - 70 * ease(u * 1.4))
        return dict(label="PALATE VESSEL WIDTH", value=f"{v}%", bar=v / 100, color=ICE, sub="SUDDEN COLD CONSTRICTION")
    if s == 4:
        v = int(30 + 130 * ease(u * 1.3))
        return dict(label="BLOOD FLOW SURGE", value=f"{v}%", bar=min(1.0, v / 160), color=RED, vcolor=RED, sub="RAPID REBOUND EXPANSION")
    if s == 5:
        return dict(label="TRIGEMINAL NERVE", value="ALERT!", size=130, color=YEL, vcolor=YEL, sub="PAIN SIGNAL FIRES UPWARD")
    if s == 6:
        return dict(label="REFERRED PAIN", value="FOREHEAD", size=125, color=RED, vcolor=RED, sub="BRAIN MISMAPS THE LOCATION")
    if s == 7:
        return dict(label="INSTANT FIX", value="TONGUE UP", size=125, color=GRN, vcolor=GRN, sub="WARMS THE ROOF OF YOUR MOUTH")
    if s == 8:
        return dict(label="TRY IT NEXT TIME", value="WORKS IN 5S", size=120, color=YEL, vcolor=YEL, sub="TELL US IF IT WORKED")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[3].start + 0.4, 0.4), (sh[4].start + 0.4, 0.75), (sh[6].start + 0.3, 0.6)],
        "flash": [(sh[4].start + 0.4, 0.3), (sh[7].start + 0.3, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 58),
        ("shimmer", sh[2].start + 0.2),
        ("powerdown", sh[3].start + 0.2),
        ("riser", sh[4].start, 0.9),
        ("boom", sh[4].start + 0.4, 0.85, 46),
        ("glitch", sh[5].start + 0.25),
        ("beep", sh[7].start + 0.3, 1318.5, 0.28),
        ("shimmer", sh[7].start + 0.35),
    ]


UPLOAD = {
    "title": "What Actually Happens During a Brain Freeze? 🍦🧠",
    "description": (
        "Brain freeze (sphenopalatine ganglioneuralgia) isn't your brain freezing — it's rapid "
        "blood vessel constriction and rebound dilation on the roof of your mouth triggering the "
        "trigeminal nerve. Simplified science explainer.\n\n"
        "#whatif #brainfreeze #science #humanbody #shorts"
    ),
    "tags": ["brain freeze", "what happens during a brain freeze", "ice cream headache", "human body facts", "deep field44", "shorts"],
    "pinned": "Warm tongue on the roof of your mouth — did you already know this trick? 🍦👇",
}
