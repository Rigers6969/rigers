"""Day 16 - a viewer asked 'What about 3 days?' under the 24-hours Short. (What If Lab, sim 016)
'What happens if you don't sleep for 3 days' was used by 25+ channels this month, so this one is seen from inside the bedroom."""

SLUG = "what-if-lab-016-your-room-after-3-days-awake"
NUM = 16
TITLE = ("YOUR ROOM AFTER", "3 DAYS AWAKE")
TITLE_SIZE = 110
HUD = "3 DAYS WITHOUT SLEEP"
MOOD = "tense"
LOOP_TITLE = True

LINES = [
    dict(text="Stay awake for 3 days, and this coat might look back at you.", shots=[1]),
    dict(text="Day one: your reactions are as slow as a drunk person's.", shots=[2]),
    dict(text="Day two: your brain starts stealing sleep. Blackouts, seconds long.", shots=[3]),
    dict(text="Walls can seem to move. Time feels wrong.", shots=[4]),
    dict(text="Day three: some people see someone who isn't there.", shots=[5]),
    dict(text="The cure? Sleep. It was only ever a coat.", shots=[6]),
]
KEYS = ["3", "coat", "look", "one", "two", "three", "drunk", "stealing", "blackouts", "move", "time", "wrong", "someone", "sleep"]
PUNCH = ["look", "drunk", "blackouts", "move", "someone", "coat"]

YEL, RED, GRN = (255, 212, 0), (255, 72, 64), (90, 235, 130)
CLOCK = {2: (17, 24), 3: (30, 44), 4: (44, 56), 5: (60, 72)}


def clock(h):
    s = int(h * 3600)
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def params(k, shot, ctx):
    if shot.id == 1:
        return [ctx.w("look") - shot.start, 0, 0, 0], []
    if shot.id == 3:
        b = ctx.w("blackouts") - shot.start
        s = ctx.w("seconds") - shot.start
        return [b, b + 0.45, s + 0.05, s + 0.4], []
    if shot.id == 5:
        return [ctx.w("someone") - shot.start, 0, 0, 0], []
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    subs = {2: "SLOW REACTIONS", 3: "MICROSLEEPS", 4: "THE ROOM SEEMS TO MOVE", 5: "SEEING THINGS"}
    if s in CLOCK:
        a, b = CLOCK[s]
        h = a + (b - a) * u
        return dict(label="HOURS AWAKE", value=clock(h), bar=max(0.04, 1 - h / 74), color=GRN if h < 24 else YEL if h < 48 else RED,
                    sub=subs[s], vcolor=RED if s == 5 else (255, 255, 255))
    if s == 6:
        return dict(label="AFTER REAL SLEEP", value="JUST A COAT", size=120, bar=min(1, 0.1 + u), color=GRN, vcolor=GRN, sub="GOODNIGHT")
    return None


def fx(ctx):
    return {"shake": [(ctx.w("look"), 0.6), (ctx.w("someone"), 0.9)], "flash": [(ctx.shots[5].start, 0.3)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("boom", 0.0, 0.6, 50), ("heart", 0.15, sh[6].start, 0.8), ("subdrop", ctx.w("look"))]
    for sid in (2, 3, 4):
        ev.append(("ticks", sh[sid].start + 0.05, sh[sid].end - 0.05, 8, 8, 0.05))
    p = sh[3].P
    for a, b in ((p[0], p[1]), (p[2], p[3])):
        ev += [("glitch", sh[3].start + a), ("silence", sh[3].start + a, sh[3].start + b)]
    ev += [("subdrop", sh[5].start), ("boom", ctx.w("someone"), 0.8, 45), ("shimmer", sh[6].start)]
    return ev


UPLOAD = {
    "title": "Your Room After 3 Days Without Sleep 😳🚪",
    "description": (
        "A viewer asked: what about 3 days? Here is what your own bedroom could start to look like.\n\n"
        "Simplified for a short video. Not medical advice, and please don't try it. The room is an illustration; people react differently.\n\n"
        "Facts:\n"
        "24 hours awake slows you down about as much as a blood alcohol level of 0.10% - CDC / NIOSH\n"
        "Microsleeps are lapses of a few seconds that you can't control\n"
        "Distorted vision and a wrong sense of time can start after 24-48 hours, and complex hallucinations after 48-90 hours "
        "- Waters et al. 2018, a review of 21 mostly older studies\n\n"
        "#whatif #sleep #brain #science #shorts"
    ),
    "tags": ["what if", "3 days without sleep", "sleep deprivation", "hallucinations", "microsleep", "brain facts", "what if lab"],
    "pinned": "A viewer asked for this one. What should we test next? 👇",
}
