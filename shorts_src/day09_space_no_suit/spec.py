"""Day 9 - What If You Went to Space Without a Suit?  (What If Lab, sim 009)"""

SLUG = "what-if-lab-009-what-if-you-went-to-space-without-a-suit"
NUM = 9
TITLE = ("WHAT IF YOU WENT TO SPACE", "WITHOUT A SUIT?")
TITLE_SIZE = 90
HUD = "NO SPACESUIT"
MOOD = "dark"
LOOP_TITLE = True

LINES = [
    dict(text="What if you went to space without a suit? You'd stay awake for about 15 seconds.", shots=[1]),
    dict(text="First, breathe out. Held air could tear your lungs.", shots=[2]),
    dict(text="You wouldn't explode. Your skin holds you together.", shots=[3]),
    dict(text="But you'd swell, as water in your body turns to vapor.", shots=[4]),
    dict(text="You wouldn't freeze instantly either.", shots=[5]),
    dict(text="The real killer is no oxygen. In 10 to 15 seconds, you black out.", shots=[6]),
    dict(text="In 1966, a NASA test subject felt the saliva boil on his tongue,", shots=[7]),
    dict(text="then woke up fine when the air came back.", shots=[8]),
    dict(text="Back inside within about 90 seconds, you might survive.", shots=[9]),
    dict(text="So, would you still go without a suit?", shots=[10]),
]
KEYS = ["space", "suit", "breathe", "out", "tear", "lungs", "explode", "skin", "swell", "vapor", "freeze", "instantly",
        "killer", "oxygen", "black", "1966", "nasa", "saliva", "boil", "fine", "90", "seconds", "survive"]
