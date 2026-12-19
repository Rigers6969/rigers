"""Day 4 - What Happens If You Stay Awake for 24 Hours?  (What If Lab, sim 004)"""

SLUG = "what-if-lab-004-what-happens-if-you-stay-awake-for-24-hours"
NUM = 4
TITLE = ("WHAT IF YOU STAY", "AWAKE FOR 24 HOURS?")
TITLE_SIZE = 100
HUD = "24 HOURS WITHOUT SLEEP"
MOOD = "tense"
LOOP_TITLE = True

LINES = [
    dict(text="What happens if you stay awake for 24 hours?", shots=[1]),
    dict(text="Hour 16: adenosine, a sleep chemical, builds up in your brain.", shots=[2]),
    dict(text="Hour 18: your reactions slow down like you've had a drink.", shots=[3]),
    dict(text="Hour 20: it's 4 a.m., and your body temperature is near its lowest.", shots=[4]),
    dict(text="Then come microsleeps: blackouts for seconds, sometimes with your eyes open.", shots=[5]),
    dict(text="You get hungrier, and you crave junk food.", shots=[6]),
    dict(text="Hour 24: you're as impaired as someone legally drunk.", shots=[7]),
    dict(text="The fix? One good night of sleep. So... go to bed.", shots=[8, (9, "so")]),
]
KEYS = ["24", "16", "18", "20", "4", "adenosine", "brain", "drink", "lowest", "microsleeps", "blackouts", "eyes",
        "hungrier", "junk", "drunk", "sleep", "bed"]
PUNCH = ["adenosine", "drink", "lowest", "blackouts", "junk", "drunk", "bed"]

YEL, RED, GRN, CYN, ORG, PUR = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40), (200, 120, 255)

# clock ranges per shot (hours awake at the start and end of the shot)
CLOCK = {2: (16, 18), 3: (18, 20), 4: (20, 21), 5: (21, 22), 6: (22, 23.999)}


def clock(h):
    s = int(h * 3600)
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def alert(h):
    return max(0.06, 1 - (h - 8) / 17)


def params(k, shot, ctx):
    if shot.id == 5:
        b = ctx.w("blackouts") - shot.start
        s = ctx.w("seconds") - shot.start
        return [b, b + 0.5, s + 0.05, s + 0.45], []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    subs = {2: "SLEEP PRESSURE BUILDING", 3: "LIKE A BLOOD ALCOHOL OF 0.05%", 4: "BODY TEMPERATURE NEAR ITS LOWEST",
            5: "MICROSLEEPS", 6: "HUNGER HORMONE GOING UP"}
    if s in CLOCK:
        a, b = CLOCK[s]
        h = a + (b - a) * u
        al = alert(h)
        return dict(label="HOURS AWAKE", value=clock(h), bar=al, color=GRN if al > .6 else YEL if al > .3 else RED,
                    sub=subs[s], vcolor=(255, 255, 255))
    if s == 7:
        return dict(label="HOURS AWAKE", value="24:00:00", bar=alert(24), color=RED, vcolor=RED, sub="LIKE A BLOOD ALCOHOL OF 0.10%")
    if s in (8, 9):
        if s == 8:
            b = 0.06 + 0.94 * min(1, t / max(shot.dur * 0.9, 0.1))
        else:
            b = 1.0
        return dict(label="ONE GOOD NIGHT OF SLEEP", value="RECHARGING" if b < 0.999 else "RECHARGED", size=120,
                    bar=b, color=GRN, vcolor=GRN if b >= 0.999 else (255, 255, 255), sub=f"{int(b * 100)}%")
    return None


def draw(d, k, shot, t, T, ctx):
    from engine import font, FONT_BIG, W, H
    s = shot.id
    if s == 5:
        P = shot.P
        for a, b in ((P[0], P[1]), (P[2], P[3])):
            if a <= t < b:
                f = font(FONT_BIG, 120)
                d.text((W / 2, H / 2 - 40), "MICROSLEEP", font=f, fill=(255, 255, 255, 235), anchor="mm")
                d.text((W / 2, H / 2 + 60), f"{t - a:.1f} S", font=font(FONT_BIG, 70), fill=(255, 72, 64, 255), anchor="mm")
    if s == 8:
        f = font(FONT_BIG, 80)
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1.0
            x, y = ctx.px(-0.12 + 0.07 * ph + 0.02 * i, -0.0 + 0.2 * ph)
            a = int(255 * min(1, ph * 4) * (1 - ph))
            d.text((x, y), "Z", font=font(FONT_BIG, 60 + 40 * ph), fill=(120, 255, 160, a), anchor="mm",
                   stroke_width=4, stroke_fill=(0, 0, 0, a))


def fx(ctx):
    return {
        "shake": [(ctx.w("drink"), 0.5), (ctx.w("drunk"), 0.8)],
        "flash": [(ctx.shots[6].start, 0.3)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("boom", 0.0, 0.6, 50), ("heart", 0.15, sh[2].start, 0.85)]
    for sid in (2, 3, 4, 5, 6):
        ev.append(("ticks", sh[sid].start + 0.05, sh[sid].end - 0.05, 8, 8, 0.05))
    p = sh[5].P
    for a, b in ((p[0], p[1]), (p[2], p[3])):
        ev += [("glitch", sh[5].start + a), ("silence", sh[5].start + a, sh[5].start + b)]
    ev += [("gulp", ctx.w("hungrier")), ("gulp", ctx.w("junk") + 0.1),
           ("subdrop", sh[7].start), ("boom", ctx.w("drunk"), 0.8, 45)]
    x = sh[7].start + 0.1
    while x < sh[7].end - 0.2:
        ev.append(("beep", x, 880, 0.18)); x += 0.5
    ev += [("shimmer", sh[8].start), ("noarp", sh[7].start, sh[7].end)]
    return ev


UPLOAD = {
    "title": "What Happens If You Stay Awake for 24 Hours? 😵",
    "description": (
        "Hour by hour, here is what one all-nighter does to your brain and body - and why hour 24 is like being drunk.\n\n"
        "Simplified for a short video. Not medical advice. The counters are illustrations.\n\n"
        "Facts:\n"
        "About 17-18 hours awake affects you like a blood alcohol level of 0.05%, and 24 hours like 0.10% "
        "(above the 0.08% legal driving limit in the US) - CDC / NIOSH, Sleep Foundation\n"
        "Adenosine builds up in the brain the longer you are awake and creates 'sleep pressure'\n"
        "Body temperature drops to its daily low in the early morning hours\n"
        "Microsleeps are lapses of up to about 15 seconds, and can happen even with your eyes open - Sleep Foundation\n"
        "Missing sleep raises the hunger hormone ghrelin and makes junk food more tempting\n\n"
        "#whatif #sleep #brain #science #body #shorts"
    ),
    "tags": ["what if", "what happens if you stay awake for 24 hours", "staying awake for 24 hours", "all nighter",
             "sleep deprivation", "microsleep", "adenosine", "body facts", "science shorts", "what if lab"],
    "pinned": "What's the longest YOU have ever stayed awake? ⏰👇",
}
