"""Day 7 - What If the Moon Disappeared?  (What If Lab, sim 007)"""
import math

SLUG = "what-if-lab-007-what-if-the-moon-disappeared"
NUM = 7
TITLE = ("WHAT IF THE MOON", "DISAPPEARED?")
HUD = "A NIGHT WITHOUT THE MOON"
MOOD = "wonder"
LOOP_TITLE = True

LINES = [
    dict(text="What if the Moon vanished tonight? You'd still see it for 1.3 seconds.", shots=[1]),
    dict(text="That's how long its light takes to reach us.", shots=[2]),
    dict(text="Then: darkness. The brightest thing in the night sky, gone.", shots=[3]),
    dict(text="Ocean tides would shrink to less than half. Only the Sun would pull them.", shots=[4]),
    dict(text="Corals that spawn by moonlight would lose their signal.", shots=[5]),
    dict(text="No more solar eclipses. Ever.", shots=[6]),
    dict(text="And over millions of years, Earth's tilt could start to wobble, scrambling the seasons.", shots=[7]),
    dict(text="So look up tonight. It's still there.", shots=[8]),
]
KEYS = ["moon", "1.3", "seconds", "darkness", "gone", "tides", "half", "sun", "corals", "moonlight", "signal",
        "eclipses", "ever", "millions", "wobble", "seasons", "tonight", "still"]
PUNCH = ["darkness", "half", "signal", "ever", "wobble", "tonight"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
VANISH = 0.35


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    if shot.id == 2:
        return [VANISH], []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        x = min(max(t - VANISH, 0.0), 1.28)
        done = t - VANISH >= 1.28
        return dict(label="MOON GONE · LIGHT STILL ARRIVING", value=f"{x:.2f} S", color=CYN, vcolor=RED if done else (255, 255, 255),
                    sub="384,400 KM AWAY" if not done else "NOW IT'S DARK")
    if s == 3:
        return dict(label="MOONLIGHT", value="0%", bar=0.0, color=RED, sub="THE NIGHT'S BRIGHTEST LIGHT")
    if s == 4:
        k2 = ease((t - 0.3) / 1.4)
        v = 100 - 54 * k2
        return dict(label="TIDE STRENGTH", value=f"{v:.0f}%", bar=v / 100, color=CYN if v > 50 else ORG, sub="ONLY THE SUN PULLING")
    if s == 5:
        lost = u > 0.7
        return dict(label="CORAL SPAWNING SIGNAL", value="LOST" if lost else "MOONLIGHT", size=125, color=RED if lost else CYN,
                    vcolor=RED if lost else (255, 255, 255), sub="MANY CORALS TIME IT BY THE MOON")
    if s == 6:
        gone = t > 0.6
        return dict(label="NEXT TOTAL SOLAR ECLIPSE", value="NEVER" if gone else "AUG 2, 2027", size=130,
                    color=RED if gone else YEL, vcolor=RED if gone else (255, 255, 255), sub="NO MOON TO BLOCK THE SUN")
    if s == 7:
        roll = 0.41 + 0.22 * math.sin(t * 3.0) * ease(u * 2)
        return dict(label="EARTH'S TILT", value=f"{math.degrees(roll):.1f}°", color=ORG, sub="COULD WOBBLE OVER MILLIONS OF YEARS")
    if s == 8:
        return dict(label="THE MOON", value="STILL THERE", size=125, color=GRN, vcolor=GRN, sub="LOOK UP TONIGHT")
    return None


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {"shake": [(sh[2].start + VANISH, 0.4), (sh[6].start + 0.6, 0.5), (ctx.w("wobble"), 0.4)],
            "flash": [(sh[2].start + VANISH, 0.3), (sh[6].start + 0.6, 0.35)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    v = sh[2].start + VANISH
    return [("shimmer", 0.05), ("boom", 0.0, 0.5, 55),
            ("glitch", v), ("ticks", v, v + 1.28, 14, 14, 0.07), ("beep", v + 1.28, 1318.5, 0.3),
            ("powerdown", sh[3].start), ("subdrop", sh[3].start + 0.1), ("noarp", sh[3].start, sh[3].start + 1.5),
            ("whoosh", sh[4].start + 0.3), ("shimmer", sh[5].start + 0.1),
            ("boom", sh[6].start + 0.6, 0.8, 46), ("glitch", ctx.w("wobble")),
            ("shimmer", sh[8].start + 0.1)]


UPLOAD = {
    "title": "What If the Moon Disappeared? 🌕",
    "description": (
        "You'd keep seeing it for 1.3 seconds after it vanished. After that, things get strange.\n\n"
        "A simplified thought experiment. The counters are illustrations.\n\n"
        "Facts:\n"
        "Moonlight takes about 1.3 seconds to reach Earth (the Moon is about 384,400 km away) - NASA\n"
        "The Moon causes most of our tides; the Sun's pull is a bit less than half as strong - NOAA\n"
        "Many corals time their mass spawning by the Moon's cycle\n"
        "No Moon means no more solar eclipses. The next total one is on 2 August 2027\n"
        "The Moon helps keep Earth's tilt steady; without it the tilt could vary much more over millions of years\n\n"
        "#whatif #moon #space #science #shorts"
    ),
    "tags": ["what if", "what if the moon disappeared", "moon", "no moon", "tides", "solar eclipse", "space facts",
             "science shorts", "what if lab"],
    "pinned": "What would you miss most: full moons, tides or eclipses? 🌕👇",
}
