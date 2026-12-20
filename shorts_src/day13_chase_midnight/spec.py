"""Day 13 - What If You Chased Midnight Around the World?  (What If Lab, sim 013) - posted on New Year's Eve"""
import math

SLUG = "what-if-lab-013-what-if-you-chased-midnight-around-the-world"
NUM = 13
TITLE = ("WHAT IF YOU CHASED", "MIDNIGHT AROUND THE WORLD?")
TITLE_SIZE = 84
HUD = "CHASING MIDNIGHT"
MOOD = "wonder"
LOOP_TITLE = True
COVER_AT = 0.9

LINES = [
    dict(text="What if you chased midnight around the world? You could celebrate New Year twice.", shots=[1]),
    dict(text="New Year takes 26 hours to sweep the planet.", shots=[2]),
    dict(text="It starts in Kiribati, 14 hours ahead of London.", shots=[3]),
    dict(text="It ends on Baker Island, where nobody lives.", shots=[4]),
    dict(text="So could you fly west and celebrate again?", shots=[5]),
    dict(text="Midnight races west at 1,670 kilometers an hour.", shots=[6]),
    dict(text="Jets do about 900. Midnight wins.", shots=[7]),
    dict(text="The trick? Fly east, across the date line.", shots=[8]),
    dict(text="Celebrate in Samoa, hop to American Samoa, and it's December 31st again.", shots=[9]),
    dict(text="Two New Years, 24 hours apart. Where will you be at midnight?", shots=[10]),
]
KEYS = ["midnight", "26", "hours", "christmas", "island", "kiribati", "14", "ahead", "baker", "12", "behind", "nobody",
        "west", "again", "1,670", "900", "wins", "east", "date", "line", "samoa", "american", "31st", "two", "24"]
PUNCH = ["26", "christmas", "nobody", "west", "1,670", "wins", "east", "december", "midnight"]
CAPS = {"31st": "31ST"}

YEL, RED, GRN, CYN, ORG, GOLD = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40), (255, 200, 80)

# the race (screen units): plane x and midnight-line x at the start/end of shots 5-7. Midnight moves ~2x the jet.
RACE = {5: (.15, .10, .15, .05), 6: (.10, .04, .05, -.07), 7: (.04, -.01, -.07, -.17)}


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    if shot.id in RACE:
        return list(RACE[shot.id]), []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 1:
        return dict(label="NEW YEAR'S EVE", value="23:59", sub="2026 → 2027")
    if s == 2:
        h = int(round(26 * ease(u * 1.1)))
        return dict(label="NEW YEAR'S MIDNIGHT", value=f"{h} HOURS", bar=h / 26, color=GOLD,
                    sub="FROM THE FIRST TIME ZONE TO THE LAST")
    if s == 3:
        return dict(label="FIRST TO REACH 2027", value="UTC+14", color=GOLD, sub="CHRISTMAS ISLAND (KIRITIMATI)")
    if s == 4:
        return dict(label="LAST TO REACH 2027", value="UTC−12", color=RED, sub="BAKER ISLAND · UNINHABITED")
    if s == 5:
        return dict(label="THE PLAN", value="FLY WEST", color=CYN, sub="CATCH MIDNIGHT AGAIN AND AGAIN?")
    if s == 6:
        v = int(1670 * ease(u * 1.4))
        return dict(label="MIDNIGHT'S SPEED", value=f"{v:,} KM/H", size=130, color=GOLD, sub="AT THE EQUATOR")
    if s == 7:
        v = int(900 * ease(u * 2.5))
        return dict(label="YOUR JET", value=f"{v} KM/H", size=130, color=RED, vcolor=RED, bar=v / 1670,
                    sub="MIDNIGHT PULLS AWAY")
    if s == 8:
        return dict(label="THE REAL TRICK", value="FLY EAST", color=GRN, vcolor=GRN, sub="ACROSS THE DATE LINE")
    if s == 9:
        k2 = ease((t - 0.25) / 1.5)
        if k2 < 0.5:
            return dict(label="THE DATE IN SAMOA", value="JAN 1", color=GOLD, sub="HAPPY NEW YEAR!")
        return dict(label="THE DATE IN AMERICAN SAMOA", value="DEC 31", color=GRN, vcolor=GRN, sub="IT'S STILL YESTERDAY")
    if s == 10:
        return dict(label="NEW YEARS CELEBRATED", value="2", color=GOLD, vcolor=YEL, sub="24 HOURS APART")
    return None


def _tag(d, text, x, y, color, size=34, anchor="mm"):
    from engine import font, FONT_LAB
    f = font(FONT_LAB, size)
    tw = d.textlength(text, font=f)
    if anchor == "lm":
        x += tw / 2
    elif anchor == "rm":
        x -= tw / 2
    d.rounded_rectangle([x - tw / 2 - 16, y - size * .75, x + tw / 2 + 16, y + size * .75], 12,
                        fill=(0, 0, 0, 170), outline=color + (255,), width=4)
    d.text((x, y), text, font=f, fill=color + (255,), anchor="mm")


def _globe_xy(lat, lon, c, r, lat0, lon0):
    g = (math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon))
    cl, sl = math.cos(lon0), math.sin(lon0)
    a = (g[0] * cl - g[2] * sl, g[1], g[0] * sl + g[2] * cl)
    cy, sy = math.cos(lat0), math.sin(lat0)
    v = (a[0], a[1] * cy - a[2] * sy)
    return c[0] + r * v[0], c[1] + r * v[1]


