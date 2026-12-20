"""Day 15 - What If the Sun Turned Into a Black Hole?  (What If Lab, sim 015)"""

SLUG = "what-if-lab-015-what-if-the-sun-turned-into-a-black-hole"
NUM = 15
TITLE = ("WHAT IF THE SUN TURNED", "INTO A BLACK HOLE?")
TITLE_SIZE = 92
HUD = "BLACK HOLE SUN"
MOOD = "dark"
LOOP_TITLE = True
COVER_AT = 0.9

LINES = [
    dict(text="What if the Sun turned into a black hole? The scary part isn't what you think.", shots=[1]),
    dict(text="Same mass, crushed into a ball just 6 kilometers wide.", shots=[2]),
    dict(text="Would it swallow Earth? No. Our orbit wouldn't change.", shots=[3]),
    dict(text="Gravity depends on mass and distance. Neither changed.", shots=[4]),
    dict(text="For 8 minutes and 20 seconds, nobody would notice.", shots=[5]),
    dict(text="Then: darkness. A bare black hole doesn't shine.", shots=[6]),
    dict(text="Within a week: minus 18 Celsius. Within a year: minus 73.", shots=[7]),
    dict(text="Relax. The Sun would need about 20 times more mass to do this.", shots=[8]),
    dict(text="So which is scarier: the black hole, or the cold?", shots=[9]),
]
KEYS = ["sun", "black", "hole", "mass", "6", "kilometers", "swallow", "no", "orbit", "change", "gravity", "distance",
        "neither", "8", "20", "seconds", "notice", "darkness", "light", "week", "18", "year", "73", "can't", "times",
        "scarier", "cold", "relax", "shine"]
PUNCH = ["6", "no", "neither", "notice", "darkness", "18", "73", "relax", "20", "cold"]


YEL, RED, GRN, CYN, ORG, ICE = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40), (170, 215, 255)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        kk = ease(u * 1.35)
        km = 1_392_000 * (1 - kk) ** 2.2
        km = max(km, 6)
        return dict(label="WIDTH OF THE SUN", value=f"{int(km):,} KM", size=130 if km > 9999 else 150,
                    color=ORG if km > 6 else CYN, vcolor=(255, 255, 255) if km > 6 else CYN,
                    sub="SAME MASS · SQUEEZED" if km > 6 else "A BLACK HOLE, ABOUT 6 KM ACROSS")
    if s == 3:
        return dict(label="EARTH'S ORBIT", value="UNCHANGED", size=130, color=GRN, vcolor=GRN, sub="STILL ~150 MILLION KM AWAY")
    if s == 4:
        return dict(label="SUN'S PULL ON EARTH", value="100%", bar=1.0, color=CYN, sub="SAME MASS · SAME DISTANCE")
    if s == 5:
        left = max(0.0, 500 * (1 - u))
        m, sec = divmod(int(round(left)), 60)
        return dict(label="LAST SUNLIGHT STILL ARRIVING", value=f"{m:02d}:{sec:02d}", color=YEL,
                    sub="LIGHT TAKES ~8 MIN 20 S TO REACH US")
    if s == 6:
        v = int(100 * (1 - ease(t / 0.5)))
        return dict(label="SUNLIGHT", value=f"{v}%", bar=v / 100, color=RED, vcolor=RED if v == 0 else (255, 255, 255),
                    sub="NOTHING FALLING IN = NO GLOW")
    if s == 7:
        tw, ty = ctx.w("week", line=6), ctx.w("year", line=6)
        if T < tw:
            v, sub = 15, "AVERAGE SURFACE TODAY"
        elif T < ty:
            v, sub = round(15 - 33 * ease((T - tw) / 0.8)), "AFTER 1 WEEK"
        else:
            v, sub = round(-18 - 55 * ease((T - ty) / 0.8)), "AFTER 1 YEAR"
        txt = f"{v}°C".replace("-", "−")
        return dict(label="EARTH'S AVERAGE TEMPERATURE", value=txt, color=ICE, vcolor=(255, 255, 255) if v > 0 else ICE, sub=sub)
    if s == 8:
        return dict(label="MASS NEEDED FOR A BLACK HOLE", value="~20×", color=CYN, sub="THE SUN HAS 1× · IT WILL END AS A WHITE DWARF")
    if s == 9:
        return dict(label="YOUR VOTE", value="BLACK HOLE / COLD", size=96, color=YEL, sub="TELL US IN THE COMMENTS")
    return None


def _tag(d, text, x, y, color, size=34):
    from engine import font, FONT_LAB
    f = font(FONT_LAB, size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x - tw / 2 - 16, y - size * .75, x + tw / 2 + 16, y + size * .75], 12,
                        fill=(0, 0, 0, 170), outline=color + (255,), width=4)
    d.text((x, y), text, font=f, fill=color + (255,), anchor="mm")


