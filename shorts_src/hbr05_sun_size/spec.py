"""How Big Really #5 - the Sun against Earth. Checked: Sun 1,391,400 km wide = 109 Earths; volume = 1.3 million Earths. Around the Sun 4.37M km / 900 km/h = 202 days;
around Earth 40,075 km = under 2 days. Betelgeuse: about 700 times the Sun's width (estimates run from about 640 to 900)."""
SLUG = "how-big-really-005-sun-size"
NUM = 5
OPENING_TEMPLATE = "earth-to-sun-zoom"
TITLE = ("HOW BIG IS THE", "SUN REALLY?")
TITLE_SIZE = 136
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "wonder"
LOOP_TITLE = True
LINES = [
    dict(text="This is Earth. And this is the Sun. You are the tiny dot.", shots=[1]),
    dict(text="109 Earths fit side by side across it.", shots=[2]),
    dict(text="Fill it up, and you need over one million Earths.", shots=[3]),
    dict(text="A plane needs 2 days to fly around Earth. Around the Sun? 200.", shots=[4]),
    dict(text="But next to this star, our Sun is the tiny dot.", shots=[5]),
]
KEYS = ["earth", "sun", "tiny", "dot", "109", "across", "million", "earths", "plane", "2", "200", "star"]
PUNCH = ["sun", "109", "million", "200", "star"]
CYA, YEL, GRN, WHITE = (110, 225, 255), (255, 212, 0), (198, 255, 61), (255, 255, 255)
INFO = {2: ("THE SUN IS", "109 EARTHS", "WIDE. DRAWN TO SCALE", YEL), 3: ("ROOM INSIDE FOR", "1,300,000", "EARTHS", CYA),
        4: ("AROUND THE SUN, NON-STOP", "200 DAYS", "AT 900 KM/H", GRN), 5: ("BETELGEUSE", "700 SUNS", "WIDE. SUBSCRIBE FOR MORE", YEL)}
TAIL = 0.9


def params(k, shot, ctx):
    if shot.id == 1:                       # the second "this" starts the pull back
        return [ctx.w("sun") - .45 - shot.start], []
    return [ctx.w("star") - .35 - shot.start if shot.id == 5 else 0], []


def hud(k, shot, t, T, ctx):
    if shot.id not in INFO or (shot.id == 4 and T < ctx.w("200") - .15) or (shot.id == 5 and T < ctx.w("star")):
        return None
    a, b, c, col = INFO[shot.id]
    return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=126)


def fx(ctx):
    return {"shake": [(ctx.w("sun") + .3, .9), (ctx.w("star") + .3, .9)], "flash": [(ctx.w("sun") + .3, .15)]}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", ctx.w("sun") - .4), ("subdrop", ctx.w("sun")), ("boom", ctx.w("109"), .8, 46), ("riser", ctx.w("million"), .6), ("boom", ctx.w("million"), .9, 42),
            ("whoosh", sh[4].start), ("boom", ctx.w("200"), .7, 48), ("whoosh", ctx.w("star") - .3), ("subdrop", ctx.w("star")), ("shimmer", ctx.w("star") + .8)]


UPLOAD = {
    "title": "How Big Is the Sun REALLY? ☀️😳",
    "description": ("109 Earths fit across the Sun, and about 1.3 million would fit inside it. But next to Betelgeuse, our Sun is only a dot.\n\n"
                    "Simulated pictures, drawn to scale in each shot (the plane is not). Flight time at 900 km/h without stops. Betelgeuse's size is an estimate.\n\n"
                    "#sun #space #earth #stars #shorts"),
    "tags": ["sun", "how big is the sun", "sun compared to earth", "how many earths fit in the sun", "betelgeuse", "star size comparison", "space facts", "size comparison"],
    "pinned": "Did you know we are THAT small? 👇",
}
