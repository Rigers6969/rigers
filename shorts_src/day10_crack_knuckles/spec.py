"""Day 10 - What Happens If You Crack Your Knuckles Every Day?  (What If Lab, sim 010)"""

SLUG = "what-if-lab-010-what-happens-if-you-crack-your-knuckles-every-day"
NUM = 10
TITLE = ("WHAT IF YOU CRACK YOUR", "KNUCKLES EVERY DAY?")
TITLE_SIZE = 90
HUD = "KNUCKLE CRACKING"
MOOD = "mystery"
LOOP_TITLE = True

LINES = [
    dict(text="What happens if you crack your knuckles every day? One doctor spent 60 years finding out.", shots=[1]),
    dict(text="That pop isn't bone. It's a gas bubble forming in your joint fluid.", shots=[2]),
    dict(text="In 2015, scientists filmed it happening inside an MRI.", shots=[3]),
    dict(text="Then the joint needs about 20 minutes before it can pop again.", shots=[4]),
    dict(text="But does it cause arthritis? One doctor tested it on himself.", shots=[5]),
    dict(text="For about 60 years, he cracked only his left hand.", shots=[6]),
    dict(text="Result: no arthritis in either hand.", shots=[7]),
    dict(text="Bigger studies found no link to arthritis either.", shots=[8]),
    dict(text="But if it hurts or swells, see a doctor.", shots=[9]),
    dict(text="So... did you just crack yours?", shots=[10]),
]
KEYS = ["knuckles", "pop", "bone", "gas", "bubble", "fluid", "2015", "mri", "20", "minutes", "again", "arthritis",
        "himself", "60", "years", "left", "either", "no", "link", "hurts", "swells", "doctor", "yours"]
