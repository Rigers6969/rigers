"""Day 12 - What Happens If Lightning Hits a Plane?  (What If Lab, sim 012)"""

SLUG = "what-if-lab-012-what-happens-if-lightning-hits-a-plane"
NUM = 12
TITLE = ("WHAT HAPPENS IF", "LIGHTNING HITS A PLANE?")
TITLE_SIZE = 96
HUD = "LIGHTNING STRIKE"
MOOD = "dark"
LOOP_TITLE = True
COVER_AT = 1.0

LINES = [
    dict(text="What happens if lightning hits a plane you're on? Here's what you'd feel.", shots=[1]),
    dict(text="It happens a lot. On average, each airliner is hit about once a year.", shots=[2]),
    dict(text="And most of the time, the plane triggers the bolt itself.", shots=[3]),
    dict(text="That bolt is about five times hotter than the Sun's surface.", shots=[4]),
    dict(text="But the current runs along the plane's outer skin,", shots=[5]),
    dict(text="and jumps off at another point, like the tail.", shots=[6]),
    dict(text="Inside, you might see a flash and hear a bang. That's usually it.", shots=[7]),
    dict(text="Every airliner is designed and tested to take the hit.", shots=[8]),
    dict(text="So, would you still pick the window seat?", shots=[9]),
]
KEYS = ["lightning", "plane", "lot", "once", "year", "most", "triggers", "itself", "five", "hotter", "sun's", "surface",
        "current", "outer", "skin", "tail", "flash", "bang", "usually", "designed", "tested", "hit", "window", "seat"]
