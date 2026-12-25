"""Full-screen vertical scenes (1080x1920 units) for comparison Shorts. draw(c, S, T); the hook title sits above
y=520 and the captions at y=1430, so the action stays between 560 and 1330. PROBE registers the sound effects."""
import math
import random
from pathlib import Path

import skia

import draw as D
from draw import C, GOLD, GREEN, RED, WHITE, back, circle, clamp, ease_out, line, mix, paint, pill, rrect, text

VW, VH = 1080, 1920
TEX = Path(__file__).resolve().parents[2] / "shorts_src" / "engine" / "tex"
_IMG = {}
# centre colour, edge colour, style
WORLDS = {
    "earth": ("#4C8FE0", "#0E2A55", "tex:earth_atmos_2048.jpg"), "moon": ("#C9C9C9", "#4E4E52", "tex:moon_1024.jpg"),
    "mars": ("#E07A4A", "#6B2514", "spots"), "jupiter": ("#E9C9A0", "#7A4B2C", "bands"), "sun": ("#FFF1A8", "#FF7A12", "glow"),
    "pluto": ("#E8D8C4", "#6D5848", "spots"), "phobos": ("#9C8B7C", "#3B322B", "spots"), "neutron": ("#FFFFFF", "#6FB4FF", "glow"), "hole": ("#000000", "#FF9A3C", "glow"),
}


def _tex(name):
    if name not in _IMG:
        _IMG[name] = skia.Image.open(str(TEX / name))
    return _IMG[name]


def grad(c, y0, y1, a, b):
    c.drawRect(skia.Rect.MakeLTRB(0, y0, VW, y1), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [C(a), C(b)])))


def stars(c, T, seed=3, dy=0.0, n=150):
    r = random.Random(seed)
    for _ in range(n):
        x, y, s, ph = r.random() * VW, (r.random() * VH + dy) % VH, 0.8 + r.random() * 2.0, r.random() * 6
        circle(c, x, y, s, WHITE, 0.35 + 0.35 * math.sin(T * 1.7 + ph))


def ball(c, x, y, r, name, T=0.0):
    """A shaded world disc."""
    ca, cb, st = WORLDS[name]
    if st == "glow":
        R = r + min(r * .9, 420)
        g = skia.GradientShader.MakeRadial((x, y), R, [C(cb, .85), C(cb, .85), C(cb, .3), C(cb, 0)], [0, r / R, (r / R + 1) / 2, 1])
        c.drawCircle(x, y, R, skia.Paint(Shader=g, AntiAlias=True))
    c.save(); p = skia.Path(); p.addCircle(x, y, r); c.clipPath(p, True)
    circle(c, x, y, r, ca)
    rnd = random.Random(name)
    if st.startswith("tex:"):
        im = _tex(st[4:]); w = 4 * r; off = (T * r * 0.12) % w
        for k in (0, 1):
            c.drawImageRect(im, skia.Rect.MakeXYWH(x - r - off + k * w, y - r, w, 2 * r), skia.SamplingOptions(skia.FilterMode.kLinear))
    elif st == "bands":
        for i in range(9):
            yy = y - r + 2 * r * i / 9
            c.drawRect(skia.Rect.MakeXYWH(x - r, yy, 2 * r, 2 * r / 9 * (0.45 + 0.4 * rnd.random())), paint(rnd.choice(["#B9835A", "#F4E3C8", "#A2683F"]), .6))
        c.drawOval(skia.Rect.MakeXYWH(x + r * .15, y + r * .25, r * .5, r * .26), paint("#B4472B", .85))
    elif st == "spots":
        for _ in range(26):
            a, q = rnd.random() * 6.3, r * math.sqrt(rnd.random())
            circle(c, x + q * math.cos(a), y + q * math.sin(a), r * (0.04 + 0.12 * rnd.random()), cb, .28)
    if st != "glow":
        sh = skia.GradientShader.MakeRadial((x - r * .35, y - r * .35), r * 1.6, [C("#000000", 0), C("#000000", .15), C("#000000", .8)], [0, .5, 1])
    else:
        sh = skia.GradientShader.MakeRadial((x, y), r, [C(ca, .9), C(ca, .5), C(cb, .9)], [0, .55, 1])
    c.drawCircle(x, y, r, skia.Paint(Shader=sh, AntiAlias=True))
    c.restore()


