"""How Big Really #7 - Everest against bigger things. Checked: Everest 8,849 m above the sea. Airliners cruise at about 11 km. Mauna Kea 4,207 m above the sea, about 10.2 km from its base
on the ocean floor. Olympus Mons on Mars about 21.9 km = 2.5 Everests. Everest rises by a few millimetres a year."""
SLUG = "how-big-really-007-everest"
NUM = 7
OPENING_TEMPLATE = "mountain-panorama"
TITLE = ("HOW TALL IS", "EVEREST REALLY?")
TITLE_SIZE = 126
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="You think Everest is the biggest mountain? Wait for it.", shots=[1]),
    dict(text="Planes fly only 2 kilometers above the top.", shots=[2]),
    dict(text="But this volcano in Hawaii is taller. The ocean is hiding most of it!", shots=[3]),
    dict(text="And Mars? Its volcano is two and a half Everests tall.", shots=[4]),
    dict(text="But don't laugh at Everest. It's still growing.", shots=[5]),
]
KEYS = ["everest", "biggest", "mountain", "wait", "planes", "2", "top", "volcano", "hawaii", "taller", "ocean", "hiding", "mars", "half", "everests", "still", "growing"]
PUNCH = ["wait", "planes", "hiding", "mars", "growing"]
CYA, YEL, GRN, ORA, WHITE = (110, 225, 255), (255, 212, 0), (198, 255, 61), (255, 150, 60), (255, 255, 255)
INFO = {2: ("EVEREST", "8,849 M", "PLANES: ABOUT 11,000 M", CYA), 3: ("MAUNA KEA, HAWAII", "10,200 M", "FROM THE OCEAN FLOOR", ORA),
        4: ("OLYMPUS MONS, MARS", "21,900 M", "THE LITTLE ONE IS EVEREST", ORA), 5: ("EVERY YEAR", "A FEW MM", "SUBSCRIBE, WE GROW TOO", GRN)}
TAIL = 0.9


def params(k, shot, ctx):
    return [max(ctx.w("hiding") - shot.start, .6) if shot.id == 3 else 0], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id == 3 and T < ctx.w("taller") - .2) or (shot.id == 4 and t < .9) or (shot.id == 5 and T < ctx.w("still")):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=126)


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {"shake": [(ctx.w("hiding"), .8), (sh[4].start + .9, 1.0)], "flash": [(sh[4].start + .9, .15)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", .05), ("subdrop", ctx.w("wait")), ("whoosh", ctx.w("planes")), ("whoosh", ctx.w("above")), ("riser", ctx.w("hiding"), .6), ("boom", ctx.w("hiding"), .9, 44),
            ("whoosh", sh[4].start + .2), ("boom", sh[4].start + 1.0, 1.0, 40), ("shimmer", ctx.w("growing"))]


UPLOAD = {
    "title": "How Tall Is Everest REALLY? 🏔️😳",
    "description": ("Everest is the highest place on Earth, but not the tallest mountain from bottom to top. And on Mars there is one two and a half times as tall.\n\n"
                    "Mauna Kea in Hawaii rises about 10,200 m from the ocean floor. Olympus Mons is about 21,900 m tall. Heights are to scale in each picture; widths are not.\n\n"
                    "#everest #mountains #mars #geography #shorts"),
    "tags": ["mount everest", "how tall is everest", "tallest mountain", "mauna kea", "olympus mons", "everest vs mars", "mountain size comparison", "size comparison", "geography facts"],
    "pinned": "Did you know about the one in Hawaii? 👇",
}
