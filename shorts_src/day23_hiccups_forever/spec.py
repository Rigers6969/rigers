"""Day 23 - What Happens If You Never Stop Hiccuping?  (What If Lab, sim 023)"""

SLUG = "what-if-lab-023-what-happens-if-you-never-stop-hiccuping"
NUM = 23
TITLE = ("WHAT HAPPENS IF YOU", "HICCUP FOREVER?")
TITLE_SIZE = 96
HUD = "DIAPHRAGM PULSE · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What actually causes hiccups — and what happens if they never stop?", shots=[1]),
    dict(text="A hiccup is a sudden spasm in your diaphragm, the dome muscle under your lungs.", shots=[2]),
    dict(text="That spasm yanks air in fast, slamming your vocal cords shut in 35 milliseconds.", shots=[3]),
    dict(text="That snap is the exact sound you hear.", shots=[4]),
    dict(text="Normally hiccups vanish in minutes, triggered by eating fast or fizzy drinks.", shots=[5]),
    dict(text="But in 1922, a farmer named Charles Osborne started hiccuping and did not stop.", shots=[6]),
    dict(text="He hiccuped for 68 straight years — an estimated 430 million times.", shots=[7]),
    dict(text="Then one morning in 1990, they vanished on their own. What trick stops yours?", shots=[8]),
]
KEYS = ["hiccups", "spasm", "diaphragm", "vocal", "35", "snap", "1922",
        "Charles", "68", "430", "million", "1990", "trick"]
PUNCH = ["spasm", "35", "snap", "68", "430", "vanished"]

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
        return dict(label="MUSCLE SPASM", value="DIAPHRAGM", size=115, color=CYN, vcolor=CYN, sub="INVOLUNTARY CONTRACTION")
    if s == 3:
        v = int(35 * ease(u * 1.4))
        return dict(label="VOCAL CORD SLAM", value=f"{v} MS", color=ORG, vcolor=ORG, sub="AIR SNAPS SHUT INSTANTLY")
    if s == 4:
        return dict(label="THE 'HIC' SOUND", value="SNAP!", size=140, color=YEL, vcolor=YEL, sub="GLOTTIS CLOSING MID-INHALE")
    if s == 5:
        return dict(label="NORMAL DURATION", value="MINUTES", size=125, color=GRN, vcolor=GRN, sub="PHRENIC NERVE RESETS QUICKLY")
    if s == 6:
        return dict(label="CHARLES OSBORNE", value="1922", size=140, color=ORG, vcolor=ORG, sub="STARTED IN IOWA · NEVER STOPPED")
    if s == 7:
        v = int(430 * ease(u * 1.25))
        return dict(label="WORLD RECORD", value=f"{v}M", bar=v / 430, color=RED, vcolor=RED, sub="68 STRAIGHT YEARS OF HICCUPS")
    if s == 8:
        return dict(label="JUNE 1990", value="STOPPED", size=130, color=GRN, vcolor=GRN, sub="WHAT TRICK WORKS FOR YOU?")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[2].start + 0.4, 0.45), (sh[3].start + 0.45, 0.65), (sh[7].start + 0.4, 0.55)],
        "flash": [(sh[3].start + 0.45, 0.35), (sh[8].start + 0.3, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 56),
        ("whoosh", sh[2].start + 0.2),
        ("boom", sh[3].start + 0.45, 0.75, 48),
        ("beep", sh[4].start + 0.3, 1318.5, 0.2),
        ("riser", sh[6].start, 1.0),
        ("boom", sh[7].start + 0.4, 0.85, 44),
        ("shimmer", sh[8].start + 0.3),
    ]


UPLOAD = {
    "title": "What Happens If You Never Stop Hiccuping? 🤯 #shorts",
    "description": (
        "A hiccup is a sudden diaphragm spasm that slams your vocal cords shut in 35 milliseconds. "
        "Charles Osborne holds the Guinness World Record after hiccuping for 68 straight years — "
        "around 430 million times. Simplified science explainer; not medical advice.\n\n"
        "#whatif #science #humanbody #hiccups #shorts"
    ),
    "tags": ["what happens if you hiccup forever", "charles osborne hiccups", "why do we hiccup", "human body facts", "deep field44", "shorts"],
    "pinned": "What is your go-to trick to stop hiccups? Drinking upside down or holding your breath? 👇",
}