def figure(c, x, y, h, col="#F4F7FF", arms=0.0, crouch=0.0, squash=1.0, a=1.0):
    """A simple standing person, feet at (x, y), h pixels tall. arms 0 = down, 1 = up."""
    c.save(); c.translate(x, y); s = h / 180.0; c.scale(s * (1 + (1 - squash) * .7), s * squash)
    hip = -86 + 24 * crouch
    st = lambda w: paint(col, a, w)
    for sg in (-1, 1):
        p = skia.Path(); p.moveTo(sg * 9, hip); p.lineTo(sg * (12 + 16 * crouch), hip / 2 - 2); p.lineTo(sg * 13, -7)
        q = st(17); q.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, q)
        line(c, sg * 12, -5, sg * 22, -5, col, 10, a)
        ang = mix(1.25, -1.15, arms)
        sx, sy = sg * 20, hip - 50
        ex, ey = sx + sg * 26 * math.cos(ang), sy + 30 * math.sin(ang)
        p = skia.Path(); p.moveTo(sx, sy); p.lineTo(ex, ey); p.lineTo(ex + sg * 10 * math.cos(ang), ey + 28 * math.sin(ang))
        q = st(12); q.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, q)
    rrect(c, -23, hip - 60, 46, 68, 17, col, a)
    circle(c, 0, hip - 78, 17, col, a)
    c.restore()


def big(c, s, y, size=150, col=GOLD, a=1.0):
    f = min(1.0, 1000 / max(1, D.text_w(s, "anton", size)))
    text(c, s, VW / 2, y, "anton", size * f, col, a, shadow=10)


def ground(c, name, y, T, r=1500):
    ca, cb, st = WORLDS[name]
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, VW, VH))
    ball(c, VW / 2, y + r, r, name, 0.0 if st == "glow" else T * 0.05)
    c.restore()


def sky(c, S, T, dy=0.0):
    a, b = S.p.get("sky", ("#04060D", "#0D1426"))
    grad(c, 0, VH, a, b)
    if S.p.get("stars", True):
        stars(c, T, 3, dy)


def header(c, S):
    p = S.p; k = back(clamp(S.t / .35))
    c.save(); c.translate(VW / 2, 612); c.scale(k, k)
    text(c, p["name"], 0, 0, "anton", 92, WHITE, shadow=8)
    if p.get("sub"):
        text(c, p["sub"], 0, 66, "bold", 32, "#AFC0DA", shadow=4)
    c.restore()


V0 = 3.132      # push-off speed that lifts you 0.5 m on Earth


def world(c, S, T):
    p, t = S.p, S.t
    gy = 1290
    if p["act"] == "jump":
        g, sp, ppm = p["g"], p.get("speed", 1.0), p["ppm"]
        tj = max(0.0, t - 0.45) * sp
        air = 2 * V0 / g
        per = air + 0.5 * sp
        u = tj % per if not p.get("once") else tj
        up = 0.0 if t < .45 or u > air else V0 * u - g * u * u / 2
        peak = V0 * V0 / (2 * g)
        fly = p.get("fly")
        if fly:      # leaves the screen's scale: the camera follows, the ground falls away
            k = clamp((t - .45) / (S.dur - .9)); alt = fly * (1 - (1 - k) ** 1.7)
            drop = 900 * k ** 1.2
            sky(c, S, T, drop * .5); ground(c, p["world"], gy + drop, T)
            figure(c, VW / 2, 1230 - 120 * k + 12 * math.sin(T * 1.3), mix(230, 170, k), arms=ease_out(clamp(k * 6)))
            header(c, S); big(c, f"{alt:,.0f} M", 790)
            return
        sky(c, S, T); ground(c, p["world"], gy, T)
        step = p.get("step", 1.0); m = step
        while m * ppm < 440:
            y = gy - m * ppm
            line(c, 60, y, 150, y, WHITE, 3, .35); text(c, f"{m:g} m", 170, y, "bold", 28, WHITE, .5, "l"); m += step
        hy = gy - peak * ppm
        done = tj >= air / 2
        if done:
            for x in range(230, 1040, 44):
                line(c, x, hy, x + 22, hy, GOLD, 5, .9)
        cr = clamp(1 - abs(t - .32) / .16) if t < .5 else 0.0
        if u > air:
            cr = .5
        figure(c, VW / 2, gy - up * ppm + 2, 1.8 * ppm, arms=1.0 if up > 0 else .1, crouch=cr)
        header(c, S)
        v = peak if done else min(peak, up)
        kk = 1 + .25 * (1 - clamp((tj - air / 2) / .25 / sp)) if done else 1
        vs = f"{v * 100:.0f} CM" if peak < 1 else f"{v:.1f} M"
        big(c, vs, 790 if hy > 900 else 760, 150 * kk)
        if sp != 1:
            pill(c, 940, 612, f"{sp:g}x SPEED", "black", 26, "#2B3A57", WHITE)
    else:
        sky(c, S, T)
        ra, rb = p.get("r", (1500, 1500))          # the planet visibly shrinks from ra to rb
        ground(c, p["world"], gy + 40, T, mix(ra, rb, ease_out(clamp((t - .1) / 1.1))))
        v = p["kg"]; k = ease_out(clamp((t - .25) / p.get("count", 1.0)))
        sq = mix(1.0, p.get("squash", 1.0), k); j = (1 - sq) * 8 * math.sin(T * 50)
        rrect(c, 330 + j, gy, 420, 46, 16, "#D9E0EC"); rrect(c, 330 + j, gy + 34, 420, 22, 10, "#8D98AC")
        if sq > .12:
            figure(c, VW / 2 + j, gy, 360, squash=sq)
        else:
            rrect(c, 340 + j, gy - 10, 400, 10, 5, "#F4F7FF")
        header(c, S)
        s = p["show"] if (k >= 1 or not v) and p.get("show") else (f"{v * k:,.1f} KG" if v < 100 else f"{v * k:,.0f} KG")
        big(c, s, 790, 150, p.get("col", GOLD))