def draw(d, k, shot, t, T, ctx):
    s = shot.id
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    if s == 3:
        lat, lon = math.radians(1.87), math.radians(-157.4)
        x, y = ctx.px(*_globe_xy(lat, lon, (0, -.03), .22, .15, lon + .25 - .15 * u))
        _tag(d, "CHRISTMAS ISLAND", x, y + 70, (255, 200, 80))
    if s == 4:
        lat, lon = math.radians(.19), math.radians(-176.48)
        x, y = ctx.px(*_globe_xy(lat, lon, (0, -.03), .22, .15, lon - .3 + .15 * u))
        _tag(d, "BAKER ISLAND", x, y + 70, (255, 110, 90))
    if s in RACE:
        p0, p1, m0, m1 = RACE[s]
        pl, md = p0 + (p1 - p0) * u, m0 + (m1 - m0) * u
        x, y = ctx.px(pl, 0.0)
        _tag(d, "YOU", x, y + 85, (255, 255, 255), 32)
        mx, my = ctx.px(md, 0.13)
        _tag(d, "MIDNIGHT", mx, my, (255, 200, 80), 32)
    if s == 8:
        x, y = ctx.px(0.0, 0.16)
        _tag(d, "DATE LINE", x, y, (255, 255, 255), 32)
        lx, ly = ctx.px(-0.14, 0.07)
        rx, ry = ctx.px(0.14, 0.07)
        from engine import font, FONT_BIG
        for txt, xx, colr in (("2027", lx, (255, 200, 80)), ("2026", rx, (90, 235, 130))):
            d.text((xx, ly + 150), txt, font=font(FONT_BIG, 120), fill=colr + (110,), anchor="mm")
        _tag(d, "JAN 1", lx, ly, (255, 200, 80), 46)
        _tag(d, "DEC 31", rx, ry, (90, 235, 130), 46)
    if s == 9:
        ax, ay = ctx.px(-.17, .06)
        bx, by = ctx.px(.15, -.07)
        _tag(d, "SAMOA", ax, ay - 70, (255, 200, 80))
        _tag(d, "AMERICAN SAMOA", min(bx, 1080 - 210), by + 70, (90, 235, 130))
        x, y = ctx.px(-.02, .17)
        _tag(d, "DATE LINE", x, y, (255, 255, 255), 30)


def _pops(t0, t1, rate, offset):
    """Times when the beach fireworks explode (matches show() in scenes.glsl: tt = G + offset)."""
    out = []
    per = 1 / rate
    n = math.floor((t0 + offset) / per) - 1
    while True:
        tb = n * per + 0.6 - offset
        if tb > t1:
            break
        if tb >= t0:
            out.append(tb)
        n += 1
    return out


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {"shake": [(ctx.w("1,670"), 0.4), (ctx.w("wins"), 0.5), (sh[9].start + 0.25 + 0.75, 0.3)],
            "flash": [(ctx.w("wins"), 0.25), (sh[10].start, 0.3)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("shimmer", 0.05), ("boom", 0.0, 0.5, 55)]
    for tb in _pops(sh[1].start, sh[1].end, 2.2, 3.0):
        ev += [("boom", tb, 0.28, 95), ("splat", tb + 0.02)]
    for tb in _pops(sh[10].start, sh[10].end, 3.0, 3.0):
        ev += [("boom", tb, 0.3, 95), ("splat", tb + 0.02)]
    ev += [("ticks", sh[2].start + 0.1, sh[3].start, 6, 18, 0.06),
           ("shimmer", sh[3].start + 0.1), ("beep", sh[3].start + 0.3, 1318.5, 0.2),
           ("subdrop", sh[4].start + 0.1), ("noarp", ctx.w("nobody") - 0.05, ctx.w("nobody") + 1.0),
           ("whoosh", sh[5].start + 0.3), ("riser", ctx.w("1,670"), 1.2), ("boom", ctx.w("1,670"), 0.6, 50),
           ("powerdown", ctx.w("wins")), ("glitch", ctx.w("wins")),
           ("whoosh", sh[8].start + 0.4), ("shimmer", ctx.w("east")),
           ("whoosh", sh[9].start + 0.6), ("beep", sh[9].start + 1.0, 1046.5, 0.25), ("shimmer", sh[9].start + 1.05)]
    return ev


UPLOAD = {
    "title": "What If You Chased Midnight Around the World? 🎆",
    "description": (
        "New Year doesn't arrive all at once. It takes 26 hours to cross the planet. "
        "So can you celebrate it more than once? Flying west won't do it... but there's a trick.\n\n"
        "Happy New Year from What If Lab! A simplified thought experiment: time zones are simplified, "
        "the maps are not to scale and the counters are illustrations.\n\n"
        "Facts:\n"
        "The first place to reach the New Year is Kiritimati (Christmas Island) in Kiribati, at UTC+14 - timeanddate.com, National Geographic\n"
        "The last is Baker Island (and nearby Howland Island), uninhabited US islands at UTC-12 - Atlas Obscura, National Geographic\n"
        "From UTC+14 to UTC-12 is 26 hours\n"
        "Earth spins about 1,670 km/h at the equator (40,075 km in a day), so local midnight sweeps west that fast - Space.com\n"
        "Airliners cruise at roughly 900 km/h, so a normal jet can't keep up with midnight at the equator\n"
        "Samoa (UTC+13, no daylight saving time since 2021) and American Samoa (UTC-11) are 24 hours apart, "
        "and only a short flight apart, so you can see two New Years - timeanddate.com, One Mile at a Time\n\n"
        "#whatif #newyear #newyearseve #timezones #science #shorts"
    ),
    "tags": ["what if", "chasing midnight", "new year", "new years eve", "time zones", "first place to celebrate new year",
             "last place to celebrate new year", "kiribati", "baker island", "samoa", "international date line",
             "science shorts", "what if lab"],
    "pinned": "Where are YOU watching the clock hit midnight tonight? 🎆👇",
}
