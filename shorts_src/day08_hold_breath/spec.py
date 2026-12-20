"""Day 8 - What Happens If You Hold Your Breath Too Long?  (What If Lab, sim 008)"""

SLUG = "what-if-lab-008-what-happens-if-you-hold-your-breath-too-long"
NUM = 8
TITLE = ("WHAT IF YOU HOLD YOUR", "BREATH TOO LONG?")
TITLE_SIZE = 92
HUD = "BREATH HOLD"
MOOD = "tense"
LOOP_TITLE = True

LINES = [
    dict(text="What happens if you hold your breath too long? Your body will fight you, and win.", shots=[1]),
    dict(text="At first, you're fine. Your blood is full of oxygen.", shots=[2]),
    dict(text="Then carbon dioxide builds up. That's what triggers the urge to breathe.", shots=[3]),
    dict(text="Your diaphragm starts jerking, trying to force a breath.", shots=[4]),
    dict(text="Keep going, and you black out.", shots=[5]),
    dict(text="Then your body takes over and breathes for you.", shots=[6]),
    dict(text="But underwater, that blackout means drowning. Never try this in water.", shots=[7]),
    dict(text="Trained freedivers can hold it for over 11 minutes.", shots=[8]),
    dict(text="How long can you hold yours?", shots=[9]),
]
KEYS = ["breath", "fine", "oxygen", "carbon", "dioxide", "urge", "diaphragm", "jerking", "black", "out", "body",
        "breathes", "underwater", "drowning", "never", "water", "freedivers", "11", "minutes", "yours"]
PUNCH = ["oxygen", "dioxide", "urge", "jerking", "black", "drowning", "never", "11", "yours"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)

# breath-hold clock per shot (seconds, start -> end). Illustration only: real times vary a lot by person.
CLOCK = {2: (0, 30), 3: (30, 65), 4: (65, 95), 5: (95, 120)}
# CO2 level (0..1) per shot, start -> end
CO2 = {2: (0.08, 0.2), 3: (0.2, 0.75), 4: (0.75, 0.95), 5: (0.95, 1.0)}


def mmss(s):
    s = int(s)
    return f"{s // 60:02d}:{s % 60:02d}"


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    subs = {2: "OXYGEN: PLENTY", 3: "CO2 BUILDING UP", 4: "DIAPHRAGM SPASMS", 5: "OXYGEN TOO LOW"}
    if s in CLOCK:
        a, b = CLOCK[s]
        c0, c1 = CO2[s]
        c = c0 + (c1 - c0) * u
        col = GRN if c < .4 else YEL if c < .8 else RED
        return dict(label="BREATH HELD", value=mmss(a + (b - a) * u), bar=c, color=col, vcolor=(255, 255, 255),
                    sub=f"{subs[s]}  ·  CO2 {int(c * 100)}%")
    if s == 6:
        b = min(1, t / max(shot.dur * 0.8, .1))
        return dict(label="AUTOMATIC BREATHING", value="ON", size=150, bar=b, color=GRN, vcolor=GRN,
                    sub="YOUR BRAIN TAKES OVER")
    if s == 7:
        return dict(label="UNDERWATER", value="DANGER", size=140, bar=1.0, color=RED, vcolor=RED,
                    sub="BLACKOUT = DROWNING")
    if s == 8:
        sec = min(1, t / max(shot.dur * 0.75, .1)) * 660
        v = mmss(sec) + ("+" if sec >= 660 else "")
        return dict(label="FREEDIVER RECORD", value=v, bar=sec / 660, color=CYN, vcolor=(255, 255, 255),
                    sub="AFTER YEARS OF TRAINING")
    if s == 9:
        return dict(label="YOUR RECORD?", value="??:??", size=150, color=YEL, vcolor=YEL, sub="TELL US IN THE COMMENTS")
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


