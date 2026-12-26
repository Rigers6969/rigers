"""Day 24 - What Happens If You Never Sleep?  (What If Lab, sim 024)"""

SLUG = "what-if-lab-024-what-happens-if-you-never-sleep"
NUM = 24
TITLE = ("WHAT HAPPENS IF YOU", "NEVER SLEEP AGAIN?")
TITLE_SIZE = 94
HUD = "BRAIN FATIGUE · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What happens to your brain hour by hour if you stop sleeping?", shots=[1]),
    dict(text="At 24 hours awake, your reaction time matches someone who is legally drunk.", shots=[2]),
    dict(text="At 36 hours, your brain starts slipping into microsleeps — shutting off for seconds while your eyes stay open.", shots=[3]),
    dict(text="At 48 hours, your immune system drops and your short-term memory starts glitching.", shots=[4]),
    dict(text="By 72 hours, visual hallucinations kick in as waking and dreaming collide.", shots=[5]),
    dict(text="Why? Because only during deep sleep does your brain wash out toxic waste proteins.", shots=[6]),
    dict(text="The longest verified stretch awake was 11 days — set by a 17-year-old in 1964.", shots=[7]),
    dict(text="Guinness stopped accepting records for it because it is too risky. What is your longest streak?", shots=[8]),
]
KEYS = ["brain", "sleeping", "24", "drunk", "36", "microsleeps", "48", "memory",
        "72", "hallucinations", "waste", "11", "days", "1964", "streak"]
PUNCH = ["24", "drunk", "36", "microsleeps", "72", "wash", "11"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        v = int(24 * ease(u * 1.25))
        return dict(label="AWAKE · DAY 1", value=f"{v} HRS", color=ORG, vcolor=ORG, sub="REACTION TIME = 0.10% BAC")
    if s == 3:
        v = 24 + int(12 * ease(u * 1.2))
        return dict(label="MICROSLEEPS", value=f"{v} HRS", bar=v / 72, color=ORG, vcolor=ORG, sub="BRAIN SHUTS OFF FOR 3–10 SECONDS")
    if s == 4:
        v = 36 + int(12 * ease(u * 1.2))
        return dict(label="MEMORY GLITCH", value=f"{v} HRS", bar=v / 72, color=RED, vcolor=RED, sub="IMMUNE DEFENSES DROP SHARPLY")
    if s == 5:
        v = 48 + int(24 * ease(u * 1.2))
        return dict(label="DAY 3 · HALLUCINATIONS", value=f"{v} HRS", bar=1.0, color=RED, vcolor=RED, sub="DREAMING BLEEDS INTO WAKING")
    if s == 6:
        return dict(label="GLYMPHATIC WASH", value="DEEP SLEEP", size=115, color=CYN, vcolor=CYN, sub="BRAIN FLUSHES WASTE ONLY AT NIGHT")
    if s == 7:
        return dict(label="RANDY GARDNER · 1964", value="11 DAYS", size=125, color=YEL, vcolor=YEL, sub="264 HOURS WITHOUT SLEEP")
    if s == 8:
        return dict(label="RECORD RETIRED", value="GET SLEEP", size=120, color=GRN, vcolor=GRN, sub="WHAT IS YOUR LONGEST ALL-NIGHTER?")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[3].start + 0.4, 0.5), (sh[5].start + 0.35, 0.8)],
        "flash": [(sh[5].start + 0.35, 0.35), (sh[6].start + 0.35, 0.3)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 50),
        ("whoosh", sh[2].start + 0.2),
        ("glitch", sh[3].start + 0.4),
        ("riser", sh[4].start, 1.0),
        ("boom", sh[5].start + 0.35, 0.9, 42),
        ("glitch", sh[5].start + 0.38),
        ("shimmer", sh[6].start + 0.35),
        ("beep", sh[7].start + 0.3, 1046.5, 0.25),
        ("riser", sh[8].start, 0.8),
    ]


UPLOAD = {
    "title": "What Happens If You Stop Sleeping? 🧠⏰ #shorts",
    "description": (
        "From 24 hours (reaction time of a drunk driver) to 72 hours (hallucinations) to Randy Gardner's "
        "1964 11-day experiment — here is why your brain relies on deep sleep to flush metabolic waste. "
        "Simplified science explainer; not medical advice.\n\n"
        "#whatif #science #sleep #brain #shorts"
    ),
    "tags": ["what happens if you never sleep", "sleep deprivation timeline", "randy gardner 11 days", "human brain facts", "deep field44", "shorts"],
    "pinned": "What is the longest you have ever stayed awake in one stretch? ⏰🧠👇",
}
