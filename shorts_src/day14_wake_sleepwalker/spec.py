"""Day 14 - What Happens If You Wake Up a Sleepwalker?  (What If Lab, sim 014)"""

SLUG = "what-if-lab-014-what-happens-if-you-wake-up-a-sleepwalker"
NUM = 14
TITLE = ("WHAT IF YOU WAKE UP", "A SLEEPWALKER?")
TITLE_SIZE = 100
HUD = "NIGHT WATCH · 02:14 AM"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What happens if you wake up a sleepwalker? Almost everyone gets this wrong.", shots=[1]),
    dict(text="They say it could give them a heart attack.", shots=[2]),
    dict(text="That's a myth. Waking them won't hurt them.", shots=[3]),
    dict(text="A sleepwalker is stuck halfway between deep sleep and awake.", shots=[4]),
    dict(text="Eyes open... but nobody's home.", shots=[5]),
    dict(text="Shake or shout, and they can wake up confused, scared, even lashing out.", shots=[6]),
    dict(text="And most won't remember a thing.", shots=[7]),
    dict(text="The real danger is the walking: stairs, windows, open doors.", shots=[8]),
    dict(text="So stay calm, and gently guide them back to bed.", shots=[9]),
    dict(text="Would you wake them?", shots=[10]),
]
KEYS = ["sleepwalker", "heart", "attack", "myth", "won't", "hurt", "halfway", "deep", "awake", "open", "nobody's",
        "confused", "scared", "lashing", "remember", "danger", "stairs", "windows", "doors", "calm", "gently", "bed", "you"]
PUNCH = ["attack", "myth", "halfway", "nobody's", "shout", "lashing", "thing", "danger", "gently", "you"]

YEL, RED, GRN, CYN, ORG, PUR = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40), (150, 140, 255)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        return dict(label="THE OLD WARNING", value="DON'T WAKE!", size=130, color=RED, vcolor=RED, sub="“IT COULD GIVE THEM A HEART ATTACK”")
    if s == 3:
        return dict(label="WAKING A SLEEPWALKER", value="NOT HARMFUL", size=120, color=GRN, vcolor=GRN,
                    sub="NO HEART ATTACK · NO BRAIN DAMAGE")
    if s == 4:
        v = int(50 * ease((t - 0.3) / 1.2))
        return dict(label="BRAIN AWAKE", value=f"{v}%", bar=v / 100, color=ORG, sub="PART DEEP SLEEP · PART AWAKE")
    if s == 5:
        return dict(label="EYES", value="OPEN", color=CYN, sub="BUT NOBODY'S HOME")
    if s == 6:
        v = int(100 * ease((t - 0.25) / 0.6))
        return dict(label="CONFUSION", value=f"{v}%", bar=v / 100, color=RED if v > 60 else ORG,
                    vcolor=RED if v > 60 else (255, 255, 255), sub="SUDDEN WAKE-UP · MAY LASH OUT")
    if s == 7:
        v = int(100 * (1 - ease((t - 0.2) / (shot.dur * 0.7))))
        return dict(label="MEMORY OF THE NIGHT", value=f"{v}%", bar=v / 100, color=PUR, sub="MOST REMEMBER NOTHING")
    if s == 8:
        word = "STAIRS"
        if T >= ctx.w("windows", line=7) - 0.05:
            word = "WINDOWS"
        if T >= ctx.w("doors", line=7) - 0.05:
            word = "DOORS"
        if T < ctx.w("stairs", line=7) - 0.05:
            word = "WALKING"
        return dict(label="THE REAL DANGER", value=word, color=RED, vcolor=RED, sub="SLEEPWALKING CAUSES INJURIES")
    if s == 9:
        return dict(label="WHAT EXPERTS ADVISE", value="GUIDE TO BED", size=120, color=GRN, vcolor=GRN,
                    sub="CALM VOICE · GENTLE HANDS · NO SHAKING")
    if s == 10:
        return dict(label="YOUR MOVE", value="WAKE THEM?", size=130, color=YEL, vcolor=YEL, sub="TELL US IN THE COMMENTS")
    return None


def _stamp(d, text, y, age, color, size=130):
    from engine import font, FONT_BIG, W
    pop = 1 + 0.6 * max(0.0, 1 - age / 0.12)
    f = font(FONT_BIG, int(size * pop))
    tw = d.textlength(text, font=f)
    h = size * 0.62 * pop
    d.rounded_rectangle([W / 2 - tw / 2 - 36, y - h, W / 2 + tw / 2 + 36, y + h], 22,
                        fill=(0, 0, 0, 160), outline=color + (255,), width=11)
    d.text((W / 2, y), text, font=f, fill=color + (255,), anchor="mm")


def _tag(d, text, x, y, color, size=34):
    from engine import font, FONT_LAB
    f = font(FONT_LAB, size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x - tw / 2 - 16, y - size * .75, x + tw / 2 + 16, y + size * .75], 12,
                        fill=(0, 0, 0, 170), outline=color + (255,), width=4)
    d.text((x, y), text, font=f, fill=color + (255,), anchor="mm")


