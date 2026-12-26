"""How Big Really #3 - Megalodon. Checked: great white about 5 m; Megalodon up to about 24 m (2025 estimate, older ones 15-20 m); teeth up to about 18 cm;
blue whale up to about 30 m, the largest animal known, alive today. All animals are drawn to one scale inside each scene."""
SLUG = "how-big-really-003-megalodon"
NUM = 3
TITLE = ("HOW BIG WAS", "MEGALODON REALLY")
TITLE_SIZE = 118
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text="This is you, next to a great white shark.", shots=[1]),
    dict(text="Now meet Megalodon. Up to 24 meters. That's two school buses.", shots=[2]),
    dict(text="One tooth was as big as your hand.", shots=[3]),
    dict(text="But it's still not the biggest. The blue whale is 30 meters.", shots=[4]),
    dict(text="And that one is swimming in the ocean right now.", shots=[5]),
]
KEYS = ["you", "great", "white", "megalodon", "24", "buses", "tooth", "hand", "biggest", "blue", "whale", "30", "now"]
PUNCH = ["megalodon", "tooth", "whale", "right"]
RED, CYA, YEL, WHITE = (255, 84, 60), (110, 225, 255), (255, 212, 0), (255, 255, 255)
INFO = {2: ("MEGALODON", "24 METERS", "EXTINCT FOR 3.6 MILLION YEARS", RED), 3: ("MEGALODON TOOTH", "18 CM", "AS BIG AS YOUR HAND", RED),
        4: ("BLUE WHALE", "30 METERS", "BIGGEST ANIMAL EVER KNOWN", CYA), 5: ("BLUE WHALE", "30 METERS", "ALIVE TODAY", CYA)}


def params(k, shot, ctx):
    word = {2: "megalodon", 4: "whale"}.get(shot.id)
    return [ctx.w(word) - shot.start if word else 0], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id in (2, 4) and t < params(k, shot, ctx)[0][0] - .1):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=140)


def fx(ctx):
    return {"shake": [(ctx.w("megalodon"), 1.1), (ctx.w("whale"), .8)], "flash": [(ctx.w("megalodon"), .15)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", 0.05), ("heart", .3, sh[2].start, .8), ("riser", ctx.w("megalodon"), .5), ("boom", ctx.w("megalodon"), 1.0, 38), ("subdrop", ctx.w("megalodon")),
            ("whoosh", sh[3].start), ("boom", ctx.w("tooth"), .7, 50), ("boom", ctx.w("whale"), 1.0, 36), ("shimmer", ctx.w("right"))]


UPLOAD = {
    "title": "How Big Was Megalodon REALLY? 🦈😨",
    "description": ("You, a great white shark, Megalodon and the biggest animal ever known, side by side at real scale.\n\n"
                    "Megalodon's length is an estimate from fossils: the newest one says up to about 24 meters, older ones say 15 to 20.\n\n"
                    "Simulated pictures, drawn to scale.\n\n"
                    "#megalodon #shark #bluewhale #sizecomparison #shorts"),
    "tags": ["megalodon", "how big was megalodon", "megalodon size comparison", "great white shark", "blue whale", "shark", "biggest animal", "size comparison", "ocean"],
    "pinned": "Megalodon or blue whale: which one would you rather swim with? 👇",
}