PUNCH = ["lightning", "year", "itself", "hotter", "skin", "tail", "bang", "tested", "window"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
WHITE = (255, 255, 255)


def _hit2(ctx):
    return ctx.w("once")


def params(k, shot, ctx):
    if shot.id == 1:
        return [ctx.w("lightning") - shot.start], []
    if shot.id == 2:
        return [_hit2(ctx) - shot.start], []
    if shot.id == 7:
        return [ctx.w("flash") - shot.start], []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        hit = _hit2(ctx) - shot.start
        hrs = 1000 * min(1, t / max(hit, .1))
        if t < hit:
            return dict(label="FLIGHT HOURS", value=f"{int(hrs):,}", bar=hrs / 1000, color=CYN, sub="STRIKES SO FAR: 0")
        return dict(label="FLIGHT HOURS", value="1,000", bar=1.0, color=YEL, vcolor=YEL, sub="STRIKES: 1  ·  ABOUT ONCE A YEAR")
    if s == 3:
        v = 90 * min(1, t / max(shot.dur * 0.7, .1))
        return dict(label="STRIKES THE PLANE TRIGGERS", value=f"~{int(v)}%", bar=v / 100, color=ORG,
                    sub="IT SETS OFF THE BOLT ITSELF")
    if s == 4:
        c = 28000 * min(1, t / max(shot.dur * 0.7, .1))
        return dict(label="AIR IN THE BOLT", value=f"{int(c):,}°C", size=135, bar=c / 28000, color=RED,
                    sub="SUN'S SURFACE: ~5,500°C")
    if s == 5:
        return dict(label="CURRENT FLOWS ALONG", value="THE SKIN", size=135, color=CYN, sub="ENTRY POINT: THE NOSE")
    if s == 6:
        return dict(label="EXIT POINT", value="THE TAIL", size=135, color=CYN, sub="OR A WINGTIP")
    if s == 7:
        fl = ctx.w("flash") - shot.start
        if t < fl:
            return dict(label="INSIDE THE CABIN", value="CALM", size=140, color=GRN, sub="SEATBELT SIGN ON")
        return dict(label="INSIDE THE CABIN", value="FLASH + BANG", size=120, color=YEL, vcolor=YEL, sub="USUALLY THAT'S IT")
    if s == 8:
        return dict(label="LIGHTNING PROTECTION", value="BUILT IN", size=140, color=GRN, vcolor=GRN,
                    sub="DESIGNED AND TESTED FOR STRIKES")
    if s == 9:
        return dict(label="YOUR SEAT CHOICE", value="WINDOW?", size=140, color=YEL, vcolor=YEL, sub="TELL US IN THE COMMENTS")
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


def _label(d, ctx, x, y, text, color, size=52):
    from engine import font, FONT_BIG
    px, py = ctx.px(x, y)
    d.text((px, py), text, font=font(FONT_BIG, size), fill=color + (255,), anchor="mm", stroke_width=5,
           stroke_fill=(0, 0, 0, 255))


def draw(d, k, shot, t, T, ctx):
    s = shot.id
    if s == 3 and T >= ctx.w("itself") - 0.05:
        _stamp(d, "THE PLANE STARTS IT", 1530, T - ctx.w("itself") + 0.05, ORG, 96)
    if s == 5:
        _label(d, ctx, 0.07, 0.15, "IN", YEL, 60)
    if s == 6 and t > shot.dur * 0.45:
        _label(d, ctx, 0.07, -0.37, "OUT", YEL, 60)
    if s == 8 and T >= ctx.w("tested") - 0.05:
        _stamp(d, "CERTIFIED FOR LIGHTNING", 1530, T - ctx.w("tested") + 0.05, GRN, 88)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {"shake": [(ctx.w("lightning"), 0.9), (_hit2(ctx), 0.8), (sh[4].start, 0.7), (ctx.w("bang"), 0.7),
                      (ctx.w("tail"), 0.4)],
            "flash": [(ctx.w("lightning"), 0.45), (_hit2(ctx), 0.4), (sh[4].start, 0.35), (ctx.w("flash"), 0.3)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    h2 = _hit2(ctx)
    ev = [("glitch", ctx.w("lightning") - 0.03), ("boom", ctx.w("lightning"), 1.0, 46),
          ("ticks", sh[2].start, h2, 6, 22, 0.05), ("glitch", h2 - 0.03), ("boom", h2, 0.9, 50),
          ("riser", sh[3].end, 1.2), ("glitch", sh[3].start + 0.5),
          ("boom", sh[4].start, 1.0, 44), ("subdrop", sh[4].start + 0.05),
          ("whoosh", sh[5].start + 0.3), ("shimmer", sh[5].start + 0.2), ("glitch", ctx.w("tail")),
          ("boom", ctx.w("tail"), 0.6, 60),
          ("noarp", sh[7].start, ctx.w("flash")), ("boom", ctx.w("bang"), 0.9, 48),
          ("shimmer", sh[8].start + 0.1), ("beep", ctx.w("tested"), 1568, 0.3),
          ("riser", sh[9].start, 1.0), ("boom", sh[9].start, 0.5, 52)]
    return ev


UPLOAD = {
    "title": "What Happens If Lightning Hits a Plane? ⚡✈️",
    "description": (
        "It happens far more often than most people think - and usually the plane starts it.\n\n"
        "Simplified for a short video. The counters are illustrations.\n\n"
        "Facts:\n"
        "On average, an airliner is struck by lightning about once a year, or roughly once every 1,000 flight hours "
        "(Flight Safety Foundation / ONERA, SKYbrary; the US National Weather Service says one or two times a year)\n"
        "About 90% of strikes on aircraft are triggered by the aircraft itself as it flies through a strongly charged "
        "area (Flight Safety Foundation)\n"
        "Lightning heats the air around it to about 50,000 °F (about 28,000 °C), roughly five times hotter than the "
        "surface of the Sun - US National Weather Service\n"
        "The current mostly travels along the conductive outer skin and leaves from another point, often the tail or a "
        "wingtip - FAA, Scientific American\n"
        "Carbon-fibre airliners get a metal mesh in the skin to carry the current. Airliners must be designed and "
        "tested to withstand lightning (FAA certification rules)\n\n"
        "#whatif #aviation #lightning #science #shorts"
    ),
    "tags": ["what if", "what happens if lightning hits a plane", "lightning hits plane", "lightning strike airplane",
             "aviation", "flying", "plane facts", "science shorts", "what if lab"],
    "pinned": "Window or aisle seat in a thunderstorm? ⚡👇",
}
