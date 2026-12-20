"""Day 3 - What If Earth Had No Tilt?  (What If Lab, sim 003) - posted on the December solstice"""
import math

SLUG = "what-if-lab-003-what-if-earth-had-no-tilt"
NUM = 3
TITLE = ("WHAT IF EARTH", "HAD NO TILT?")
HUD = "EARTH WITHOUT A TILT"
MOOD = "wonder"
LOOP_TITLE = True

LINES = [
    dict(text="What if Earth had no tilt? You'd never see winter again.", shots=[1]),
    dict(text="It leans 23.4 degrees, and that lean is why we have seasons.", shots=[2]),
    dict(text="Not distance. We're closest to the Sun in January!", shots=[3]),
    dict(text="Stand it up straight, and winter... disappears.", shots=[4]),
    dict(text="Every place would get 12 hours of day, 12 hours of night.", shots=[5]),
    dict(text="Today, New York gets just over 9 hours of daylight.", shots=[6]),
    dict(text="No tilt? 12 hours, every day.", shots=[7]),
    dict(text="At the poles, the Sun would just slide along the horizon. Forever.", shots=[8]),
    dict(text="No real summer. No real winter. All year long.", shots=[9]),
    dict(text="So happy shortest day of the year... unless you're in Australia.", shots=[10]),
]
KEYS = ["tilt", "23.4", "seasons", "distance", "closest", "january", "straight", "winter", "disappears", "12",
        "9", "forever", "slide", "summer", "same", "shortest", "australia"]
PUNCH = ["tilt", "closest", "disappears", "never", "shortest", "australia"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def hm(h):
    m = int(round(h * 60))
    return f"{m // 60}H {m % 60:02d}M"


def params(k, shot, ctx):
    if shot.id == 10:
        return [ctx.w("australia") - shot.start], []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 1:
        return dict(label="AXIAL TILT", value="23.4°", sub="TODAY: DECEMBER SOLSTICE")
    if s == 2:
        return dict(label="AXIAL TILT", value="23.4°", sub="THE REASON FOR SEASONS")
    if s == 3:
        th = ease(u * 1.15)
        km = 152.1 - 5.0 * (1 - math.cos(math.pi * th)) / 2
        return dict(label="DISTANCE TO THE SUN · KM", value=f"{int(round(km * 1e3)):,},000", size=130, color=CYN,
                    sub="CLOSEST: EARLY JANUARY" if th > 0.95 else "FARTHEST: EARLY JULY" if th < 0.05 else "")
    if s == 4:
        k2 = ease((t - 0.25) / 1.3)
        v = 23.4 * (1 - k2)
        return dict(label="AXIAL TILT", value=f"{v:.1f}°", bar=v / 90, color=GRN if v < 0.05 else YEL,
                    vcolor=GRN if v < 0.05 else (255, 255, 255), sub="NO MORE WINTER" if v < 0.05 else "STRAIGHTENING...")
    if s == 5:
        return dict(label="DAYLIGHT · EVERY PLACE ON EARTH", value="12H 00M", color=GRN, sub="12 HOURS OF NIGHT")
    if s == 6:
        return dict(label="NEW YORK DAYLIGHT · TODAY", value=hm(9.25), color=ORG, vcolor=ORG, sub="SHORTEST DAY OF THE YEAR")
    if s == 7:
        h = 9.25 + 2.75 * ease((t - 0.15) / 0.9)
        return dict(label="NEW YORK DAYLIGHT · NO TILT", value=hm(h), color=GRN, vcolor=GRN if h > 11.99 else (255, 255, 255),
                    sub="EVERY DAY OF THE YEAR")
    if s == 8:
        return dict(label="SUN HEIGHT AT THE POLE", value="0°", color=ORG, sub="NO SUNRISE. NO SUNSET.")
    if s == 9:
        return dict(label="CALENDAR", value=MONTHS[min(int(u * 12), 11)], color=CYN, sub="SEASONS: NONE")
    if s == 10:
        if T >= ctx.w("australia") - 0.05:
            return dict(label="AUSTRALIA · TODAY", value="LONGEST DAY", size=120, color=ORG, vcolor=ORG, sub="SUMMER DOWN SOUTH")
        return dict(label="DECEMBER 21", value="SHORTEST DAY", size=120, color=CYN, sub="NORTHERN HALF OF EARTH")
    return None


def draw(d, k, shot, t, T, ctx):
    """Small on-picture labels (DAY / NIGHT, JAN / JUL, the MYTH stamp)."""
    from engine import font, FONT_LAB, FONT_BIG
    s = shot.id
    lab = font(FONT_LAB, 34)
    if s == 3:
        sun = (0.0, -0.03)
        for name, x in (("JUL", 0.205 + 0.022 - 0.07), ("JAN", -0.205 + 0.022 + 0.07)):
            px, py = ctx.px(sun[0] + x, sun[1])
            d.text((px, py), name, font=lab, fill=(255, 255, 255, 230), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 255))
        try:
            a1 = ctx.w("we're", line=2)
        except KeyError:
            a1 = shot.start + 1.2
        if shot.start <= T < a1 + 0.1:
            stamp(d, "MYTH: CLOSER = SUMMER", 880, (255, 72, 64), T - shot.start)
    if s == 5:
        for name, dx, col in (("DAY", -0.095, (255, 220, 120, 255)), ("NIGHT", 0.095, (150, 190, 255, 255))):
            px, py = ctx.px(dx, -0.03 + 0.07)
            d.text((px, py), name, font=font(FONT_BIG, 72), fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))


