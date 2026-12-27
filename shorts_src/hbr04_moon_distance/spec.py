"""How Big Really #4 - the real distance to the Moon, drawn to scale. Checked: 384,400 km on average = 30.2 Earth widths; up to about 406,000 km at its farthest;
the 7 other planets side by side are about 380,000 km, so they fit then, not at every point of the orbit. 384,400 km at 100 km/h = 160 days. Light 1.28 s. Apollo 11 took about 3 days (76 h)."""
SLUG = "how-big-really-004-moon-distance"
NUM = 4
TITLE = ("HOW FAR IS THE", "MOON REALLY?")
TITLE_SIZE = 132
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="You think the Moon is this close? Wrong. This is the real distance.", shots=[1]),
    dict(text="30 Earths would fit in between.", shots=[2]),
    dict(text="At its farthest, every other planet fits in the gap.", shots=[3]),
    dict(text="By car, you'd drive 160 days without stopping.", shots=[4]),
    dict(text="But light does it in about one second. Watch.", shots=[5]),
]
KEYS = ["moon", "close", "wrong", "real", "30", "earths", "planet", "gap", "car", "160", "days", "light", "one", "second", "watch"]
PUNCH = ["wrong", "30", "planet", "watch"]
CYA, YEL, GRN, WHITE = (110, 225, 255), (255, 212, 0), (198, 255, 61), (255, 255, 255)
INFO = {2: ("EARTH TO MOON", "384,400 KM", "DRAWN TO SCALE", CYA), 3: ("ALL 7 OTHER PLANETS", "THEY FIT!", "WHEN THE MOON IS FARTHEST", YEL),
        4: ("BY CAR, NON-STOP", "160 DAYS", "AT 100 KM/H", GRN), 5: ("AT THE SPEED OF LIGHT", "1.3 SECONDS", "SHOWN IN REAL TIME", CYA)}
TAIL = 0.9


def params(k, shot, ctx):
    word = {1: "wrong", 5: "watch"}.get(shot.id)
    return [ctx.w(word) - shot.start if word else 0], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO:
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=126)


def fx(ctx):
    return {"shake": [(ctx.w("wrong"), .8)], "flash": [(ctx.w("wrong"), .15), (ctx.w("watch"), .2)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    pl = [("beep", sh[3].start + .25 + .17 * i) for i in range(7)]
    return [("whoosh", ctx.w("wrong")), ("subdrop", ctx.w("wrong")), ("boom", ctx.w("30"), .8, 46)] + pl[:0] + [("boom", ctx.w("planet"), .8, 44), ("whoosh", sh[4].start),
            ("whoosh", ctx.w("watch")), ("shimmer", ctx.w("watch") + 1.28)]


UPLOAD = {
    "title": "How Far Is the Moon REALLY? 🌕😳",
    "description": ("Almost every picture shows the Moon far too close. Here is the real distance, drawn to scale.\n\n"
                    "The Moon is 384,400 km away on average, about 30 Earths. The other 7 planets fit side by side in the gap when the Moon is near its farthest point.\n\n"
                    "Simulated pictures, drawn to scale. Drive time at 100 km/h without stops.\n\n"
                    "#moon #space #earth #planets #shorts"),
    "tags": ["moon", "how far is the moon", "moon distance", "earth and moon to scale", "all planets fit between earth and moon", "space facts", "speed of light", "size comparison"],
    "pinned": "Did you think the Moon was closer? 👇",
}