def drop(c, S, T):
    """Balls falling 100 m at the same time under each world's own gravity, in real time."""
    grad(c, 0, VH, "#04060D", "#111A30"); stars(c, T)
    rows = S.p["rows"]; t0 = S.at(S.p["at"]); n = len(rows); w = VW / n; y0, y1 = 745, 1235
    line(c, 0, y1 + 24, VW, y1 + 24, "#5C6B8A", 6)
    tau = max(0.0, S.t - t0)
    for i, r in enumerate(rows):
        x = w * (i + .5); tf = math.sqrt(200 / r["g"])
        if i:
            line(c, w * i, 560, w * i, y1 + 20, WHITE, 2, .10)
        ball(c, x, 610, 52 if r["world"] not in ("sun",) else 42, r["world"], T)
        text(c, r["name"], x, 692, "black", 27, WHITE)
        y = y0 + (y1 - y0) * min(1, (tau / tf) ** 2)
        hit = tau >= tf
        for q in range(6):
            tq = tau - q * .05
            if 0 < tq and not hit:
                circle(c, x, y0 + (y1 - y0) * min(1, (tq / tf) ** 2), 21 - q * 2.6, r["col"], .16)
        if hit:
            e = clamp((tau - tf) / .5)
            circle(c, x, y1, 24 + 70 * e, r["col"], .7 * (1 - e), 8)
        circle(c, x, y, 22, r["col"]); circle(c, x - 6, y - 7, 6, WHITE, .7)
        text(c, f"{min(tau, tf):.1f}s", x, 1315, "anton", 58, GREEN if hit else "#8FA0C0")
    text(c, "100 M DROP  ·  NO AIR  ·  REAL TIME", VW / 2, 1530, "bold", 30, "#8FA0C0")


def money(c, S, T):
    """Companies racing to $1,000,000 of sales. Each finish is tied to a spoken word; the clock shows the true time."""
    grad(c, 0, VH, "#07120E", "#0E2019")
    rows = S.p["rows"]; keys = [(S.at(S.p["at"]), 0.0)] + [(S.at(r["at"]), r["sec"]) for r in rows]
    sec = 0.0
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if S.t >= a:
            sec = u + (v - u) * clamp((S.t - a) / max(.01, b - a))
    m, ss = divmod(int(sec), 60)
    text(c, f"{m}:{ss:02d}", VW / 2, 590, "anton", 96, GOLD)
    for i, r in enumerate(rows):
        y = 690 + i * 134; f = min(1.0, sec / r["sec"]); hit = f >= 1
        text(c, r["name"], 60, y, "black", 40, WHITE, 1, "l", track=1)
        text(c, f"${S.p.get('goal', 1e6) * f:,.0f}", 1020, y, "anton", 50, GREEN if hit else WHITE, 1, "r")
        rrect(c, 60, y + 34, 960, 50, 25, "#1D3329")
        rrect(c, 60, y + 34, max(50, 960 * f), 50, 25, r["col"])
        if hit:
            k = back(clamp((S.t - S.at(r["at"])) / .35)); mm, sss = divmod(round(r["sec"]), 60)
            c.save(); c.translate(540, y + 59); c.scale(k, k)
            text(c, f"{mm} MIN {sss:02d} SEC" if mm else f"{sss} SECONDS", 0, 0, "black", 34, WHITE, shadow=3); c.restore()


