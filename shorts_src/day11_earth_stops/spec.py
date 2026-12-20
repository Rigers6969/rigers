"""Day 11 - What If Earth Stopped Spinning for 5 Seconds?  (What If Lab, sim 011)"""

SLUG = "what-if-lab-011-what-if-earth-stopped-spinning-for-5-seconds"
NUM = 11
TITLE = ("WHAT IF EARTH STOPPED", "SPINNING FOR 5 SECONDS?")
TITLE_SIZE = 86
HUD = "EARTH'S SPIN: OFF"
MOOD = "tense"
LOOP_TITLE = True

LINES = [
    dict(text="What if Earth stopped spinning for 5 seconds? You'd keep going, faster than sound.", shots=[1]),
    dict(text="At the equator, the ground moves at about 1,670 kilometers per hour.", shots=[2]),
    dict(text="That's faster than sound. And you move with it.", shots=[3]),
    dict(text="Now the planet stops. You don't.", shots=[4]),
    dict(text="Anything not tied down keeps flying east. Even the oceans.", shots=[5]),
    dict(text="So does the air: winds faster than any hurricane.", shots=[6]),
    dict(text="And the damage hits in the first instant.", shots=[7]),
    dict(text="But at the North Pole, you'd barely notice. You'd just stop turning on the spot.", shots=[8]),
    dict(text="Luckily, nothing in nature can stop Earth like that.", shots=[9]),
    dict(text="So, where would you want to be standing?", shots=[10]),
]
CAPS = {"1670": "1,670"}
KEYS = ["earth", "spinning", "equator", "kilometers", "faster", "sound", "stops", "don't", "east", "oceans", "air",
        "hurricane", "damage", "instant", "north", "pole", "barely", "notice", "spot", "nothing", "nature", "standing"]
