"""Day 6 - What Happens If You Swallow Chewing Gum?  (What If Lab, sim 006)"""

SLUG = "what-if-lab-006-what-happens-if-you-swallow-chewing-gum"
NUM = 6
TITLE = ("WHAT HAPPENS IF YOU", "SWALLOW CHEWING GUM?")
TITLE_SIZE = 96
HUD = "SWALLOWED GUM TRACKER"
MOOD = "mystery"
LOOP_TITLE = True

LINES = [
    dict(text="What happens if you swallow chewing gum?", shots=[1]),
    dict(text="You've heard it stays in your stomach for 7 years. That's a myth.", shots=[2]),
    dict(text="It's true your stomach can't digest gum base. It's made of rubbery stuff.", shots=[3]),
    dict(text="But your gut doesn't care. It just keeps squeezing it along,", shots=[4]),
    dict(text="through about 6 meters of small intestine,", shots=[5]),
    dict(text="and out the other end, usually in just a few days.", shots=[6]),
    dict(text="Swallowing lots of gum at once can, rarely, cause a blockage, mostly in kids.", shots=[7]),
    dict(text="So... how many have you swallowed?", shots=[8]),
]
KEYS = ["swallow", "gum", "7", "years", "myth", "digest", "rubbery", "squeezing", "6", "meters", "out", "few",
        "days", "blockage", "kids", "swallowed"]
PUNCH = ["myth", "rubbery", "squeezing", "out", "blockage", "swallowed"]

YEL, RED, GRN, CYN, ORG, PNK = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40), (255, 120, 200)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        myth = T >= ctx.w("myth") - 0.1
        return dict(label="THE STORY YOU HEARD", value="7 YEARS", color=RED if myth else YEL, vcolor=RED if myth else (255, 255, 255),
                    sub="STUCK IN YOUR STOMACH?")
    if s == 3:
        return dict(label="DIGESTED", value="0%", bar=0.0, color=RED, sub="GUM BASE: RUBBERY POLYMERS")
    if s in (4, 5, 6):
        # distance travelled through the gut in meters: stomach ~0.4, small intestine +6, colon +1.5
        a, b = {4: (0.4, 1.2), 5: (1.2, 6.6), 6: (6.6, 8.0)}[s]
        m = a + (b - a) * (ease(u) if s != 5 else u)
        place = {4: "LEAVING THE STOMACH", 5: "SMALL INTESTINE", 6: "LARGE INTESTINE" if u < 0.8 else "THE EXIT"}[s]
        return dict(label="DISTANCE TRAVELED", value=f"{m:.1f} M", bar=m / 8.0, color=PNK, sub=place)
    if s == 7:
        return dict(label="WARNING", value="BLOCKAGE", size=125, color=RED, vcolor=RED, sub="RARE - SWALLOWING A LOT AT ONCE")
    if s == 8:
        return dict(label="TIME INSIDE YOU", value="A FEW DAYS", size=120, color=GRN, vcolor=GRN, sub="NOT 7 YEARS")
    return None


def draw(d, k, shot, t, T, ctx):
    from engine import font, FONT_BIG, W
    if shot.id == 2 and T >= ctx.w("myth") - 0.1:
        age = T - ctx.w("myth") + 0.1
        pop = 1 + 0.6 * max(0.0, 1 - age / 0.12)
        f = font(FONT_BIG, int(150 * pop))
        y = 880
        tw = d.textlength("MYTH", font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 40, y - 95 * pop, W / 2 + tw / 2 + 40, y + 95 * pop], 22,
                            fill=(0, 0, 0, 150), outline=RED + (255,), width=12)
        d.text((W / 2, y), "MYTH", font=f, fill=RED + (255,), anchor="mm")


def fx(ctx):
    return {"shake": [(ctx.w("myth"), 0.7), (ctx.w("blockage"), 0.6)],
            "flash": [(ctx.w("myth"), 0.25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("gulp", 0.15), ("boom", 0.0, 0.5, 55),
          ("ticks", sh[2].start + 0.2, ctx.w("myth") - 0.1, 4, 16, 0.06),
          ("boom", ctx.w("myth"), 0.9, 48), ("glitch", ctx.w("myth")),
          ("shimmer", sh[3].start + 0.2), ("whoosh", sh[4].start + 0.3), ("whoosh", sh[5].start + 0.2),
          ("riser", sh[6].start + 1.0, 1.0), ("splat", sh[6].start + 1.05)]
    x = sh[7].start + 0.1
    while x < sh[7].end - 0.2:
        ev.append(("beep", x, 880, 0.16)); x += 0.5
    ev += [("subdrop", ctx.w("blockage")), ("noarp", sh[7].start, sh[7].end), ("gulp", sh[8].start + 0.3)]
    return ev


UPLOAD = {
    "title": "What Happens If You Swallow Chewing Gum? 🤔",
    "description": (
        "Does swallowed gum really stay in your stomach for 7 years? We tracked its trip through your body.\n\n"
        "Simplified for a short video. Not medical advice.\n\n"
        "Facts:\n"
        "The 7-year story is a myth. Your body can't digest gum base, but it moves through your gut "
        "and leaves in your stool, usually within a few days - Mayo Clinic, Cleveland Clinic\n"
        "Swallowing large amounts at once, especially with other things like coins, can rarely cause a blockage, mostly in children - Mayo Clinic\n"
        "The small intestine is about 6 meters (20 feet) long\n\n"
        "#whatif #body #science #myth #shorts"
    ),
    "tags": ["what if", "what happens if you swallow gum", "swallowing gum", "does gum stay in your stomach for 7 years",
             "chewing gum myth", "digestive system", "body facts", "science shorts", "what if lab"],
    "pinned": "Be honest: how many pieces have you swallowed? 😅👇",
}