def stamp(d, text, y, col, age):
    from engine import font, FONT_BIG, W
    from PIL import Image, ImageDraw
    pop = 1 + 0.5 * max(0.0, 1 - age / 0.12)
    f = font(FONT_BIG, 70 * pop)
    tw = d.textlength(text, font=f)
    x0, x1 = W / 2 - tw / 2 - 28, W / 2 + tw / 2 + 28
    d.rounded_rectangle([x0, y - 58 * pop, x1, y + 58 * pop], 16, fill=(0, 0, 0, 170), outline=col + (255,), width=8)
    d.text((W / 2, y), text, font=f, fill=col + (255,), anchor="mm")
    # big strike-through X
    d.line([x0 + 10, y - 50 * pop, x1 - 10, y + 50 * pop], fill=col + (235,), width=10)


def fx(ctx):
    return {
        "shake": [(ctx.w("disappears"), 0.6), (ctx.w("australia"), 0.5)],
        "flash": [(ctx.w("disappears"), 0.3), (ctx.shots[6].start, 0.15)],
    }


def sound(ctx):
    sh = ctx.shots
    return [
        ("boom", 0.0, 0.7, 52),
        ("beep", ctx.w("23.4") if any(w["text"] == "23.4" for w in ctx.words) else sh[1].start + 0.4, 880, 0.25),
        ("glitch", sh[2].start),
        ("ticks", sh[2].start + 0.3, sh[3].start - 0.1, 6, 14, 0.06),
        ("riser", ctx.w("disappears"), 1.4),
        ("boom", ctx.w("disappears"), 0.8, 46),
        ("shimmer", ctx.w("disappears") + 0.1),
        ("ticks", sh[6].start + 0.15, sh[6].start + 1.05, 10, 22, 0.08),
        ("beep", sh[6].start + 1.1, 1318.5, 0.3),
        ("whoosh", sh[8].start),
        ("ticks", sh[8].start, sh[9].start - 0.1, 5, 5, 0.07),
        ("boom", ctx.w("australia"), 0.6, 60),
    ]


UPLOAD = {
    "title": "What If Earth Had No Tilt? 🌍",
    "description": (
        "Today is the shortest day of the year in the northern half of the world - and it's all because Earth leans. "
        "Stand it up straight and the seasons disappear.\n\n"
        "A simplified thought experiment. The counters are illustrations.\n\n"
        "Facts:\n"
        "Earth's axis is tilted about 23.4 degrees, and the tilt (not our distance from the Sun) causes the seasons - NASA Space Place\n"
        "Earth is closest to the Sun (about 147 million km) in early January and farthest (about 152 million km) in early July - NASA\n"
        "New York gets about 9 hours 15 minutes of daylight on the December solstice\n"
        "With no tilt, every place would get about 12 hours of day and 12 of night all year, "
        "and at the poles the Sun would sit on the horizon\n\n"
        "#whatif #earth #space #science #solstice #shorts"
    ),
    "tags": ["what if", "what if earth had no tilt", "earth tilt", "axial tilt", "why do we have seasons", "winter solstice",
             "shortest day of the year", "space facts", "science shorts", "what if lab"],
    "pinned": "North or South: is today your shortest day or your longest? 👇",
}