PUNCH = ["1,670", "sound", "stops", "don't", "oceans", "hurricane", "instant", "pole", "spot", "nothing", "standing"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
WHITE = (255, 255, 255)


def params(k, shot, ctx):
    return [], []


def _stopclock(T, ctx):
    sh = {s.id: s for s in ctx.shots}
    a, b = sh[4].start + 0.25, sh[8].start
    return min(5.0, max(0.0, (T - a) / (b - a) * 5.0))


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        v = 1670 * min(1, t / max(shot.dur * 0.75, .1))
        return dict(label="GROUND SPEED AT THE EQUATOR", value=f"{int(v):,} KM/H", size=130, bar=v / 1670, color=YEL,
                    sub="ABOUT 1,040 MPH")
    if s == 3:
        return dict(label="FASTER THAN SOUND", value="1,670 KM/H", size=130, bar=1.0, color=CYN,
                    sub="SPEED OF SOUND: ~1,235 KM/H")
    if s in (4, 5, 6, 7):
        c = _stopclock(T, ctx)
        labs = {4: "EARTH STOPPED · YOU: 1,670 KM/H", 5: "STILL MOVING EAST", 6: "WIND: ~1,670 KM/H",
                7: "THE DAMAGE"}
        subs = {4: "THE GROUND: 0 KM/H", 5: "PEOPLE · CARS · OCEANS", 6: "RECORD GUST EVER: 408 KM/H",
                7: "HITS IN THE FIRST INSTANT"}
        if s == 4 and t < 0.25:
            return dict(label="EARTH SPINNING", value="0.00 S", bar=1.0, color=GRN, sub="ALL NORMAL")
        return dict(label=labs[s], value=f"{c:.2f} S", bar=1 - c / 5, color=RED, vcolor=WHITE, sub=subs[s])
    if s == 8:
        return dict(label="YOUR SPEED AT THE NORTH POLE", value="~0 KM/H", size=140, color=GRN, vcolor=GRN,
                    sub="JUST ONE SLOW TURN A DAY")
    if s == 9:
        return dict(label="FORCE IN NATURE THAT COULD DO THIS", value="NONE", size=150, color=GRN, vcolor=GRN,
                    sub="A PURE THOUGHT EXPERIMENT")
    return None


def _stamp(d, text, y, age, color, size=110):
    from engine import font, FONT_BIG, W
    pop = 1 + 0.6 * max(0.0, 1 - age / 0.12)
    f = font(FONT_BIG, int(size * pop))
    tw = d.textlength(text, font=f)
    h = size * 0.62 * pop
    d.rounded_rectangle([W / 2 - tw / 2 - 36, y - h, W / 2 + tw / 2 + 36, y + h], 22,
                        fill=(0, 0, 0, 160), outline=color + (255,), width=11)
    d.text((W / 2, y), text, font=f, fill=color + (255,), anchor="mm")


def _label(d, ctx, x, y, text, color, size=50):
    from engine import font, FONT_BIG
    px, py = ctx.px(x, y)
    d.text((px, py), text, font=font(FONT_BIG, size), fill=color + (255,), anchor="mm", stroke_width=5,
           stroke_fill=(0, 0, 0, 255))


def draw(d, k, shot, t, T, ctx):
    s = shot.id
    if s == 3:
        _label(d, ctx, 0.0, 0.06, "YOU", YEL, 58)
    if s == 4 and t > 0.25:
        _label(d, ctx, -0.17, 0.12, "EAST →", WHITE, 60)
    if s == 8:
        _label(d, ctx, 0.0, 0.06, "NORTH POLE", GRN, 54)
    if s == 4 and T >= ctx.w("don't") - 0.05:
        _stamp(d, "YOU DON'T STOP", 1530, T - ctx.w("don't") + 0.05, RED, 100)
    if s == 6 and T >= ctx.w("hurricane") - 0.05:
        _stamp(d, "4X THE RECORD GUST", 1530, T - ctx.w("hurricane") + 0.05, ORG, 96)
    if s == 8 and T >= ctx.w("spot") - 0.05:
        _stamp(d, "BARELY NOTICE", 1530, T - ctx.w("spot") + 0.05, GRN, 100)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    stop = sh[4].start + 0.25
    return {"shake": [(stop, 1.0), (stop + 0.25, 0.8), (sh[5].start, 0.7), (sh[6].start, 0.6), (ctx.w("hurricane"), 0.6),
                      (sh[7].start, 0.6)],
            "flash": [(stop, 0.35), (sh[9].start, 0.2)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    stop = sh[4].start + 0.25
    ev = [("boom", 0.0, 0.6, 50), ("whoosh", 0.3),
          ("ticks", sh[2].start, sh[3].start, 6, 18, 0.05), ("beep", sh[3].start + 0.05, 1318.5, 0.3),
          ("whoosh", sh[3].start + 0.4), ("riser", stop, 1.0),
          ("glitch", stop - 0.05), ("boom", stop, 1.0, 44), ("subdrop", stop + 0.05),
          ("whoosh", stop + 0.3), ("boom", sh[5].start, 0.7, 55), ("whoosh", sh[5].start + 0.4),
          ("whoosh", sh[6].start + 0.2), ("whoosh", sh[6].start + 0.6), ("boom", ctx.w("hurricane"), 0.7, 50),
          ("boom", sh[7].start, 0.6, 46), ("ticks", stop, sh[8].start, 10, 10, 0.04),
          ("beep", sh[8].start - 0.05, 1568, 0.3), ("noarp", sh[8].start, sh[8].start + 0.8),
          ("shimmer", sh[8].start + 0.1), ("shimmer", ctx.w("spot")), ("whoosh", sh[9].start + 0.3),
          ("riser", sh[10].start, 1.0), ("boom", sh[10].start, 0.5, 52)]
    return ev


UPLOAD = {
    "title": "What If Earth Stopped Spinning for 5 Seconds? 🌍",
    "description": (
        "5 seconds sounds harmless. It isn't - unless you're standing at the North Pole.\n\n"
        "A pure thought experiment: no natural force could stop Earth like this. The counters are illustrations and the "
        "effects are simplified.\n\n"
        "Facts:\n"
        "Earth's surface at the equator moves at about 1,670 km/h (about 1,040 mph): roughly 40,075 km around in about "
        "23 h 56 min\n"
        "That's faster than the speed of sound in air (about 1,235 km/h at 20 °C)\n"
        "If the ground stopped suddenly, everything not attached - people, cars, the oceans and the atmosphere - would keep "
        "moving east at close to its old speed\n"
        "The strongest wind gust ever measured was 408 km/h (Barrow Island, Australia, 1996, WMO)\n"
        "The closer you are to a pole, the slower the ground moves. At the pole itself you only turn once a day, so you'd "
        "barely notice\n"
        "Scientists say there is no natural force that could stop Earth from spinning\n\n"
        "#whatif #earth #physics #science #shorts"
    ),
    "tags": ["what if", "what if earth stopped spinning", "earth stopped spinning for 5 seconds",
             "what if earth stopped spinning for 5 seconds", "earth rotation", "physics", "science shorts", "what if lab"],
    "pinned": "Where would YOU want to be standing when it happens? 🌍👇",
}
