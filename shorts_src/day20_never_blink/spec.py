"""Day 20 - What Happens If You Stop Blinking?  (What If Lab, sim 020)"""

SLUG = "what-if-lab-020-what-happens-if-you-stop-blinking"
NUM = 20
TITLE = ("WHAT HAPPENS IF YOU", "STOP BLINKING?")
TITLE_SIZE = 96
HUD = "CORNEA MONITOR · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What happens to your eyes if you force yourself to stop blinking?", shots=[1]),
    dict(text="Normally you blink about 15 times every minute without even noticing.", shots=[2]),
    dict(text="After just 10 seconds, the thin tear film across your cornea begins to break apart.", shots=[3]),
    dict(text="By 30 seconds, your vision blurs and nerve endings fire a stinging alarm.", shots=[4]),
    dict(text="At 60 seconds, your eyes flood with emergency reflex tears to wash away dust.", shots=[5]),
    dict(text="Because your cornea has no blood vessels, it gets oxygen directly from that tear layer.", shots=[6]),
    dict(text="Force them open for hours and the surface dries out like cracked glass.", shots=[7]),
    dict(text="How long can you last without blinking? Try it right now and drop your time.", shots=[8]),
]
KEYS = ["eyes", "blinking", "15", "10", "tear", "cornea", "30", "blurs", "60",
        "tears", "oxygen", "hours", "glass", "long", "time"]
PUNCH = ["15", "10", "30", "60", "oxygen", "glass", "now"]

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
        v = int(15 * ease(u * 1.3))
        return dict(label="NORMAL BLINK RATE", value=f"{v}/MIN", color=CYN, sub="OVER 14,000 BLINKS EVERY DAY")
    if s == 3:
        v = int(10 * ease(u * 1.2))
        return dict(label="NO BLINK · 10s", value=f"{v} SEC", color=ORG, sub="TEAR FILM BREAKUP BEGINS")
    if s == 4:
        v = 10 + int(20 * ease(u * 1.2))
        return dict(label="CORNEA DRYNESS", value=f"{v} SEC", bar=v / 60, color=ORG, vcolor=ORG, sub="BLURRED VISION · NERVE ALARM")
    if s == 5:
        v = 30 + int(30 * ease(u * 1.2))
        return dict(label="REFLEX FLOOD", value=f"{v} SEC", bar=1.0, color=CYN, vcolor=CYN, sub="EMERGENCY TEAR GLANDS ACTIVATE")
    if s == 6:
        return dict(label="ZERO BLOOD VESSELS", value="O₂ TEARS", size=120, color=GRN, vcolor=GRN, sub="CORNEA BREATHES THROUGH MOISTURE")
    if s == 7:
        return dict(label="HOURS OPEN", value="DAMAGE", size=125, color=RED, vcolor=RED, sub="SURFACE CELLS DRY & CRACK")
    if s == 8:
        return dict(label="BLINK CHALLENGE", value="GO!", size=145, color=YEL, vcolor=YEL, sub="COMMENT YOUR RECORD BELOW")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[4].start + 0.4, 0.45), (sh[7].start + 0.3, 0.7)],
        "flash": [(sh[5].start + 0.35, 0.3), (sh[8].start + 0.25, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 55),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.4, 0.7, 50),
        ("shimmer", sh[5].start + 0.35),
        ("beep", sh[6].start + 0.3, 1046.5, 0.25),
        ("boom", sh[7].start + 0.3, 0.85, 44),
        ("riser", sh[8].start, 0.8),
    ]


UPLOAD = {
    "title": "What Happens If You Stop Blinking? 👁️⏱️ #shorts",
    "description": (
        "Your cornea has zero blood vessels — it relies on your microscopic tear film for both "
        "clarity and oxygen. Here is what happens second by second if you force yourself not to blink. "
        "Simplified science explainer; not medical advice.\n\n"
        "#whatif #science #humanbody #eyes #shorts"
    ),
    "tags": ["what happens if you stop blinking", "blinking facts", "human eye science", "what if", "deep field44", "shorts"],
    "pinned": "Try not to blink while watching this — how many seconds did you make it? 👁️⏱️👇",
}