def _stamp(d, text, y, age, color, size=130):
    from engine import font, FONT_BIG, W
    pop = 1 + 0.6 * max(0.0, 1 - age / 0.12)
    f = font(FONT_BIG, int(size * pop))
    tw = d.textlength(text, font=f)
    h = size * 0.62 * pop
    d.rounded_rectangle([W / 2 - tw / 2 - 36, y - h, W / 2 + tw / 2 + 36, y + h], 22,
                        fill=(0, 0, 0, 160), outline=color + (255,), width=11)
    d.text((W / 2, y), text, font=f, fill=color + (255,), anchor="mm")


def draw(d, k, shot, t, T, ctx):
    s = shot.id
    if s == 3 and T >= ctx.w("no", line=2) - 0.05:
        _stamp(d, "NOT SWALLOWED", 1530, T - ctx.w("no", line=2) + 0.05, GRN, 100)
    if s == 4:
        x, y = ctx.px(-.135, .185)
        _tag(d, "SUN", x, y, ORG)
        x, y = ctx.px(.135, .185)
        _tag(d, "BLACK HOLE", x, y, CYN)
        if T >= ctx.w("neither") - 0.05:
            _stamp(d, "SAME PULL", 1530, T - ctx.w("neither") + 0.05, CYN, 110)
    if s == 8:
        x, y = ctx.px(-.17, -.07)
        _tag(d, "SUN · 1×", x, y, YEL)
        x, y = ctx.px(.08, -.19)
        if t > 0.3:
            _tag(d, "~20× MORE MASS", x, y, CYN)
    if s == 9:
        x, y = ctx.px(-.14, -.2)
        _tag(d, "BLACK HOLE", x, y, CYN)
        x, y = ctx.px(.14, -.2)
        _tag(d, "THE COLD", x, y, ICE)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    bh = sh[2].start + 0.76 * sh[2].dur
    return {"shake": [(bh, 0.9), (ctx.w("no", line=2), 0.4), (ctx.w("darkness"), 0.5), (ctx.w("18"), 0.4), (ctx.w("73"), 0.5)],
            "flash": [(bh, 0.5)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    bh = sh[2].start + 0.76 * sh[2].dur
    return [("boom", 0.0, 0.7, 48), ("riser", bh, 1.4), ("boom", bh, 1.0, 42), ("glitch", bh),
            ("shimmer", ctx.w("no", line=2)), ("whoosh", sh[4].start + 0.3),
            ("ticks", sh[5].start + 0.05, sh[6].start, 6, 16, 0.07),
            ("powerdown", sh[6].start), ("subdrop", sh[6].start + 0.1), ("noarp", sh[6].start, sh[6].end),
            ("boom", ctx.w("18"), 0.5, 60), ("boom", ctx.w("73"), 0.7, 50), ("glitch", ctx.w("73")),
            ("shimmer", sh[8].start + 0.1),
            ("riser", sh[9].start, 1.0), ("boom", sh[9].start, 0.5, 52)]


UPLOAD = {
    "title": "What If the Sun Turned Into a Black Hole? ☀️🕳️",
    "description": (
        "Would a black hole Sun swallow the Earth? No - and the real problem is much colder.\n\n"
        "A thought experiment, simplified. The Sun can never actually do this. The counters are illustrations "
        "and the pictures are not to scale.\n\n"
        "Facts:\n"
        "A black hole with the Sun's mass would have a radius (Schwarzschild radius) of about 3 km - about 6 km across. "
        "The Sun today is about 1.39 million km wide - NASA\n"
        "If the Sun were replaced by a black hole of the same mass, Earth's orbit would not change - NASA, Chandra X-ray Center\n"
        "Gravity outside a body depends on its mass and your distance from it - NASA JPL\n"
        "Sunlight takes about 8 minutes 20 seconds to reach Earth - NASA\n"
        "A black hole with nothing falling into it gives off no light of its own\n"
        "Without sunlight, estimates say Earth's average surface temperature would fall to about −18°C (0°F) within a week "
        "and about −73°C (−100°F) within a year - Popular Science, Live Science\n"
        "The Sun is too small to become a black hole: it would need about 20 times more mass. It will end as a "
        "white dwarf - NASA\n\n"
        "#whatif #blackhole #sun #space #science #shorts"
    ),
    "tags": ["what if", "what if the sun turned into a black hole", "black hole", "sun", "black hole sun",
             "schwarzschild radius", "space facts", "astronomy", "science shorts", "what if lab"],
    "pinned": "Be honest: which scares you more - the black hole or the cold? 🕳️🥶👇",
}
