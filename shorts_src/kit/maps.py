"""Map kit for Maps Gone Wrong: shared drawing for new map videos (older videos keep their own copy).
drop(SHOT, M, FINALE, ASK, END): countries fall on a map at true size. SHOT: id -> (base, camera centre km, zoom from-to, piece, landing km, colour, landing word, NAME, size line).
flat(): helpers for other map videos (poly, ease, plate)."""
import math

RED, YEL, CYA, ORA, WHITE = (255, 59, 48), (255, 201, 40), (64, 214, 235), (255, 138, 48), (255, 255, 255)
GRN, PUR, INK = (52, 199, 89), (175, 110, 255), (10, 37, 64)
LAND, EDGE, SIDE = (255, 241, 204), (201, 176, 120), (128, 98, 62)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def poly(d, r, f, fill, dx=0, dy=0, outline=None, width=0):
    pts = [(f(x, y)[0] + dx, f(x, y)[1] + dy) for x, y in r]
    if fill:
        d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + pts[:2], fill=outline, width=width, joint="curve")


def land(d, rings, f, fill=LAND, edge=EDGE, side=SIDE):
    """Pale land with a thick edge; rings off the screen are skipped."""
    vis = [r for r in rings if any(-60 < f(*q)[0] < 1140 and -60 < f(*q)[1] < 1980 for q in r[::3])]
    for r in vis:
        poly(d, r, f, side + (255,), dy=9)
    for r in vis:
        poly(d, r, f, fill + (255,), outline=edge + (255,), width=2)


def country(d, rings, f, col, big=10, width=4):
    for r in rings:
        poly(d, r, f, INK + (110,), dx=12, dy=22)
    for r in rings:
        poly(d, r, f, tuple(int(q * .55) for q in col) + (255,), dy=big)
    for r in rings:
        poly(d, r, f, col + (255,), outline=WHITE + (255,), width=width)


def plate(d, col):
    d.rounded_rectangle([200, 140, 880, 530], 36, fill=INK + (225,), outline=col + (255,), width=5)


def size(name):
    return 84 if len(name) > 12 else 92 if len(name) > 11 else 112 if len(name) > 9 else 132


def drop(SHOT, M, FINALE, ASK, END=5, LABEL="DROPPED AT REAL SIZE"):
    def params(k, shot, ctx):
        return [], []

    def land_t(shot, ctx):
        return max(ctx.w(SHOT[shot.id][6]) + 0.05, shot.start + 0.42)

    def draw_under(d, k, shot, t, T, ctx):
        if shot.id == END:
            finale(d, t, shot)
        else:
            board(d, k, shot, t, T, ctx)
        if hud(k, shot, t, T, ctx) and k:                # dark plate, so the name reads on a pale map
            d.rounded_rectangle([200, 140, 880, 530], 36, fill=INK + (225,), outline=(SHOT[shot.id][5] if shot.id in SHOT else YEL) + (255,), width=5)

    def board(d, k, shot, t, T, ctx):
        name, (cx, cy), (s0, s1), pc, (lx, ly), col, _, _, _ = SHOT[shot.id]
        s = s0 + (s1 - s0) * ease(t / shot.dur)
        f = lambda x, y: (540 + (x - cx) * s, 860 + (y - cy) * s)
        vis = [r for _, r in M["base"][name] if any(-60 < f(*q)[0] < 1140 and -60 < f(*q)[1] < 1980 for q in r[::3])]
        for r in vis:
            poly(d, r, f, SIDE + (255,), dy=9)
        for r in vis:
            poly(d, r, f, LAND + (255,), outline=EDGE + (255,), width=2)
        for tag, r in M["base"][name]:                    # rings tagged "hi" are the country the video is about
            if tag == "hi":
                poly(d, r, f, (255, 205, 140, 255), outline=(190, 110, 50, 255), width=4)
        lt = land_t(shot, ctx) - shot.start
        u = min(max((t - lt + 0.42) / 0.42, 0), 1)
        if u <= 0:
            return
        h = (1 - u * u)                                   # height above the map: falls faster and faster
        wob = 0.10 * max(0, 1 - (t - lt) / 0.5) * abs(math.sin((t - lt) * 16)) if u >= 1 else 0
        big = 1 + 1.5 * h + wob * 0.35
        g = lambda x, y: (540 + (lx - cx + x * big) * s, 860 + (ly - cy + y * big) * s - 520 * h)
        sh = lambda x, y: (540 + (lx - cx + x * (1 + .3 * h)) * s, 860 + (ly - cy + y * (1 + .3 * h)) * s)
        R = M["piece"][pc]
        for r in R:
            poly(d, r, sh, INK + (int(120 - 70 * h),), dx=16 + 40 * h, dy=26 + 40 * h)
        if u >= 1 and t - lt < 0.7:                      # shock ring
            q = (t - lt) / 0.7
            x, y = f(lx, ly)
            rr = 120 + 620 * (1 - (1 - q) ** 3)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, int(200 * (1 - q))), width=int(3 + 16 * (1 - q)))
        dark = tuple(int(c * .55) for c in col)
        for i in (16, 8):
            for r in R:
                poly(d, r, g, dark + (255,), dy=i)
        for r in R:
            poly(d, r, g, col + (255,), outline=WHITE + (255,), width=5)
        for c_, r in M.get("decor", {}).get(pc, []):         # extra shapes painted on the piece (craters, cloud bands)
            poly(d, r, g, tuple(c_) + (255,))

    def finale(d, t, shot):
        for i, (pc, col, x, y, s, a) in enumerate(FINALE):
            u = ease((t - i * .09) / .35)
            if u <= 0:
                continue
            r_ = a + .22 * math.sin(t * 1.9 + i * 2)
            yy = y + 16 * math.sin(t * 2.6 + i) - 500 * (1 - u)
            c, n = math.cos(r_), math.sin(r_)
            f = lambda px, py: (x + (px * c - py * n) * s, yy + (px * n + py * c) * s)
            for r in M["piece"][pc]:
                poly(d, r, f, INK + (110,), dx=14, dy=24)
            for r in M["piece"][pc]:
                poly(d, r, f, tuple(int(q * .55) for q in col) + (255,), dy=9)
            for r in M["piece"][pc]:
                poly(d, r, f, col + (255,), outline=WHITE + (255,), width=4)
            for c_, r in M.get("decor", {}).get(pc, []):
                poly(d, r, f, tuple(c_) + (255,))

    def hud(k, shot, t, T, ctx):
        if shot.id == END:
            return dict(label="NEW MAP EVERY DAY", value="SUBSCRIBE", color=YEL, vcolor=WHITE, sub=ASK, size=112)
        if shot.id not in SHOT or T < land_t(shot, ctx) - .1:
            return None
        _, _, _, _, _, col, _, name, size = SHOT[shot.id]
        return dict(label=LABEL, value=name, color=YEL, vcolor=WHITE, sub=size, size=92 if len(name) > 11 else 112 if len(name) > 9 else 132)

    def fx(ctx):
        L = [land_t(s, ctx) for s in ctx.shots if s.id in SHOT]
        return {"shake": [(a, 1.0) for a in L], "flash": [(a, 0.18) for a in L]}

    def sound(ctx):
        ev = []
        for s in ctx.shots:
            if s.id in SHOT:
                a = land_t(s, ctx)
                ev += [("whoosh", max(a - .42, 0)), ("boom", a, 0.9, 48)]
        return ev + [("shimmer", ctx.w("next"))]

    return dict(params=params, draw_under=draw_under, hud=hud, fx=fx, sound=sound)
