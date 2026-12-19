"""Day 5 - What If Friction Disappeared for 5 Seconds?  (What If Lab, sim 005)"""

SLUG = "what-if-lab-005-what-if-friction-disappeared-for-5-seconds"
NUM = 5
TITLE = ("WHAT IF FRICTION", "DISAPPEARED FOR 5 SECONDS?")
TITLE_SIZE = 82
HUD = "FRICTION SWITCHED OFF"
MOOD = "tense"
LOOP_TITLE = True

LINES = [
    dict(text="What if friction disappeared for 5 seconds?", shots=[1]),
    dict(text="Second 1: anyone walking slips and falls. You need friction to push off the ground.", shots=[2]),
    dict(text="Second 2: every moving car just keeps sliding. No brakes. No steering.", shots=[3]),
    dict(text="Second 3: nails and screws can slide right out of the wood.", shots=[4]),
    dict(text="Second 4: knots slip apart, and your clothes start to unravel. Threads are held together by friction.", shots=[5]),
    dict(text="Second 5: friction comes back, and everything screeches to a stop.", shots=[6]),
    dict(text="Friction is quietly holding your whole world together.", shots=[7]),
]
KEYS = ["friction", "5", "1", "2", "3", "4", "slips", "falls", "sliding", "brakes", "steering", "nails", "screws",
        "knots", "unravel", "threads", "back", "stop", "together"]
PUNCH = ["falls", "sliding", "nails", "unravel", "stop", "together"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)
SUBS = {2: "YOU CAN'T PUSH OFF THE GROUND", 3: "BRAKES & STEERING: USELESS", 4: "NAILS ONLY HOLD BY FRICTION",
        5: "THREADS SLIP APART", 6: "FRICTION: BACK ON"}


def hud(k, shot, t, T, ctx):
    s = shot.id
    if 2 <= s <= 6:
        u = min(max(t / max(shot.dur, 1e-3), 0), 1)
        sec = (s - 2) + u
        if s == 6:
            sec = min(5.0, 4 + t / 0.6)
            on = sec >= 5.0
            return dict(label="FRICTION: 100%" if on else "FRICTION: 0%", value=f"00:{sec:05.2f}", bar=1.0 if on else 0.0,
                        color=GRN if on else RED, vcolor=GRN if on else RED, sub=SUBS[s] if on else "")
        return dict(label="FRICTION: 0%", value=f"00:{sec:05.2f}", bar=0.0, color=RED, sub=SUBS[s])
    if s == 7:
        return dict(label="FRICTION", value="100%", bar=1.0, color=GRN, vcolor=GRN, sub="HOLDING EVERYTHING TOGETHER")
    return None


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[2].start + 1.15, 0.7), (sh[6].start + 0.6, 0.9), (sh[4].start + 1.2, 0.5)],
        "flash": [(sh[6].start + 0.6, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    ev = [("boom", 0.0, 0.6, 52), ("glitch", ctx.w("disappeared")), ("powerdown", ctx.w("disappeared") + 0.1)]
    for sid in (2, 3, 4, 5):
        ev.append(("beep", sh[sid].start + 0.02, 1046.5, 0.22))
    ev += [("whoosh", sh[2].start + 0.6), ("boom", sh[2].start + 1.15, 0.7, 60),
           ("whoosh", sh[3].start + 0.3), ("riser", sh[4].start, 1.0),
           ("boom", sh[4].start + 1.2, 0.5, 70), ("splat", sh[4].start + 1.25),
           ("shimmer", sh[5].start + 0.2),
           ("beep", sh[6].start + 0.6, 1568, 0.35), ("boom", sh[6].start + 0.6, 0.9, 46),
           ("ticks", sh[2].start, sh[6].start + 0.6, 10, 10, 0.05)]
    return ev


UPLOAD = {
    "title": "What If Friction Disappeared for 5 Seconds? 😱",
    "description": (
        "Friction is the force nobody thinks about - until it's gone. Here's what 5 seconds without it would do.\n\n"
        "A simplified thought experiment. The counters are illustrations.\n\n"
        "Facts:\n"
        "Walking works because friction lets your shoe push back against the ground\n"
        "Car tyres grip the road by friction - it's what makes braking and steering possible\n"
        "Nails hold in wood mostly by friction, and screws stay in because friction stops them turning back out\n"
        "Knots and spun threads are held together by friction between the fibres\n\n"
        "#whatif #physics #science #friction #shorts"
    ),
    "tags": ["what if", "what if friction disappeared", "friction disappeared for 5 seconds", "what if friction disappeared for 5 seconds",
             "physics", "science shorts", "friction", "what if lab"],
    "pinned": "Which second would get YOU first? 1, 2, 3, 4 or 5? 👇",
}