def draw(d, k, shot, t, T, ctx):
    from engine import font, FONT_BIG, W
    s = shot.id
    if s == 3:
        tm = ctx.w("myth") - 0.05
        if T >= tm:
            _stamp(d, "MYTH", 1530, T - tm, GRN, 140)
    if s == 4 and t > 0.6:
        x1, y1 = ctx.px(.15, -.215)
        x2, y2 = ctx.px(-.15, -.215)
        _tag(d, "ASLEEP", x1, y1, PUR)
        _tag(d, "AWAKE", x2, y2, ORG)
    if s == 6 and t > 0.25:
        age = t - 0.25
        pop = 1 + 0.5 * max(0.0, 1 - age / 0.15)
        a = int(255 * min(1, age / 0.1))
        for (dx, dy, txt) in ((-250, 700, "?!"), (240, 650, "?"), (300, 860, "!")):
            d.text((W / 2 + dx, dy), txt, font=font(FONT_BIG, int(150 * pop)), fill=YEL + (a,), anchor="mm",
                   stroke_width=8, stroke_fill=(0, 0, 0, a))
    if s == 8 and T >= ctx.w("stairs", line=7) - 0.05:
        _stamp(d, "CAUTION", 1530, T - ctx.w("stairs", line=7) + 0.05, RED, 110)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {"shake": [(ctx.w("attack"), 0.5), (sh[6].start + 0.25, 0.9), (ctx.w("lashing"), 0.5), (ctx.w("stairs"), 0.4)],
            "flash": [(ctx.w("myth"), 0.25), (sh[6].start + 0.25, 0.55)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("shimmer", 0.05), ("boom", 0.0, 0.5, 55),
          ("heart", sh[2].start + 0.05, sh[3].start + 0.3, 0.42),
          ("boom", ctx.w("attack"), 0.6, 50), ("glitch", ctx.w("attack")),
          ("beep", ctx.w("myth"), 1318.5, 0.3), ("shimmer", ctx.w("myth") + 0.05),
          ("heart", sh[3].start + 0.4, sh[4].start, 0.92),
          ("whoosh", sh[4].start + 0.3), ("shimmer", sh[4].start + 0.5),
          ("noarp", sh[5].start, sh[6].start + 0.2), ("subdrop", sh[5].start + 0.05),
          ("boom", sh[6].start + 0.25, 1.0, 45), ("glitch", sh[6].start + 0.27), ("glitch", ctx.w("lashing")),
          ("powerdown", sh[7].start + 0.3),
          ("boom", ctx.w("stairs"), 0.5, 60), ("boom", ctx.w("windows"), 0.4, 66), ("boom", ctx.w("doors"), 0.4, 72),
          ("shimmer", sh[9].start + 0.1),
          ("riser", sh[10].start, 1.0), ("boom", sh[10].start, 0.5, 52)]
    x = sh[8].start + 0.1
    while x < sh[8].end - 0.2:
        ev.append(("beep", x, 880, 0.12)); x += 0.5
    return ev


UPLOAD = {
    "title": "What Happens If You Wake Up a Sleepwalker? 🌙🚶",
    "description": (
        "Everyone's heard you should never wake a sleepwalker. Here's what really happens - and what sleep experts "
        "say you should do instead.\n\n"
        "Simplified for a short video. Not medical advice. The counters are illustrations. If sleepwalking is frequent, "
        "dangerous or new in an adult, talk to a doctor.\n\n"
        "Facts:\n"
        "Most sleep experts agree it is not dangerous for the sleepwalker to be woken; stories about heart attacks or "
        "brain damage are a myth - Sleep Foundation, NBC News, Live Science\n"
        "Woken suddenly, a sleepwalker can be confused and disoriented, and may react unpredictably or even lash out - Sleep Foundation\n"
        "Sleepwalking happens during deep (stage 3 non-REM) sleep: the person is partly awake and partly still in deep sleep - Sleep Foundation, Cleveland Clinic\n"
        "Sleepwalkers' eyes are usually open, often with a blank, glassy stare - MedicineNet, PBS NOVA\n"
        "Most sleepwalkers remember little or nothing afterwards - Cleveland Clinic\n"
        "The bigger risk is the sleepwalking itself (falls, stairs, leaving the house) - Sleep Foundation\n"
        "Recommended: stay calm and gently guide the person back to bed; wake them if they are in danger - Sleep Foundation\n"
        "About 5% of children and 1.5% of adults sleepwalk in a given year - Sleep Foundation / StatPearls (NCBI)\n\n"
        "#whatif #sleepwalking #sleep #brain #science #shorts"
    ),
    "tags": ["what if", "what happens if you wake up a sleepwalker", "sleepwalking", "sleepwalker", "sleep myths",
             "sleep facts", "parasomnia", "brain facts", "science shorts", "what if lab"],
    "pinned": "Have you (or someone you live with) ever sleepwalked? What happened? 🌙👇",
}