def heights(c, S, T):
    """People side by side against a ruler (metres)."""
    grad(c, 0, VH, "#1A120B", "#2A1D12"); gy, ppm = 1290, 262
    for j in range(0, 6):
        y = gy - j * .5 * ppm
        line(c, 50, y, 1030, y, "#E8D3A8", 2, .18); text(c, f"{j * .5:g} m", 56, y - 20, "semi", 26, "#E8D3A8", .6, "l")
    n = len(S.p["rows"])
    for i, r in enumerate(S.p["rows"]):
        k = back(clamp((S.t - S.at(r["at"])) / .5)); x = VW * (i + 1) / (n + 1) + (30 if i == 0 else 0)
        if k <= 0:
            continue
        figure(c, x, gy, max(1, r["m"] * ppm * k), r.get("col", "#E8D3A8"))
        text(c, r["show"], x, gy - r["m"] * ppm - 52, "anton", 62, r.get("col", "#E8D3A8"), clamp(k * 2))
        text(c, r["name"], x, gy + 40, "black", 32, WHITE, clamp(k * 2))


def plush(c, x, y, s, col, a=1.0):
    """A small teddy bear, centre (x, y)."""
    for sg in (-1, 1):
        circle(c, x + sg * 26 * s, y - 62 * s, 14 * s, col, a); circle(c, x + sg * 40 * s, y + 4 * s, 15 * s, col, a); circle(c, x + sg * 22 * s, y + 46 * s, 18 * s, col, a)
    circle(c, x, y + 14 * s, 40 * s, col, a); circle(c, x, y - 38 * s, 34 * s, col, a)
    circle(c, x, y + 18 * s, 23 * s, "#FFF1D6", .75 * a); circle(c, x, y - 29 * s, 14 * s, "#FFF1D6", .9 * a)
    for sg in (-1, 1):
        circle(c, x + sg * 12 * s, y - 46 * s, 4.5 * s, "#1B1B22", a)
    circle(c, x, y - 34 * s, 5 * s, "#1B1B22", a)


def claw(c, S, T):
    """A claw machine that grabs a bear and lets go (win=True: keeps it). p: win, tries (text), big, sub."""
    p = S.p; grad(c, 0, VH, "#1B0B2E", "#3A1152")
    x0, x1, y0, y1 = 130, 950, 545, 1375
    rrect(c, x0 - 34, y0 - 34, x1 - x0 + 68, y1 - y0 + 68, 40, "#E8304F"); rrect(c, x0, y0, x1 - x0, y1 - y0, 18, "#10172E")
    for i in range(12):
        on = (int(T * 5) + i) % 2
        circle(c, x0 + 35 + i * 68, y0 - 17, 9, "#FFE27A" if on else "#A8203A")
    per = p.get("per", 2.6); u = (S.t + p.get("lead_in", .5)) % per / per; n = int((S.t + p.get("lead_in", .5)) / per)
    win = p.get("win", False)
    down = ease_out(clamp(u / .28)) - ease_out(clamp((u - .40) / .30))
    grip = clamp((u - .28) / .08)
    slip = 0.0 if win else clamp((u - .60) / .22)
    cx = VW / 2 + 60 * math.sin(n * 2.1); hy = 700 + 385 * down
    cols = ["#F2B632", "#58A6FF", "#FF7AA8", "#3DDC84", "#C79BFF"]
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    for i in range(9):
        plush(c, x0 + 30 + i * 97, y1 - 62 + 14 * math.sin(i * 2.3), 1.25, cols[i % 5])
    held = u > .34
    by = hy + 118 if held else 1203
    if slip:
        by = (hy + 118) + (1203 - hy - 118) * slip ** 2
    plush(c, cx, by, 1.35, cols[n % 5])
    line(c, x0, 590, x1, 590, "#5A668A", 14); rrect(c, cx - 48, 572, 96, 40, 10, "#C7D0E2"); line(c, cx, 610, cx, hy, "#8D98AC", 9)
    rrect(c, cx - 40, hy - 14, 80, 44, 14, "#DDE4F0")
    op = 1 - grip + (0 if win else .75 * clamp((u - .58) / .08))
    for sg in (-1, 1):
        q = skia.Path(); q.moveTo(cx + sg * 26, hy + 24); q.lineTo(cx + sg * (62 + 34 * op), hy + 80); q.lineTo(cx + sg * (40 + 46 * op), hy + 150)
        st = paint("#DDE4F0", 1, 15); st.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(q, st)
    c.drawRect(skia.Rect.MakeXYWH(x0 + 40, y0, 70, y1 - y0), paint(WHITE, .05))
    c.restore()
    if p.get("big"):
        k = back(clamp((S.t - S.at(p.get("at", .1))) / .35))
        if k > 0:
            c.save(); c.translate(VW / 2, 1555); c.scale(k, k); text(c, p["big"], 0, 0, "anton", p.get("size", 110), p.get("col", GOLD), shadow=8)
            if p.get("sub"):
                text(c, p["sub"], 0, 82, "bold", 34, "#E3D3F2", shadow=4)
            c.restore()