def draw(d, k, shot, t, T, ctx):
    from engine import font, FONT_BIG, W, H
    s = shot.id
    if s == 3 and T >= ctx.w("urge") - 0.05:
        _stamp(d, "THE URGE = CO2", 1530, T - ctx.w("urge") + 0.05, ORG, 104)
    if s == 5:
        tb = ctx.w("black") - 0.05
        if T >= tb:
            a = int(255 * min(1, (T - tb) / 0.25))
            if int((T - tb) * 4) % 2 == 0 or T - tb > 0.8:
                d.text((W / 2, H / 2 - 40), "BLACKOUT", font=font(FONT_BIG, 150), fill=(255, 72, 64, a), anchor="mm",
                       stroke_width=6, stroke_fill=(0, 0, 0, a))
    if s == 7 and T >= ctx.w("never") - 0.05:
        age = T - ctx.w("never") + 0.05
        pop = 1 + 0.5 * max(0.0, 1 - age / 0.12)
        cx, cy, r = W / 2, 760, 120 * pop
        d.polygon([(cx, cy - r), (cx + r * 1.1, cy + r * 0.8), (cx - r * 1.1, cy + r * 0.8)],
                  fill=(255, 212, 0, 240), outline=(0, 0, 0, 255), width=8)
        d.text((cx, cy + 12 * pop), "!", font=font(FONT_BIG, int(150 * pop)), fill=(0, 0, 0, 255), anchor="mm")
        _stamp(d, "NEVER IN WATER", 1530, age, RED, 104)


def fx(ctx):
    sh = ctx.shots
    s4 = [x for x in sh if x.id == 4][0]
    shakes = [(ctx.w("dioxide"), 0.4), (ctx.w("urge"), 0.6), (ctx.w("drowning"), 0.9), (ctx.w("never"), 0.6)]
    # one jolt on every diaphragm spasm (the shader peaks at sin(7t) = 1)
    import math
    x = s4.start + (math.pi / 2) / 7
    while x < s4.end:
        shakes.append((x, 0.45)); x += 2 * math.pi / 7
    return {"shake": shakes,
            "flash": [(ctx.w("black"), 0.35), ([x for x in sh if x.id == 6][0].start, 0.4)]}


def sound(ctx):
    import math
    sh = {s.id: s for s in ctx.shots}
    ev = [("breath", 0.05), ("boom", 0.0, 0.6, 50),
          ("heart", sh[2].start + 0.1, sh[3].start, 0.85),
          ("heart", sh[3].start, sh[4].start, 0.62),
          ("heart", sh[4].start, sh[5].start, 0.45),
          ("ticks", sh[3].start + 0.1, sh[5].end - 0.1, 5, 16, 0.05),
          ("boom", ctx.w("urge"), 0.8, 48), ("glitch", ctx.w("urge"))]
    x = sh[4].start + (math.pi / 2) / 7
    while x < sh[4].end:
        ev.append(("boom", x, 0.35, 70)); x += 2 * math.pi / 7
    tb = ctx.w("black")
    ev += [("powerdown", tb - 0.1), ("silence", tb + 0.1, sh[6].start),
           ("breath", sh[6].start + 0.05), ("shimmer", sh[6].start + 0.1),
           ("subdrop", sh[7].start), ("boom", ctx.w("drowning"), 0.9, 45), ("noarp", sh[7].start, sh[7].end)]
    x = sh[7].start + 0.1
    while x < sh[7].end - 0.2:
        ev.append(("beep", x, 880, 0.16)); x += 0.5
    ev += [("whoosh", sh[8].start + 0.2), ("riser", sh[9].start, 1.2), ("boom", sh[9].start, 0.6, 52)]
    return ev


UPLOAD = {
    "title": "What Happens If You Hold Your Breath Too Long? 😮‍💨",
    "description": (
        "Why does holding your breath get so hard so fast? It's not what you think - and the ending is why you should "
        "never try this in water.\n\n"
        "⚠️ SAFETY: Never practice breath-holding in or near water, and never hyperventilate before going under. "
        "Passing out underwater (shallow water blackout) can happen with no warning and is often deadly.\n\n"
        "Simplified for a short video. Not medical advice. The timer is an illustration - real times vary a lot.\n\n"
        "Facts:\n"
        "The urge to breathe is triggered mainly by carbon dioxide building up in your blood, not by running out of oxygen\n"
        "As the hold goes on, the diaphragm starts involuntary contractions (spasms)\n"
        "If you pass out on land, your brain restarts breathing automatically\n"
        "Underwater, a blackout can lead to drowning (shallow water blackout) - Red Cross, CDC\n"
        "Static apnea records are over 11 minutes: 11:35 (Stéphane Mifsud, AIDA, 2009) and 11:54 "
        "(Branko Petrović, Guinness World Records, 2014)\n\n"
        "#whatif #body #science #breath #shorts"
    ),
    "tags": ["what if", "what happens if you hold your breath too long", "holding your breath", "breath hold",
             "carbon dioxide", "shallow water blackout", "freediving", "body facts", "science shorts", "what if lab"],
    "pinned": "Be honest: how long can YOU hold your breath? ⏱️👇 (on land only!)",
}