PUNCH = ["breathe", "explode", "swell", "freeze", "oxygen", "black", "boil", "fine", "survive", "suit"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
WHITE = (255, 255, 255)


def mmss(s):
    s = max(0, int(s))
    return f"{s // 60:02d}:{s % 60:02d}"


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        b = min(1, 0.45 + 0.55 * u * 1.3)
        return dict(label="AIR IN YOUR LUNGS", value="EXPANDING", size=125, bar=b, color=RED if b > .8 else ORG,
                    vcolor=RED if b > .8 else WHITE, sub="NO AIR PRESSURE OUTSIDE")
    if s == 3:
        return dict(label="WILL YOU EXPLODE?", value="NO", size=150, color=GRN, vcolor=GRN, sub="YOUR SKIN HOLDS YOU TOGETHER")
    if s == 4:
        return dict(label="BODY", value="SWELLING", size=130, bar=0.2 + 0.6 * u, color=ORG, sub="WATER TURNS TO VAPOR")
    if s == 5:
        return dict(label="FREEZE INSTANTLY?", value="NO", size=150, color=CYN, vcolor=CYN, sub="NO AIR = HEAT ESCAPES SLOWLY")
    if s == 6:
        sec = min(15.0, 15.0 * min(1, t / max(shot.dur * 0.85, .1)))
        left = 1 - sec / 15
        return dict(label="NO OXYGEN · SECONDS", value=f"{sec:04.1f}", bar=left, color=GRN if left > .5 else YEL if left > .2 else RED,
                    vcolor=RED if sec >= 15 else WHITE, sub="CONSCIOUS" if sec < 10 else "BLACKING OUT")
    if s == 7:
        return dict(label="1966 · NASA VACUUM CHAMBER", value="SUIT LEAK", size=125, color=RED, vcolor=RED,
                    sub="SALIVA BOILING ON HIS TONGUE")
    if s == 8:
        return dict(label="TEST SUBJECT", value="OK", size=150, color=GRN, vcolor=GRN, sub="AIR BACK · HE WOKE UP")
    if s == 9:
        left = max(0.0, 90 - 75 * min(1, t / max(shot.dur * 0.9, .1)))
        return dict(label="RESCUE WINDOW (ROUGH)", value=mmss(left), bar=left / 90, color=YEL, sub="ESTIMATE FROM ANIMAL TESTS")
    return None


def _stamp(d, text, y, age, color, size=120):
    from engine import font, FONT_BIG, W
    pop = 1 + 0.6 * max(0.0, 1 - age / 0.12)
    f = font(FONT_BIG, int(size * pop))
    tw = d.textlength(text, font=f)
    h = size * 0.62 * pop
    d.rounded_rectangle([W / 2 - tw / 2 - 36, y - h, W / 2 + tw / 2 + 36, y + h], 22,
                        fill=(0, 0, 0, 160), outline=color + (255,), width=11)
    d.text((W / 2, y), text, font=f, fill=color + (255,), anchor="mm")


def draw(d, k, shot, t, T, ctx):
    from engine import font, FONT_BIG, W, H
    s = shot.id
    if s == 2 and T >= ctx.w("breathe") - 0.05:
        _stamp(d, "BREATHE OUT!", 1530, T - ctx.w("breathe") + 0.05, YEL, 110)
    if s == 3 and T >= ctx.w("explode") - 0.05:
        _stamp(d, "NO EXPLOSION", 1530, T - ctx.w("explode") + 0.05, GRN, 104)
    if s == 5 and T >= ctx.w("freeze") - 0.05:
        _stamp(d, "STILL WARM", 1530, T - ctx.w("freeze") + 0.05, ORG, 104)
    if s == 6:
        tb = ctx.w("black") - 0.05
        if T >= tb:
            a = int(255 * min(1, (T - tb) / 0.25))
            if int((T - tb) * 4) % 2 == 0 or T - tb > 0.8:
                d.text((W / 2, H / 2 - 40), "BLACKOUT", font=font(FONT_BIG, 150), fill=(255, 72, 64, a), anchor="mm",
                       stroke_width=6, stroke_fill=(0, 0, 0, a))
    if s == 9 and T >= ctx.w("survive") - 0.05:
        _stamp(d, "MIGHT SURVIVE", 1530, T - ctx.w("survive") + 0.05, GRN, 104)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {"shake": [(ctx.w("tear"), 0.6), (ctx.w("explode"), 0.5), (ctx.w("black"), 0.8), (ctx.w("boil"), 0.5)],
            "flash": [(ctx.w("black"), 0.3), (sh[8].start, 0.35), (sh[3].start, 0.2)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    tb = ctx.w("black")
    ev = [("boom", 0.0, 0.7, 50), ("whoosh", 0.4),
          ("breath", ctx.w("breathe") + 0.05), ("glitch", ctx.w("tear")), ("boom", ctx.w("tear"), 0.6, 60),
          ("boom", ctx.w("explode"), 0.7, 48), ("shimmer", sh[3].start + 0.8),
          ("whoosh", sh[4].start + 0.3), ("ticks", sh[4].start, sh[5].start, 8, 18, 0.04),
          ("shimmer", sh[5].start + 0.1),
          ("heart", sh[6].start + 0.1, tb, 0.7), ("ticks", sh[6].start, tb, 4, 12, 0.06),
          ("powerdown", tb - 0.1), ("silence", tb + 0.1, sh[7].start - 0.05), ("subdrop", sh[7].start),
          ("noarp", sh[7].start, sh[8].start), ("glitch", ctx.w("boil"))]
    x = sh[7].start + 0.1
    while x < sh[8].start - 0.1:
        ev.append(("beep", x, 880, 0.14)); x += 0.5
    ev += [("shimmer", sh[8].start + 0.05), ("beep", sh[8].start + 0.1, 1568, 0.3),
           ("ticks", sh[9].start, sh[10].start, 6, 14, 0.05), ("boom", ctx.w("survive"), 0.6, 52),
           ("riser", sh[10].start, 1.0), ("boom", sh[10].start, 0.6, 50)]
    return ev


UPLOAD = {
    "title": "What If You Went to Space Without a Suit? 🧑‍🚀",
    "description": (
        "Forget the movies: you wouldn't explode and you wouldn't freeze solid. The real danger is much faster.\n\n"
        "⚠️ Simplified thought experiment. The counters are illustrations - real times vary.\n\n"
        "Facts:\n"
        "Holding your breath during a sudden decompression is the worst mistake - the trapped air expands and can tear the "
        "lungs, so you'd need to breathe out - NASA / space medicine summaries (Scientific American, Live Science)\n"
        "You would not explode: skin is strong and elastic enough to hold you together\n"
        "Ebullism: at very low pressure, water in body tissues turns to vapor and the body swells\n"
        "You would not freeze instantly: with no air around you, the body loses heat slowly (mostly by radiation)\n"
        "Without oxygen you'd lose consciousness in about 10-15 seconds (NASA's Bioastronautics Data Book: about 9-11 s "
        "of useful consciousness)\n"
        "1966: NASA test subject Jim LeBlanc's suit leaked in a vacuum chamber in Houston. He remembered feeling the saliva "
        "on his tongue start to boil, passed out after about 14 seconds and recovered once the chamber was repressurized - "
        "Guinness World Records, NASA accounts\n"
        "In 1960s animal tests, dogs exposed to near vacuum for up to about 90 seconds survived; longer exposures were often "
        "deadly (Scientific American). The 90-second human window is a rough estimate.\n\n"
        "#whatif #space #science #astronaut #shorts"
    ),
    "tags": ["what if", "what if you went to space without a suit", "space without a spacesuit", "vacuum", "astronaut",
             "space facts", "science shorts", "ebullism", "what if lab"],
    "pinned": "Be honest: would you take a 10-second space walk without a suit? 🧑‍🚀👇",
}