def surgery(c, S, T):
    """A candle-lit room: one person lying on a table, others standing around. p: people, big, sub, at, patient, tremble."""
    p = S.p; grad(c, 0, VH, "#0F0A07", "#2B1B10")
    fl = .85 + .1 * math.sin(T * 9) + .05 * math.sin(T * 23)
    for x in (190, 890):
        g = skia.GradientShader.MakeRadial((x, 800), 430, [C("#FFB45A", .55 * fl), C("#FFB45A", .15 * fl), C("#FFB45A", 0)], [0, .4, 1])
        c.drawRect(skia.Rect.MakeWH(VW, VH), skia.Paint(Shader=g))
    c.drawRect(skia.Rect.MakeLTRB(0, 1290, VW, VH), paint("#1A100A"))
    n = p.get("people", 3)
    for i in range(n):
        x = 540 + (i - (n - 1) / 2) * 235; sw = 5 * math.sin(T * 1.4 + i * 2)
        figure(c, x + sw, 1290, 500, "#0A0705" if i != n // 2 else "#3B2718", arms=.25 if i == n // 2 else 0.0)
    rrect(c, 170, 1120, 740, 34, 8, "#7A5230"); rrect(c, 210, 1154, 30, 150, 4, "#5C3D22"); rrect(c, 840, 1154, 30, 150, 4, "#5C3D22")
    c.save(); j = p.get("tremble", 0) * math.sin(T * 40); c.translate(775 + j, 1092 + j * .4); c.rotate(-90); figure(c, 0, 0, 470, p.get("patient", "#F0DFC0")); c.restore()
    c.drawPath(_cloth(430, 760, 1062, 1150, T), paint("#C9B48E", .96))
    for x in (190, 890):
        rrect(c, x - 13, 830, 26, 92, 5, "#EFE3C8"); rrect(c, x - 42, 918, 84, 14, 6, "#8A6A35")
        f = skia.Path(); h = 46 + 8 * math.sin(T * 11 + x); f.moveTo(x, 828 - h); f.quadTo(x + 19, 812, x, 832); f.quadTo(x - 19, 812, x, 828 - h); c.drawPath(f, paint("#FFD67A"))
    k = back(clamp((S.t - S.at(p.get("at", .1))) / .35))
    if p.get("big") and k > 0:
        c.save(); c.translate(VW / 2, 640); c.scale(k, k); text(c, p["big"], 0, 0, "anton", min(p.get("size", 110), 110 * 960 / max(1, D.text_w(p["big"], "anton", 110))), p.get("col", GOLD), shadow=8)
        if p.get("sub"):
            text(c, p["sub"], 0, 80, "bold", 34, "#E8D3A8", shadow=4)
        c.restore()


def _cloth(xa, xb, ya, yb, T):
    p = skia.Path(); p.moveTo(xa, yb); p.lineTo(xa, ya + 22); p.quadTo((xa + xb) / 2, ya - 24 + 4 * math.sin(T * 2.2), xb, ya + 22); p.lineTo(xb, yb); p.close()
    return p


def price_split(c, S, T):
    """Full-screen profit-math breakdown: headline price -> animated cost vs. profit bars -> verdict pill."""
    p = S.p
    grad(c, 0, VH, p.get("bg0", "#071310"), p.get("bg1", "#10241D"))
    # subtle radial glow behind hero price
    g = skia.GradientShader.MakeRadial((VW / 2, 690), 460, [C(p.get("glow", "#1E7F5C"), 0.35), C("#000000", 0.0)])
    c.drawRect(skia.Rect.MakeWH(VW, VH), skia.Paint(Shader=g))
    # Hero item + price
    k0 = back(clamp(S.t / 0.35))
    c.save(); c.translate(VW / 2, 620); c.scale(k0, k0)
    if p.get("tag"):
        pill(c, 0, -45, p["tag"], "black", 28, p.get("tag_col", "#1D352B"), GOLD, pad=22, track=3)
    text(c, p.get("price", "$0"), 0, 42, "anton", 142, p.get("price_col", WHITE), shadow=10)
    if p.get("sub"):
        text(c, p["sub"], 0, 126, "bold", 32, "#A6C2B5", shadow=4)
    c.restore()

    rows = p.get("rows", [])
    max_v = max((r.get("v", 1.0) for r in rows), default=1.0)
    for i, r in enumerate(rows):
        y = 830 + i * 145
        t0 = S.at(r.get("at", 0.2 + i * 0.5))
        k = ease_out(clamp((S.t - t0) / 0.55))
        if k <= 0:
            continue
        frac = clamp(r.get("v", 0.0) / max_v) * k
        text(c, r["label"], 74, y, "black", 34, WHITE, clamp(k * 2), "l", track=1)
        text(c, r["show"], 1006, y, "anton", 48, r.get("col", GOLD), clamp(k * 2), "r", shadow=5)
        rrect(c, 74, y + 30, 932, 48, 24, "#162B23", 0.95)
        rrect(c, 74, y + 30, max(48, 932 * frac), 48, 24, r.get("col", GREEN), 0.98)

    if p.get("verdict"):
        kv = back(clamp((S.t - S.at(p.get("verdict_at", "end-2.0"))) / 0.38))
        if kv > 0:
            c.save(); c.translate(VW / 2, 1300); c.scale(kv, kv)
            pill(c, 0, 0, p["verdict"], "anton", 54, p.get("verdict_col", RED), WHITE, pad=36, track=2)
            c.restore()


def archive_reveal(c, S, T):
    """Full-screen atmospheric historical spotlight: year stamp, glowing emblem, timed fact reveals."""
    p = S.p
    grad(c, 0, VH, p.get("bg0", "#140E09"), p.get("bg1", "#261A10"))
    fl = 0.88 + 0.08 * math.sin(T * 5.2) + 0.04 * math.sin(T * 13.7)
    g = skia.GradientShader.MakeRadial((VW / 2, 790), 540, [C(p.get("glow", "#D49A45"), 0.34 * fl), C("#000000", 0.0)])
    c.drawRect(skia.Rect.MakeWH(VW, VH), skia.Paint(Shader=g))
    # drifting archival dust motes
    rnd = random.Random(p.get("seed", 19))
    for _ in range(38):
        x = (rnd.random() * VW + T * (6 + rnd.random() * 14)) % VW
        y = (rnd.random() * VH - T * (8 + rnd.random() * 16)) % VH
        circle(c, x, y, 1.5 + rnd.random() * 2.5, "#F2DFB6", 0.18 + 0.14 * math.sin(T * 2 + x))

    k0 = back(clamp(S.t / 0.38))
    c.save(); c.translate(VW / 2, 600); c.scale(k0, k0)
    if p.get("year"):
        pill(c, 0, -24, p["year"], "black", 30, "#6E3B1D", "#FBE8C2", pad=26, track=4)
    if p.get("name"):
        big_size = min(96, 96 * 960 / max(1, D.text_w(p["name"], "anton", 96)))
        text(c, p["name"], 0, 62, "anton", big_size, "#FFF4DD", shadow=10)
    c.restore()

    # center glowing emblem or icon
    cy = 855
    circle(c, VW / 2, cy, 138, "#2C1E12", 0.92)
    circle(c, VW / 2, cy, 138, GOLD, 0.75, 5)
    if p.get("icon") and p["icon"] in D.ICONS:
        c.save(); c.translate(VW / 2, cy)
        scale_pulse = 1.0 + 0.03 * math.sin(T * 2.5)
        c.scale(scale_pulse, scale_pulse)
        D.icon(c, p["icon"], 0, 0, 175)
        c.restore()
    elif p.get("badge"):
        text(c, p["badge"], VW / 2, cy, "anton", 92, GOLD, shadow=8)

    facts = p.get("facts", [])
    for i, f in enumerate(facts):
        fy = 1070 + i * 98
        kf = back(clamp((S.t - S.at(f.get("at", 0.3 + i * 0.7))) / 0.35))
        if kf <= 0:
            continue
        c.save(); c.translate(VW / 2, fy); c.scale(kf, kf)
        rrect(c, -455, -36, 910, 72, 16, "#241910", 0.92)
        rrect(c, -455, -36, 910, 72, 16, f.get("col", GOLD), 0.75, 3)
        fsize = min(40, 40 * 840 / max(1, D.text_w(f["text"], "black", 40)))
        text(c, f["text"], 0, 0, "black", fsize, f.get("text_col", WHITE), track=1)
        c.restore()


def versus_scale(c, S, T):
    """Full-screen dramatic side-by-side scale/ratio showdown with animated circles & multiplier badge."""
    p = S.p
    grad(c, 0, VH, p.get("bg0", "#060916"), p.get("bg1", "#121D38"))
    if p.get("stars", True):
        stars(c, T, seed=11, n=90)
    line(c, VW / 2, 570, VW / 2, 1280, WHITE, 2, 0.14)

    left, right = p["left"], p["right"]
    kl = back(clamp((S.t - S.at(left.get("at", 0.1))) / 0.42))
    kr = back(clamp((S.t - S.at(right.get("at", 0.6))) / 0.42))

    for side, cx, k in ((left, 275, kl), (right, 805, kr)):
        if k <= 0:
            continue
        col = side.get("col", GOLD)
        rad = side.get("r", 120) * k
        cy = 890
        g = skia.GradientShader.MakeRadial((cx, cy), max(10, rad * 1.65), [C(col, 0.42), C(col, 0.0)])
        c.drawCircle(cx, cy, max(10, rad * 1.65), skia.Paint(Shader=g, AntiAlias=True))
        if side.get("world") in WORLDS:
            ball(c, cx, cy, max(6, rad), side["world"], T)
        else:
            circle(c, cx, cy, max(6, rad), col, 0.95)
            circle(c, cx, cy, max(6, rad), WHITE, 0.28, 4)
        text(c, side["name"], cx, 635, "black", 36, WHITE, clamp(k * 2), track=2)
        val_sz = min(84, 84 * 450 / max(1, D.text_w(side["show"], "anton", 84)))
        text(c, side["show"], cx, 1135, "anton", val_sz, col, clamp(k * 2), shadow=8)
        if side.get("sub"):
            text(c, side["sub"], cx, 1205, "bold", 26, "#A9B9D8", clamp(k * 2))

    km = back(clamp((S.t - S.at(p.get("mid_at", right.get("at", 0.6)))) / 0.32))
    if km > 0:
        c.save(); c.translate(VW / 2, 890); c.scale(km, km)
        circle(c, 0, 0, 52, "#0B1122", 0.96); circle(c, 0, 0, 52, GOLD, 0.9, 4)
        text(c, p.get("mid", "VS"), 0, 0, "anton", 48, GOLD)
        c.restore()

    if p.get("ratio"):
        krat = back(clamp((S.t - S.at(p.get("ratio_at", "end-2.0"))) / 0.38))
        if krat > 0:
            c.save(); c.translate(VW / 2, 1300); c.scale(krat, krat)
            pill(c, 0, 0, p["ratio"], "anton", 54, p.get("ratio_col", RED), WHITE, pad=36, track=2)
            c.restore()


KINDS = {
    "claw": claw,
    "surgery": surgery,
    "world": world,
    "drop": drop,
    "money": money,
    "heights": heights,
    "price_split": price_split,
    "archive_reveal": archive_reveal,
    "versus_scale": versus_scale,
}


def probe(c, S):
    p = S.p
    S.k(0.0, .4, ease_out, "whoosh")
    if S.kind == "world":
        if p["act"] == "jump":
            S.k(.45, .3, ease_out, "swipe")
            if not p.get("fly"):
                S.k(.45 + V0 / p["g"] / p.get("speed", 1), .3, ease_out, "ding")
        else:
            S.k(.25 + p.get("count", 1.0), .3, ease_out, "stamp" if p.get("squash", 1) < .8 else "ding")
    elif S.kind in ("claw", "surgery"):
        if p.get("big"):
            S.k(S.at(p.get("at", .1)), .3, ease_out, "stamp")
    elif S.kind == "drop":
        for r in p["rows"]:
            S.k(S.at(p["at"]) + math.sqrt(200 / r["g"]), .3, ease_out, "stamp")
    elif S.kind == "price_split":
        for i, r in enumerate(p.get("rows", [])):
            S.k(S.at(r.get("at", 0.2 + i * 0.5)), .3, ease_out, "ding")
        if p.get("verdict"):
            S.k(S.at(p.get("verdict_at", "end-2.0")), .3, ease_out, "stamp")
    elif S.kind == "archive_reveal":
        for i, f in enumerate(p.get("facts", [])):
            S.k(S.at(f.get("at", 0.3 + i * 0.7)), .3, ease_out, "pop")
    elif S.kind == "versus_scale":
        S.k(S.at(p["left"].get("at", 0.1)), .3, ease_out, "pop")
        S.k(S.at(p["right"].get("at", 0.6)), .3, ease_out, "boom")
        if p.get("ratio"):
            S.k(S.at(p.get("ratio_at", "end-2.0")), .3, ease_out, "stamp")
    else:
        for r in p["rows"]:
            S.k(S.at(r["at"]), .3, ease_out, "ding" if S.kind == "money" else "pop")


# ---------------------------------------------------------------- icons for the new topics (100-unit box)
def i_popcorn(c, col=None):
    r = random.Random(4)
    for _ in range(26):
        circle(c, -27 + 54 * r.random(), -14 - 24 * r.random(), 8, r.choice(["#FFF3C9", "#FFE08A", "#FFF9E6"]))
    p = skia.Path(); p.moveTo(-34, -12); p.lineTo(34, -12); p.lineTo(24, 46); p.lineTo(-24, 46); p.close()
    c.save(); c.clipPath(p, True); c.drawPaint(paint("#F7F7F7"))
    for i in range(-3, 4, 2):
        q = skia.Path(); q.moveTo(i * 9.7 - 5, -12); q.lineTo(i * 9.7 + 5, -12); q.lineTo(i * 6.8 + 3.4, 46); q.lineTo(i * 6.8 - 3.4, 46); q.close()
        c.drawPath(q, paint("#D6293A"))
    c.restore()


def i_printer(c, col=None):
    rrect(c, -26, -42, 52, 34, 3, "#FFFFFF"); rrect(c, -46, -16, 92, 42, 9, "#3E4A60"); rrect(c, -46, -16, 92, 12, 6, "#56657F")
    rrect(c, -28, 12, 56, 32, 3, "#FFFFFF"); circle(c, 34, 4, 4, "#3DDC84")
    for i, k in enumerate(("#1AA7EC", "#E6399B", "#F7C600")):
        rrect(c, -20, 20 + i * 7, 40 - i * 8, 3.5, 1.5, k)


def i_ink(c, col=None):
    for i, k in enumerate(("#1AA7EC", "#E6399B", "#F7C600", "#222831")):
        x = -44 + i * 23
        rrect(c, x, -26, 19, 54, 4, "#DDE3EC"); rrect(c, x + 2, -4, 15, 30, 3, k); rrect(c, x + 5, -33, 9, 8, 2, "#8D98AC")


def i_xray(c, col=None):
    rrect(c, -40, -48, 80, 96, 6, "#0B1A24"); b = "#BFE9F5"
    for i, (x, l) in enumerate(((-21, 24), (-8, 31), (5, 33), (18, 27))):
        y = 2
        for f in (.42, .32, .24):
            line(c, x, y, x + (x + 1) * .03, y - l * f, b, 5, .95); y -= l * f + 3.5
    line(c, -26, 20, -34, 6, b, 5, .95)
    for x in (-18, -7, 4, 15):
        line(c, x, 8, x * .6, 26, b, 4.5, .8)
    for x, y in ((-10, 30), (-2, 32), (6, 30)):
        circle(c, x, y, 4, b, .8)
    line(c, -6, 38, -6, 47, b, 6, .8); line(c, 5, 38, 5, 47, b, 6, .8)


def i_chromo(c, col=None):
    """Three chromosome 21s: the extra one in red."""
    for x, k in ((-30, "#6B8FD6"), (0, "#6B8FD6"), (30, "#E0483E")):
        for sg in (-1, 1):
            p = skia.Path(); p.moveTo(x + sg * 9, -24); p.quadTo(x - sg * 1, -6, x + sg * 10, 30); c.drawPath(p, paint(k, 1, 9))


D.ICONS.update({"popcorn": i_popcorn, "printer": i_printer, "ink": i_ink, "xray": i_xray, "chromo": i_chromo})