PUNCH = ["pop", "bubble", "mri", "20", "arthritis", "left", "either", "link", "doctor", "yours"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
WHITE = (255, 255, 255)


def mmss(s):
    s = max(0, int(s))
    return f"{s // 60:02d}:{s % 60:02d}"


def params(k, shot, ctx):
    if shot.id == 2:
        return [ctx.w("gas") - shot.start + 0.05], []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        tp = ctx.w("gas") - shot.start + 0.05
        if t < tp:
            return dict(label="JOINT PULLED APART", value="PRESSURE ↓", size=120, bar=1 - t / max(tp, .1), color=CYN,
                        sub="IN THE FLUID INSIDE THE JOINT")
        return dict(label="JOINT FLUID", value="POP!", size=150, bar=0.0, color=YEL, vcolor=YEL, sub="A GAS BUBBLE FORMS")
    if s == 3:
        return dict(label="REAL-TIME MRI · 2015", value="FILMED", size=130, color=CYN, sub="THE CAVITY APPEARS IN THE FLUID")
    if s == 4:
        m = 20 * 60 * min(1, t / max(shot.dur * 0.85, .1))
        done = m >= 1200
        return dict(label="UNTIL IT CAN POP AGAIN", value=mmss(m), bar=m / 1200, color=GRN if done else YEL,
                    vcolor=GRN if done else WHITE, sub="ABOUT 20 MINUTES")
    if s == 5:
        return dict(label="DOES IT CAUSE ARTHRITIS?", value="TEST", size=140, color=YEL, sub="ONE DOCTOR · HIS OWN HANDS")
    if s == 6:
        y = 60 * min(1, t / max(shot.dur * 0.85, .1))
        return dict(label="LEFT HAND CRACKED FOR", value=f"{int(y)} YRS", bar=y / 60, color=ORG,
                    sub="RIGHT HAND: NEVER")
    if s == 7:
        return dict(label="ARTHRITIS", value="NONE", size=150, color=GRN, vcolor=GRN, sub="LEFT = RIGHT")
    if s == 8:
        return dict(label="LINK TO ARTHRITIS", value="NOT FOUND", size=125, color=GRN, vcolor=GRN,
                    sub="LARGER STUDIES · HAND X-RAYS")
    if s == 9:
        return dict(label="PAIN OR SWELLING?", value="SEE A DOCTOR", size=105, color=RED, vcolor=YEL,
                    sub="NOT MEDICAL ADVICE")
    if s == 10:
        return dict(label="YOUR KNUCKLES TODAY", value="POP?", size=150, color=YEL, vcolor=YEL, sub="TELL US IN THE COMMENTS")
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


def _label(d, ctx, x, y, text, color, size=54):
    from engine import font, FONT_BIG
    px, py = ctx.px(x, y)
    d.text((px, py), text, font=font(FONT_BIG, size), fill=color + (255,), anchor="mm", stroke_width=5,
           stroke_fill=(0, 0, 0, 255))


def draw(d, k, shot, t, T, ctx):
    s = shot.id
    if s in (5, 6, 7):
        lc = GRN if s == 7 else ORG if s == 6 else CYN
        rc = GRN if s == 7 else CYN
        _label(d, ctx, -0.125, -0.24, "LEFT", lc)
        _label(d, ctx, 0.125, -0.24, "RIGHT", rc)
        if s == 6:
            _label(d, ctx, -0.125, 0.115, "CRACKED", ORG, 44)
            _label(d, ctx, 0.125, 0.115, "NEVER", CYN, 44)
    if s in (2, 4):
        _label(d, ctx, 0.2, -0.16, "BONE", (235, 220, 190), 58)
        _label(d, ctx, 0.2, 0.04, "BONE", (235, 220, 190), 58)
        _label(d, ctx, -0.2, -0.09, "FLUID", CYN, 58)
        if s == 4 or T >= ctx.w("gas") + 0.05:
            _label(d, ctx, -0.2, 0.0, "GAS", YEL, 58)
    if s == 2 and T >= ctx.w("gas") + 0.05:
        _stamp(d, "NOT BONE: GAS", 1530, T - ctx.w("gas") - 0.05, YEL, 104)
    if s == 7 and T >= ctx.w("either") - 0.05:
        _stamp(d, "IG NOBEL PRIZE 2009", 1530, T - ctx.w("either") + 0.05, YEL, 92)
    if s == 9 and T >= ctx.w("doctor") - 0.05:
        _stamp(d, "SEE A DOCTOR", 1530, T - ctx.w("doctor") + 0.05, RED, 104)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    tp = ctx.w("gas") + 0.05
    return {"shake": [(tp, 0.8), (ctx.w("arthritis"), 0.4), (ctx.w("either"), 0.4), (ctx.w("doctor"), 0.5)],
            "flash": [(tp, 0.35), (sh[7].start, 0.25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    tp = ctx.w("gas") + 0.05
    ev = [("boom", 0.0, 0.6, 52), ("splat", 0.25), ("glitch", 0.3),
          ("riser", tp, 0.9), ("boom", tp, 0.9, 70), ("splat", tp), ("shimmer", tp + 0.1),
          ("beep", sh[3].start + 0.1, 1318.5, 0.25), ("whoosh", sh[3].start + 0.3),
          ("ticks", sh[4].start, sh[5].start, 6, 20, 0.05), ("beep", sh[5].start - 0.15, 1568, 0.3),
          ("boom", ctx.w("arthritis"), 0.6, 48)]
    x = sh[6].start + 0.2
    while x < sh[7].start - 0.1:
        ev.append(("splat", x)); x += 0.55
    ev += [("shimmer", sh[7].start + 0.05), ("boom", sh[7].start, 0.5, 50), ("whoosh", sh[8].start + 0.2),
           ("beep", ctx.w("doctor"), 880, 0.3), ("riser", sh[10].start, 1.0), ("splat", sh[10].end - 0.6)]
    return ev


UPLOAD = {
    "title": "What Happens If You Crack Your Knuckles Every Day? 🤚",
    "description": (
        "That pop isn't your bones grinding - and one doctor spent about 60 years testing whether it causes arthritis.\n\n"
        "Simplified for a short video. Not medical advice. The counters are illustrations.\n\n"
        "Facts:\n"
        "The crack comes from a gas-filled cavity forming in the fluid inside the joint (synovial fluid) when the joint "
        "surfaces are pulled apart - filmed with real-time MRI by Kawchuk et al., University of Alberta, PLOS ONE (2015)\n"
        "A joint usually can't be cracked again right away; it often takes around 20 minutes\n"
        "Dr Donald Unger cracked the knuckles of his left hand, but not his right, for about 60 years and found no arthritis "
        "in either hand (Arthritis & Rheumatism, 1998). He won the 2009 Ig Nobel Prize in Medicine\n"
        "Larger studies (e.g. 300 patients in 1990, hand X-rays of 215 people in 2011) found no link between knuckle "
        "cracking and hand arthritis. One older study did report more hand swelling and weaker grip in habitual crackers; "
        "newer studies have not confirmed it\n"
        "If cracking hurts, or a joint is swollen or stiff, see a doctor - Harvard Health, Arthritis UK\n\n"
        "#whatif #body #science #knuckles #shorts"
    ),
    "tags": ["what if", "what happens if you crack your knuckles every day", "cracking knuckles", "knuckle cracking",
             "does cracking knuckles cause arthritis", "arthritis", "body facts", "science shorts", "what if lab"],
    "pinned": "Be honest: did you just crack your knuckles while watching this? 🤚👇",
}
