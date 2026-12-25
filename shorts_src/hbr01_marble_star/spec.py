"""How Big Really #1 - shrink Earth to a 1 cm marble; how big is everything else? Scale 1 cm = 12,742 km.
Moon 3,474 km -> 2.7 mm, 384,400 km away -> 30 cm. Jupiter 139,820 km -> 11 cm. Sun 1,391,400 km -> 1.09 m, 149.6M km -> 117 m.
VY Canis Majoris about 1,420 Suns wide (estimate) -> 1.55 km, about a mile; Burj Khalifa 828 m."""
SLUG = "how-big-really-001-marble-star"
NUM = 1
TITLE = ("IF EARTH WAS", "A MARBLE")
TITLE_SIZE = 136
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="Shrink the Earth to a marble.", shots=[1]),
    dict(text="The Moon is smaller than a pea, one ruler away.", shots=[2]),
    dict(text="Jupiter is a grapefruit.", shots=[3]),
    dict(text="The Sun? A giant ball up to your belly, more than a football field away.", shots=[4]),
    dict(text="And one of the biggest stars we know? A mile wide. Almost twice as tall as the tallest building on Earth.", shots=[5]),
    dict(text="And everyone you know lives on the marble.", shots=[6]),
]
KEYS = ["marble", "moon", "pea", "ruler", "jupiter", "grapefruit", "sun", "giant", "football", "stars", "mile", "twice", "building", "everyone"]
PUNCH = ["marble", "grapefruit", "giant", "mile", "twice"]
YEL, GRN, RED, WHITE = (255, 212, 0), (198, 255, 61), (255, 84, 60), (255, 255, 255)
INFO = {2: ("THE MOON", "3 MM", "REALLY: 3,474 KM", 150), 3: ("JUPITER", "11 CM", "REALLY: 139,820 KM", 150),
        4: ("THE SUN", "1.1 METERS", "REALLY: 1.39 MILLION KM", 132), 5: ("STAR: VY CANIS MAJORIS", "1 MILE", "REALLY: ABOUT 2 BILLION KM", 150),
        6: ("EARTH", "1 CM", "REALLY: 12,742 KM", 150)}


def params(k, shot, ctx):
    word = {4: "football", 5: "mile"}.get(shot.id)
    p = [ctx.w(word) - shot.start] if word else [0]
    return p + ([ctx.w("twice") - shot.start] if shot.id == 5 else [0]), []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO:
        return None
    a, b, c, s = INFO[shot.id]
    return dict(label=a, value=b, sub=c, size=s, color=GRN, vcolor=WHITE)


def fx(ctx):
    return {"shake": [(ctx.w("marble"), .3), (ctx.w("mile"), 1.0)], "flash": [(ctx.w("mile"), .25)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("boom", 0.0, .6, 50), ("whoosh", sh[2].start), ("whoosh", sh[3].start), ("boom", ctx.w("grapefruit"), .7, 50), ("whoosh", sh[4].start),
            ("riser", ctx.w("mile"), ctx.w("mile") - sh[5].start), ("boom", ctx.w("mile"), 1.0, 40), ("subdrop", ctx.w("mile")), ("shimmer", sh[6].start)]


UPLOAD = {
    "title": "If Earth Was a Marble, This Star Would Be a MILE Wide 🤯",
    "description": ("Shrink the Earth to one centimeter and watch what happens to the Moon, Jupiter, the Sun and one of the biggest stars we know.\n\n"
                    "Scale: 1 cm = 12,742 km. The star is VY Canis Majoris; its size is an estimate (about 1,420 times the Sun).\n\n"
                    "#space #howbig #sizecomparison #planets #shorts"),
    "tags": ["how big", "size comparison", "space", "earth", "sun", "jupiter", "biggest star", "vy canis majoris", "planets", "scale of the universe"],
    "pinned": "What should we shrink next? 👇",
}
