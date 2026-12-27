"""Documentary scene templates (Forgotten Lab look): rebuilt scenes, portraits, charts and documents.

Same contract as templates.py: draw(c, S). Registered into TEMPLATES by explainer.py.
"""
from __future__ import annotations

import math
import random

import skia

import icons_doc  # noqa: F401  (registers the extra icons)
from draw import (W, H, INK, MUTED, RED, GREEN, GOLD, WHITE, LINE,
                  arrow, back, card, circle, clamp, ease, ease_out, highlight_text, icon, line, mix, paint,
                  pill, rrect, shadow_rrect, text, text_w, wrap)
from icons_doc import draw_bust, WATER, STONE, WOOD
from templates import fg, sub, pop_scale, title_top

WARM = "#F0B85A"
PAPER_OLD = "#F1E6CC"


def caps(c, S, items):
    """Captions: dict(text, at, y, size, col, font, track, hl)."""
    for cp in items or []:
        k = S.k(S.at(cp.get("at", 0.0)), 0.6, ease_out, cp.get("sfx", "whoosh"))
        if k <= 0:
            continue
        y = cp.get("y", 140) - 20 * (1 - k)
        if cp.get("hl"):
            highlight_text(c, cp["text"], W / 2, y, cp.get("font", "anton"), cp.get("size", 70), cp.get("col", fg(S)),
                           cp["hl"], a=k)
        else:
            text(c, cp["text"], W / 2, y, cp.get("font", "anton"), cp.get("size", 70), cp.get("col", fg(S)), k,
                 track=cp.get("track", 1.0))


def notes(c, S, items):
    """Pills: dict(text, at, x, y, col, size)."""
    for nt in items or []:
        k = S.k(S.at(nt["at"]), 0.45, back, nt.get("sfx", "pop"))
        if k <= 0:
            continue
        x, y = nt.get("x", W / 2), nt.get("y", 980)
        c.save(); pop_scale(c, x, y, k)
        pill(c, x, y, nt["text"], "black", nt.get("size", 34), nt.get("col", INK), WHITE, clamp(k * 2), pad=28, track=2)
        c.restore()


def stamp_box(c, x, y, s, k, col=RED, rot=-8, size=84):
    if k <= 0:
        return
    sc = mix(2.2, 1.0, k)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w = text_w(s, "black", size, 2) + 60
    h = size * 1.5
    rrect(c, -w / 2, -h / 2, w, h, 14, col, k * 0.12)
    rrect(c, -w / 2, -h / 2, w, h, 14, col, k, 8)
    text(c, s, 0, 0, "black", size, col, k, track=2)
    c.restore()


# ---------------------------------------------------------------- hospital: a big classical building, windows lighting up
def hospital(c, S):
    p = S.p
    t = S.t
    night = S.dark
    k0 = 1.0 if p.get("still") else S.k(0.0, 0.9, ease_out, "whoosh")
    if night:
        g = skia.GradientShader.MakeRadial(skia.Point(1620, 210), 160, [skia.Color4f(1, 0.93, 0.78, 0.35 * k0), skia.Color4f(0, 0, 0, 0)])
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
        circle(c, 1620, 210, 46, "#F3E6C6", 0.85 * k0)
        rnd = random.Random(3)
        for _ in range(40):
            circle(c, rnd.uniform(0, W), rnd.uniform(0, 330), rnd.uniform(1, 2.4), "#F6EBD2", (0.3 + 0.3 * math.sin(t * 2 + _)) * k0)
    wall = "#3A2E24" if night else "#E3D6BA"
    edge = "#140F0A" if night else "#5A4636"
    rise = 40 * (1 - k0)
    c.save(); c.translate(0, rise)
    G = 900
    # wings and centre block
    for (x0, x1, top) in ((230, 770, 500), (1150, 1690, 500)):
        rrect(c, x0, top, x1 - x0, G - top, 0, wall, k0)
        rrect(c, x0 - 10, top - 18, x1 - x0 + 20, 22, 2, edge, k0)
    rrect(c, 770, 410, 380, G - 410, 0, wall, k0)
    ped = skia.Path(); ped.moveTo(750, 412); ped.lineTo(960, 300); ped.lineTo(1170, 412); ped.close()
    c.drawPath(ped, paint(wall, k0)); c.drawPath(ped, paint(edge, k0, 6))
    rrect(c, 770, 410, 380, 46, 0, edge, 0.85 * k0)
    if p.get("sign"):
        text(c, p["sign"], 960, 433, "black", 17, "#E9DFC9", k0, track=3)
    for x in (800, 860, 1060, 1120):
        rrect(c, x - 9, 470, 18, G - 470, 2, "#4A3C2F" if night else "#CDBF9F", k0)
    c.drawArc(skia.Rect.MakeXYWH(920, 740, 80, 80), 180, 180, True, paint(WOOD, k0))
    rrect(c, 920, 780, 80, 120, 0, WOOD, k0)
    # windows
    rnd = random.Random(11)
    wins = []
    for (x0, x1) in ((230, 770), (1150, 1690)):
        for r in range(3):
            for q in range(5):
                wins.append((x0 + 50 + q * 98, 545 + r * 112, 44, 70, x0 < 960))
    for r in range(3):
        wins.append((900 + 0 * 70, 490 + r * 85, 40, 56, None))
        wins.append((980 + 0 * 70, 490 + r * 85, 40, 56, None))
    on_at = S.at(p.get("lights_at", 0.3))
    for i, (x, y, w, h, left) in enumerate(wins):
        if y + h > 760 and 880 < x < 1040:
            continue
        ti = on_at + rnd.random() * 1.6
        kl = clamp((t - ti) / 0.25)
        lit = WARM if night else "#5D7083"
        base = "#1D1610" if night else "#8C9AA6"
        fl = 0.85 + 0.15 * math.sin(t * 3.1 + i * 1.7)
        rrect(c, x, y, w, h, 3, base, k0)
        if night:
            rrect(c, x, y, w, h, 3, lit, k0 * kl * fl)
        else:
            rrect(c, x, y, w, h, 3, lit, k0)
        line(c, x + w / 2, y, x + w / 2, y + h, edge, 2, k0 * 0.8)
    mk = p.get("mark")
    if mk:
        km = S.k(S.at(mk["at"]), 0.6, ease_out, "riser")
        if km > 0:
            x0, x1 = (230, 770) if mk.get("side", "left") == "left" else (1150, 1690)
            g = skia.GradientShader.MakeRadial(skia.Point((x0 + x1) / 2, 650), 380,
                                               [skia.Color4f(0.88, 0.19, 0.17, 0.35 * km), skia.Color4f(0, 0, 0, 0)])
            c.drawRect(skia.Rect.MakeXYWH(x0 - 200, 300, x1 - x0 + 400, 600), skia.Paint(Shader=g))
            rrect(c, x0 - 14, 470, (x1 - x0 + 28), 440, 10, RED, km, 7)
            c.save(); pop_scale(c, (x0 + x1) / 2, 420, km)
            pill(c, (x0 + x1) / 2, 420, mk["label"], "black", 34, RED, WHITE, clamp(km * 2), pad=28, track=3)
            c.restore()
    line(c, 0, G, W, G, edge, 6, k0)
    rrect(c, 0, G, W, H - G + 60, 0, "#0F0B07" if night else "#C9BA98", k0)
    if p.get("gate"):
        kg = S.k(S.at(p.get("gate_at", 0.0)), 0.6, ease_out, None)
        for x in range(40, W, 34):
            if 860 < x < 1060:
                continue
            line(c, x, 860, x, G + 80, "#0B0806" if night else INK, 6, kg)
            pth = skia.Path(); pth.moveTo(x - 7, 860); pth.lineTo(x, 842); pth.lineTo(x + 7, 860); pth.close()
            c.drawPath(pth, paint("#0B0806" if night else INK, kg))
        line(c, 0, 880, 860, 880, "#0B0806" if night else INK, 6, kg); line(c, 1060, 880, W, 880, "#0B0806" if night else INK, 6, kg)
        for x in (860, 1060):
            rrect(c, x - 14, 800, 28, 200, 3, "#0B0806" if night else INK, kg)
    figs = p.get("figures")
    if figs:
        kf = S.k(S.at(figs["at"]), 0.8, ease_out, "pop")
        for j, (fx, fs) in enumerate(figs.get("pos", [(560, 150), (650, 140), (1300, 150)])):
            icon(c, "mother", fx, G + 30, fs, a=kf, col=figs.get("col", "#8A725A" if night else "#3B2E25"))
    c.restore()
    caps(c, S, p.get("caps"))
    notes(c, S, p.get("notes"))


# ---------------------------------------------------------------- ward: floor plan of a maternity ward, beds going dark
def ward(c, S):
    p = S.p
    t = S.t
    k0 = S.k(0.0, 0.6, ease_out, "whoosh")
    X0, Y0, WW, HH = 230, 250, 1460, 660
    card(c, X0, Y0, WW, HH, k0, 16)
    rrect(c, X0 + 18, Y0 + 18, WW - 36, HH - 36, 8, "#B9A47E", k0 * 0.8, 2)
    if p.get("label"):
        text(c, p["label"], X0 + 40, Y0 + 48, "black", 26, "#6B5A48", k0, "l", track=4)
    n_col = 8
    beds = []
    for row in range(2):
        for q in range(n_col):
            x = X0 + 120 + q * 165
            y = Y0 + 90 if row == 0 else Y0 + HH - 90 - 190
            beds.append((x, y, row))
    order = list(range(len(beds)))
    random.Random(p.get("seed", 5)).shuffle(order)
    n_dead = p.get("deaths", 0)
    d0 = S.at(p.get("at", 1.0))
    step = p.get("step", 0.45)
    dead_t = {}
    for j, bi in enumerate(order[:n_dead]):
        dead_t[bi] = d0 + j * step
        S.k(d0 + j * step, 0.4, ease_out, "thud")
    for i, (x, y, row) in enumerate(beds):
        kb = clamp((t - 0.1 - i * 0.03) / 0.3) * k0
        rrect(c, x, y, 120, 190, 8, "#FFFFFF", kb)
        rrect(c, x, y, 120, 190, 8, "#5A4636", kb, 3)
        py = y + 14 if row == 0 else y + 190 - 14 - 34
        rrect(c, x + 22, py, 76, 34, 12, "#E9E2D2", kb)
        hy = py + 17
        by0 = y + 56 if row == 0 else y + 18
        kd = clamp((t - dead_t[i]) / 0.6) if i in dead_t else 0.0
        bl = "#C9B48E" if kd <= 0 else "#C9B48E"
        rrect(c, x + 10, by0, 100, 116, 10, bl, kb)
        circle(c, x + 60, hy, 15, "#E9C9A6", kb * (1 - kd))
        if kd > 0:
            rrect(c, x + 10, by0 - (20 if row == 0 else -20) * 0, 100, 116, 10, "#3A2E24", kb * kd * 0.85)
            cx, cy = x + 60, by0 + 58
            line(c, cx, cy - 22, cx, cy + 26, "#E9DFC9", 5, kd)
            line(c, cx - 15, cy - 8, cx + 15, cy - 8, "#E9DFC9", 5, kd)
    pp = paint("#8C7A5E", k0 * 0.7, 3); pp.setPathEffect(skia.DashPathEffect.Make([18, 14], 0))
    c.drawLine(X0 + 60, Y0 + HH / 2, X0 + WW - 60, Y0 + HH / 2, pp)
    if n_dead and p.get("count"):
        died = sum(1 for bi in dead_t if t >= dead_t[bi])
        kc = clamp((t - d0) / 0.3)
        text(c, p["count"].format(n=died), W / 2, 980, "black", 40, fg(S), kc, track=3)
    caps(c, S, p.get("caps"))


# ---------------------------------------------------------------- clinics: two doors, two clinics
def _door(c, cx, k, open_k=0.0, dark=True):
    x0, x1, top, bot = cx - 170, cx + 170, 400, 880
    rrect(c, x0 - 34, top - 34 + 170, (x1 - x0) + 68, bot - top - 136 + 34, 0, STONE, k)
    c.drawArc(skia.Rect.MakeXYWH(x0 - 34, top - 34, 408, 408), 180, 180, True, paint(STONE, k))
    pth = skia.Path()
    pth.moveTo(x0, bot); pth.lineTo(x0, top + 170); pth.arcTo(skia.Rect.MakeXYWH(x0, top, 340, 340), 180, 180, False)
    pth.lineTo(x1, bot); pth.close()
    c.drawPath(pth, paint("#1A130D", k))
    if open_k < 1:
        c.save(); c.clipPath(pth, doAntiAlias=True)
        wl = 170 * (1 - open_k)
        rrect(c, x0, top, wl, bot - top, 0, WOOD, k)
        rrect(c, x1 - wl, top, wl, bot - top, 0, WOOD, k)
        for xx in (x0 + wl - 3, x1 - wl + 3):
            line(c, xx, top, xx, bot, "#2A1D14", 4, k)
        for yy in (520, 700):
            rrect(c, x0 + 20, yy, max(0, wl - 40), 120, 6, "#4A3526", k)
            rrect(c, x1 - wl + 20, yy, max(0, wl - 40), 120, 6, "#4A3526", k)
        c.restore()
    c.drawPath(pth, paint("#2A1D14", k, 6))


def clinics(c, S):
    p = S.p
    t = S.t
    k0 = S.k(0.0, 0.6, ease_out, "whoosh")
    title_top(c, S, p["title"], p.get("title_at", 0.0), 130, 62) if p.get("title") else None
    for d, cx in ((p["left"], 560), (p["right"], 1360)):
        ko = S.k(S.at(d.get("role_at", 1e9)), 0.8, ease_out, None)
        _door(c, cx, k0, ko, S.dark)
        if ko > 0:
            icon(c, d["role_icon"], cx, 690, 300, a=ko)
        ks = S.k(S.at(d.get("at", 0.2)), 0.5, back, "pop")
        c.save(); pop_scale(c, cx, 330, ks)
        w = text_w(d["sign"], "anton", 52, 2) + 70
        shadow_rrect(c, cx - w / 2, 290, w, 84, 8, clamp(ks * 2))
        rrect(c, cx - w / 2, 290, w, 84, 8, "#E9DFC9", clamp(ks * 2))
        rrect(c, cx - w / 2 + 6, 296, w - 12, 72, 6, "#5A4636", clamp(ks * 2), 2)
        text(c, d["sign"], cx, 332, "anton", 52, INK, clamp(ks * 2), track=2)
        c.restore()
        if d.get("role"):
            kr = S.k(S.at(d["role_at"]) + 0.3, 0.45, back, "pop")
            c.save(); pop_scale(c, cx, 960, kr)
            pill(c, cx, 960, d["role"], "black", 34, d.get("col", INK), WHITE, clamp(kr * 2), pad=28, track=2)
            c.restore()
    if p.get("days_at") is not None:
        t0 = S.at(p["days_at"])
        if t >= t0:
            days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
            i = min(len(days) - 1, int((t - t0) / p.get("day_step", 0.7)))
            S.k(t0, 0.3, ease_out, "pop")
            for j in range(1, len(days)):
                S.k(t0 + j * p.get("day_step", 0.7), 0.3, ease_out, "tick2")
            left = i % 2 == 0
            kk = clamp((t - t0) / 0.3)
            icon(c, "calendar", 960, 560, 150, a=kk)
            text(c, days[i], 960, 580, "black", 30, INK, kk, track=2)
            arrow(c, 960 + (-90 if left else 90), 700, 960 + (-200 if left else 200), 700, kk, RED, 12, head=34)
            text(c, "ALTERNATING DAYS", 960, 790, "black", 28, sub(S), kk, track=3)
    for j, sm in enumerate(p.get("same", [])):
        ks = S.k(S.at(sm["at"]), 0.45, back, "pop")
        if ks > 0:
            c.save(); pop_scale(c, 960, 520 + j * 100, ks)
            pill(c, 960, 520 + j * 100, sm["text"], "black", 30, sm.get("col", "#5A4636"), WHITE, clamp(ks * 2), pad=24, track=2)
            c.restore()


# ---------------------------------------------------------------- portrait: framed silhouette, name, facts
def portrait(c, S):
    p = S.p
    k0 = S.k(0.0, 0.8, ease_out, "whoosh")
    px = p.get("x", 600)
    c.save(); pop_scale(c, px, 540, mix(0.92, 1.0, k0))
    draw_bust(c, px, 540, 700, a=k0, beard=p.get("beard", "whiskers"))
    c.restore()
    if p.get("plate"):
        text(c, p["plate"], px, 935, "black", 26, GOLD, k0, track=5)
    xt = p.get("tx", 1000)
    kn = S.k(S.at(p.get("name_at", 0.2)), 0.6, ease_out, None)
    for i, nm in enumerate(p.get("name", [])):
        text(c, nm, xt + 40 * (1 - kn), 300 + i * 120, "anton", p.get("name_size", 120), fg(S), kn, "l")
    yy = 300 + len(p.get("name", [])) * 120 - 20
    if p.get("years"):
        text(c, p["years"], xt, yy, "black", 38, GOLD, kn, "l", track=6)
        yy += 30
    for i, inf in enumerate(p.get("info", [])):
        ki = S.k(S.at(inf["at"]), 0.45, ease_out, "pop")
        y = yy + 70 + i * 82
        if ki > 0:
            line(c, xt, y, xt + 46 * ki, y, inf.get("col", RED), 6, ki)
            text(c, inf["text"], xt + 70 + 20 * (1 - ki), y, "black", inf.get("size", 40), fg(S), ki, "l", track=2)
    if p.get("big"):
        kb = S.k(S.at(p["big_at"]), 0.5, back, "boom")
        if kb > 0:
            c.save(); pop_scale(c, p.get("big_x", 1500), p.get("big_y", 820), kb)
            text(c, p["big"], p.get("big_x", 1500), p.get("big_y", 820), "anton", p.get("big_size", 170), RED, clamp(kb * 2))
            c.restore()
    if p.get("stamp"):
        ks = S.k(S.at(p["stamp_at"]), 0.28, ease_out, "stamp")
        stamp_box(c, p.get("stamp_x", px + 230), p.get("stamp_y", 860), p["stamp"], ks, RED, -8, 64)
    caps(c, S, p.get("caps"))


# ---------------------------------------------------------------- basin: hands washing over a basin
def basin(c, S):
    p = S.p
    t = S.t
    k0 = S.k(0.0, 0.6, ease_out, "whoosh")
    cx, rim = 960, 680
    tw = S.at(p.get("wash_at", 1e9))
    washing = t >= tw
    clean = clamp((t - tw - 0.4) / 1.6) if washing else 0.0
    # stand + bowl
    for sx in (-1, 1):
        line(c, cx + sx * 210, rim + 60, cx + sx * 260, 990, WOOD, 16, k0)
    line(c, cx - 240, 930, cx + 240, 930, WOOD, 12, k0)
    bowl = skia.Path(); bowl.moveTo(cx - 330, rim); bowl.quadTo(cx - 300, rim + 190, cx, rim + 200); bowl.quadTo(cx + 300, rim + 190, cx + 330, rim); bowl.close()
    c.drawPath(bowl, paint("#DCD3C3", k0)); c.drawPath(bowl, paint("#3B3026", k0, 5))
    c.drawOval(skia.Rect.MakeXYWH(cx - 330, rim - 50, 660, 100), paint("#EFE9DD", k0))
    water = p.get("water", WATER)
    c.drawOval(skia.Rect.MakeXYWH(cx - 300, rim - 36, 600, 72), paint(water, k0))
    c.drawOval(skia.Rect.MakeXYWH(cx - 330, rim - 50, 660, 100), paint("#3B3026", k0, 5))
    if washing:
        for j in range(4):
            ph = ((t - tw) * 0.8 + j / 4) % 1.0
            c.drawOval(skia.Rect.MakeXYWH(cx - 280 * ph, rim - 30 * ph, 560 * ph, 60 * ph), paint("#D7F0F2", (1 - ph) * 0.6, 3))
    # hands
    kh = S.k(S.at(p.get("hands_at", 0.2)), 0.6, ease_out, None)
    rub = math.sin((t - tw) * 9) * 26 if washing and t < tw + p.get("rub", 5.0) else 0.0
    hy = mix(300, 440, kh) + (60 if washing else 0) * clamp((t - tw) / 0.5)
    for sx in (-1, 1):
        c.save(); c.translate(cx + sx * (150 - 40 * clamp((t - tw) / 0.5) if washing else 150) + sx * rub, hy)
        c.rotate(sx * 18); c.scale(-sx, 1)
        icon(c, "hand", 0, 0, 300, a=kh, germs=p.get("germs", True), wet=washing, clean=clean)
        c.restore()
    if washing:
        rnd = random.Random(4)
        for j in range(10):
            ph = ((t - tw) * 1.3 + rnd.random()) % 1.0
            x = cx + rnd.uniform(-150, 150)
            circle(c, x, mix(hy + 120, rim - 10, ph), 6, "#BFE3EA", 0.8 * (1 - ph * 0.6))
    if p.get("label"):
        kl = S.k(S.at(p["label_at"]), 0.45, back, "ding")
        c.save(); pop_scale(c, cx + 520, rim + 120, kl)
        pill(c, cx + 520, rim + 120, p["label"], "black", 34, p.get("label_col", "#2F6F78"), WHITE, clamp(kl * 2), pad=26, track=2)
        c.restore()
    caps(c, S, p.get("caps"))
    notes(c, S, p.get("notes"))


# ---------------------------------------------------------------- linechart: a few points over time
def linechart(c, S):
    p = S.p
    t = S.t
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 140, 58, p.get("hl"))
    k0 = S.k(S.at(p.get("axes_at", 0.0)), 0.6, ease_out, None)
    CX0, CY0, CW, CH = 170, 220, 1580, 760
    card(c, CX0, CY0, CW, CH, k0, 18)
    X0, X1, Y0, Y1 = 330, 1640, 300, 820
    ymax = p.get("ymax", 20)
    for v in p.get("ticks", [0, 5, 10, 15, 20]):
        y = Y1 - (Y1 - Y0) * v / ymax
        line(c, X0, y, X1, y, "#D8CCB0", 2, k0)
        text(c, f"{v}%", X0 - 24, y, "black", 28, "#6B5A48", k0, "r")
    pts = p["points"]
    n = len(pts)
    xs = [X0 + 60 + (X1 - X0 - 120) * i / max(1, n - 1) for i in range(n)]
    ys = [Y1 - (Y1 - Y0) * pt["v"] / ymax for pt in pts]
    for i, pt in enumerate(pts):
        text(c, pt["label"], xs[i], Y1 + 44, "black", 30, "#3B3026", k0, track=2)
    if p.get("xsub"):
        text(c, p["xsub"], (X0 + X1) / 2, Y1 + 100, "semi", 28, "#6B5A48", k0)
    ref = p.get("ref")
    if ref:
        kr = S.k(S.at(ref["at"]), 0.6, ease_out, "swipe")
        y = Y1 - (Y1 - Y0) * ref["v"] / ymax
        pp = paint(ref.get("col", MUTED), kr, 4); pp.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
        c.drawLine(X0, y, X0 + (X1 - X0) * kr, y, pp)
        text(c, ref["label"], X1 - 10, y - 26, "black", 26, ref.get("col", MUTED), kr, "r", track=2)
    mk = p.get("marker")
    if mk:
        km = S.k(S.at(mk["at"]), 0.6, ease_out, "ding")
        i0 = int(mk["x"]); fr = mk["x"] - i0
        x = xs[i0] + (xs[min(n - 1, i0 + 1)] - xs[i0]) * fr
        if km > 0:
            rrect(c, x, Y0 - 10, X1 - x, Y1 - Y0 + 10, 0, mk.get("col", GREEN), 0.08 * km)
            pp = paint(mk.get("col", GREEN), km, 5); pp.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
            c.drawLine(x, Y1, x, Y1 - (Y1 - Y0 + 10) * km, pp)
            c.save(); pop_scale(c, x, Y0 - 34, km)
            pill(c, x, Y0 - 34, mk["label"], "black", 28, mk.get("col", GREEN), WHITE, clamp(km * 2), pad=22, track=2)
            c.restore()
    for i in range(1, n):
        ti = S.at(pts[i]["at"])
        ks = clamp((t - ti + 0.5) / 0.5) if t > ti - 0.5 else 0.0
        if ks > 0:
            col = pts[i].get("lcol", pts[i].get("col", RED))
            line(c, xs[i - 1], ys[i - 1], mix(xs[i - 1], xs[i], ks), mix(ys[i - 1], ys[i], ks), col, 8)
    for i, pt in enumerate(pts):
        ti = S.at(pt["at"])
        kp = S.k(ti, 0.4, back, "pop")
        if kp <= 0:
            continue
        col = pt.get("col", RED)
        c.save(); pop_scale(c, xs[i], ys[i], kp)
        circle(c, xs[i], ys[i], 18, col); circle(c, xs[i], ys[i], 8, WHITE)
        c.restore()
        up = pt.get("up", True)
        text(c, pt.get("show", f"{pt['v']}%"), xs[i], ys[i] + (-58 if up else 58), "anton", pt.get("size", 60), col, clamp(kp * 2))
    if p.get("note"):
        kn = S.k(S.at(p["note_at"]), 0.45, back, "ding")
        if kn > 0:
            c.save(); pop_scale(c, W / 2, 1035, kn)
            pill(c, W / 2, 1035, p["note"], "black", 30, p.get("note_col", INK), WHITE, clamp(kn * 2), pad=26, track=2)
            c.restore()


# ---------------------------------------------------------------- compare: two cards side by side, with a sign between
def compare(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 150, 62, p.get("hl"))
    for d, cx in ((p["left"], 560), (p["right"], 1360)):
        t0 = S.at(d["at"])
        k = S.k(t0, 0.5, back, "pop")
        if k <= 0:
            continue
        c.save(); pop_scale(c, cx, 560, k)
        card(c, cx - 330, 250, 660, 610, clamp(k * 2), 22)
        if d.get("icon"):
            icon(c, d["icon"], cx, 450, d.get("size", 260), **d.get("kw", {}))
        else:
            badge_col = d.get("col", INK)
            circle(c, cx, 445, 118, badge_col, 0.16)
            circle(c, cx, 445, 118, badge_col, 0.85, 6)
            badge_txt = (d.get("badge") or d.get("verdict") or d["title"]).split()[0][:10]
            text(c, badge_txt, cx, 445, "anton", 58, badge_col, 1.0)
        c.restore()
        a = clamp((S.t - t0 - 0.15) / 0.3)
        lines_ = wrap(d["title"], "black", 40, 560)
        for j, ln in enumerate(lines_):
            text(c, ln, cx, 650 + j * 52, "black", 40, INK, a, track=2)
        if d.get("sub"):
            text(c, d["sub"], cx, 650 + len(lines_) * 52 + 6, "semi", 30, MUTED, a)
        if d.get("verdict"):
            kv = S.k(S.at(d.get("verdict_at", d["at"])) + 0.2, 0.45, back, d.get("sfx", "ding"))
            if kv > 0:
                c.save(); pop_scale(c, cx, 930, kv)
                pill(c, cx, 930, d["verdict"], "black", 36, d.get("col", INK), WHITE, clamp(kv * 2), pad=30, track=2)
                c.restore()
    if p.get("mid"):
        km = S.k(S.at(p.get("mid_at", 0.0)), 0.45, back, "pop")
        if km > 0:
            c.save(); pop_scale(c, 960, 560, km)
            circle(c, 960, 560, 74, p.get("mid_col", RED))
            text(c, p["mid"], 960, 556, "black", 70 if len(p["mid"]) < 2 else 50, WHITE)
            c.restore()


# ---------------------------------------------------------------- stampicon: one big object, rung / crossed out / stamped
def stampicon(c, S):
    p = S.p
    t = S.t
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 150, 62, p.get("hl"))
    x, y, s = p.get("x", 960), p.get("y", 560), p.get("size", 420)
    ki = S.k(S.at(p.get("icon_at", 0.0)), 0.55, back, p.get("icon_sfx", "pop"))
    rot = 0.0
    ring0, ring1 = S.at(p.get("ring_at", 1e9)), S.at(p.get("ring_end", 1e9))
    if ring0 <= t < ring1:
        rot = math.sin((t - ring0) * 16) * 16
        for j in range(3):
            ph = ((t - ring0) * 1.6 + j / 3) % 1.0
            r = s * (0.45 + 0.5 * ph)
            for sgn in (-1, 1):
                c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), (0 if sgn > 0 else 180) - 35, 70, False,
                          paint(fg(S), (1 - ph) * 0.7, 6))
    if p.get("ring_at") is not None:
        rt = ring0
        while rt < ring1 and S.probe:
            S.k(rt, 0.2, ease, "bell")
            rt += 0.9
    if p.get("cut_at") is not None:
        tc = S.at(p["cut_at"])
        kc = S.k(tc, 0.5, ease_out, "swipe")
        if kc > 0:
            line(c, x - s * 0.55, y + s * 0.3, x - s * 0.55 + s * 1.1 * kc, y + s * 0.3 - s * 0.35 * kc, RED, 10, 0.9)
    c.save(); c.translate(x, y - s * 0.3); c.rotate(rot); c.translate(-x, -(y - s * 0.3))
    c.save(); pop_scale(c, x, y, ki)
    icon(c, p["icon"], x, y, s, a=clamp(ki * 2), **p.get("kw", {}))
    c.restore()
    c.restore()
    if p.get("cap"):
        kc = S.k(S.at(p.get("cap_at", 0.3)), 0.45, ease_out, None)
        text(c, p["cap"], x, y + s * 0.62, "black", 40, fg(S), kc, track=3)
    if p.get("x_at") is not None:
        kx = S.k(S.at(p["x_at"]), 0.35, back, "stamp")
        if kx > 0:
            r = s * 0.62
            c.save(); pop_scale(c, x, y, kx)
            circle(c, x, y, r, RED, clamp(kx * 2), 22)
            line(c, x - r * 0.7, y + r * 0.7, x + r * 0.7, y - r * 0.7, RED, 22, clamp(kx * 2))
            c.restore()
    if p.get("stamp"):
        ks = S.k(S.at(p["stamp_at"]), 0.28, ease_out, "stamp")
        stamp_box(c, p.get("stamp_x", x + 420), p.get("stamp_y", y + 260), p["stamp"], ks, p.get("stamp_col", RED), -8,
                  p.get("stamp_size", 70))
    notes(c, S, p.get("notes"))
    caps(c, S, p.get("caps"))


# ---------------------------------------------------------------- letter: a handwritten page being written, then sealed
def letter(c, S):
    p = S.p
    t = S.t
    k0 = S.k(0.0, 0.6, ease_out, "whoosh")
    cx, cy = p.get("x", 960), p.get("y", 525)
    c.save(); c.translate(cx, cy); c.rotate(-3 + 2 * (1 - k0)); c.translate(-cx, -cy)
    shadow_rrect(c, cx - 400, cy - 430, 800, 860, 6, k0, blur=26, strength=0.4)
    rrect(c, cx - 400, cy - 430, 800, 860, 6, PAPER_OLD, k0)
    rrect(c, cx - 380, cy - 410, 760, 820, 4, "#C9B48E", k0 * 0.6, 2)
    text(c, p.get("head", "OPEN LETTER"), cx, cy - 330, "anton", 70, "#2B2118", k0, track=2)
    if p.get("to"):
        text(c, p["to"], cx - 320, cy - 230, "serif_i", 40, "#3B2E25", k0, "l")
    w0, w1 = S.at(p.get("write_at", 0.4)), S.at(p.get("write_end", 4.0))
    fw = clamp((t - w0) / max(0.1, w1 - w0))
    n = 9
    rnd = random.Random(9)
    for i in range(n):
        y = cy - 150 + i * 56
        L = 640 - (rnd.random() * 160 if i % 3 == 2 else rnd.random() * 40)
        kf = clamp(fw * n - i)
        if kf <= 0:
            break
        pth = skia.Path(); pth.moveTo(cx - 320, y)
        steps = int(60 * kf)
        for j in range(1, steps + 1):
            xx = cx - 320 + L * j / 60
            pth.lineTo(xx, y + math.sin(j * 1.7 + i) * 6 + math.sin(j * 0.6) * 3)
        c.drawPath(pth, paint("#2B2118", 0.85, 3.2))
    hl = p.get("hl_line")
    if hl:
        kh = S.k(S.at(hl["at"]), 0.6, ease_out, "swipe")
        y = cy - 150 + hl.get("row", 4) * 56
        if kh > 0:
            rrect(c, cx - 330, y - 24, 660 * kh, 48, 6, RED, 0.25)
            text(c, hl["text"], cx, y, "black", 34, "#7A1610", clamp((t - S.at(hl["at"]) - 0.3) / 0.3), track=2)
    ks = S.k(S.at(p.get("sign_at", w1)), 0.6, ease_out, None)
    text(c, p.get("sign", "Semmelweis"), cx + 300, cy + 360, "serif_i", 54, "#2B2118", ks, "r")
    kw = S.k(S.at(p.get("seal_at", 1e9)), 0.35, back, "stamp")
    if kw > 0:
        c.save(); pop_scale(c, cx - 250, cy + 340, kw)
        circle(c, cx - 250, cy + 340, 62, "#A3231B"); circle(c, cx - 250, cy + 340, 44, "#7E1812", 1, 4)
        text(c, p.get("seal", "IS"), cx - 250, cy + 338, "anton", 46, "#E7B9A8")
        c.restore()
    c.restore()
    notes(c, S, p.get("notes"))
    caps(c, S, p.get("caps"))


# ---------------------------------------------------------------- journey: an old map, from one city to another
def journey(c, S):
    p = S.p
    t = S.t
    k0 = S.k(0.0, 0.6, ease_out, "whoosh")
    X0, Y0, WW, HH = 170, 200, 1580, 760
    card(c, X0, Y0, WW, HH, k0, 14)
    rrect(c, X0 + 16, Y0 + 16, WW - 32, HH - 32, 6, "#B9A47E", k0 * 0.7, 2)
    river = skia.Path(); river.moveTo(X0 + 20, 430)
    river.cubicTo(500, 380, 650, 470, 820, 470); river.cubicTo(1000, 470, 1100, 560, 1300, 600)
    river.cubicTo(1400, 620, 1440, 700, 1450, 940)
    c.drawPath(river, paint("#8FB3C4", k0 * 0.9, 16))
    if p.get("river"):
        text(c, p["river"], 1030, 470, "serif_i", 36, "#4F7F96", k0)
    for cty in p["cities"]:
        kc = S.k(S.at(cty["at"]), 0.45, back, "pop")
        if kc <= 0:
            continue
        x, y = cty["x"], cty["y"]
        c.save(); pop_scale(c, x, y, kc)
        circle(c, x, y, 22, cty.get("col", RED)); circle(c, x, y, 9, WHITE)
        c.restore()
        text(c, cty["name"], x + cty.get("dx", 0), y - 62, "anton", 64, INK, clamp(kc * 2))
        if cty.get("sub"):
            text(c, cty["sub"], x + cty.get("dx", 0), y + 56, "black", 26, "#6B5A48", clamp(kc * 2), track=3)
    tr = p.get("travel")
    if tr:
        kt = S.k(S.at(tr["at"]), 1.4, ease, "whoosh")
        a_, b_ = p["cities"][tr["a"]], p["cities"][tr["b"]]
        arrow(c, a_["x"] + 30, a_["y"] - 20, b_["x"] - 30, b_["y"] - 20, kt, "#5A4636", 7, head=28, dash=18, curve=-0.25)
    notes(c, S, p.get("notes"))
    caps(c, S, p.get("caps"))


# ---------------------------------------------------------------- gate: an iron gate closing in front of a dark building
def gate(c, S):
    p = S.p
    t = S.t
    k0 = 1.0 if p.get("still") else S.k(0.0, 0.9, ease_out, "whoosh")
    circle(c, 1580, 220, 50, "#E9DCC0", 0.7 * k0)
    bl = "#0B0806"
    rrect(c, 360, 380, 1200, 560, 0, "#1E1712", k0)
    rrect(c, 840, 250, 240, 140, 0, "#1E1712", k0)
    pth = skia.Path(); pth.moveTo(820, 252); pth.lineTo(960, 170); pth.lineTo(1100, 252); pth.close()
    c.drawPath(pth, paint("#1E1712", k0))
    for r in range(2):
        for q in range(8):
            x = 420 + q * 145
            lit = (q * 3 + r) % 5 == 0
            rrect(c, x, 450 + r * 170, 50, 90, 3, "#C98A3E" if lit else "#2A211A", k0 * (0.5 + 0.2 * math.sin(t * 2 + q) if lit else 1))
            for b in range(1, 4):
                line(c, x + b * 12.5, 450 + r * 170, x + b * 12.5, 540 + r * 170, bl, 3, k0)
    rrect(c, 0, 940, W, 200, 0, "#0F0B07", k0)
    kc = S.k(S.at(p.get("close_at", 1e9)), 1.1, ease, None)
    S.k(S.at(p.get("close_at", 1e9)) + 1.0, 0.2, ease, "clang")
    sx = mix(0.18, 1.0, kc)
    for side in (-1, 1):
        c.save(); c.translate(960 + side * 330, 0); c.scale(sx, 1)
        for j in range(10):
            x = -side * (16 + j * 32)
            line(c, x, 520, x, 980, bl, 9, k0)
            sp = skia.Path(); sp.moveTo(x - 9, 520); sp.lineTo(x, 494); sp.lineTo(x + 9, 520); sp.close()
            c.drawPath(sp, paint(bl, k0))
        for yy in (560, 900):
            line(c, 0, yy, -side * 330, yy, bl, 10, k0)
        c.restore()
    for x in (630, 1290):
        rrect(c, x - 22, 470, 44, 520, 4, bl, k0)
        circle(c, x, 462, 26, bl, k0)
    for x in range(0, 610, 36):
        line(c, x, 640, x, 990, bl, 7, k0)
    for x in range(1312, W, 36):
        line(c, x, 640, x, 990, bl, 7, k0)
    line(c, 0, 660, 610, 660, bl, 8, k0); line(c, 1312, 660, W, 660, bl, 8, k0)
    caps(c, S, p.get("caps"))
    notes(c, S, p.get("notes"))


DOC = {
    "hospital": hospital, "ward": ward, "clinics": clinics, "portrait": portrait, "basin": basin,
    "linechart": linechart, "compare": compare, "stampicon": stampicon, "letter": letter, "journey": journey,
    "gate": gate,
}


# ================================================================ added for The Forgotten Lab #2 (HeLa)
from icons_doc import draw_bust_woman, draw_cell  # noqa: E402


# ---------------------------------------------------------------- portrait_w: the portrait scene with a woman's silhouette
def portrait_w(c, S):
    """Same as portrait (same settings), but the bust is a generic woman's silhouette."""
    global draw_bust
    keep = draw_bust
    draw_bust = lambda cc, x, y, s, a=1.0, **kw: draw_bust_woman(cc, x, y, s, a=a)  # noqa: E731
    try:
        portrait(c, S)
    finally:
        draw_bust = keep


# ---------------------------------------------------------------- culture: a microscope field where cells divide (or die)
def culture(c, S):
    """A round microscope field. n0 cells at the start; from `at`, they double every `step` seconds up to `max`.
    die_at: all cells fade and shrink (a sample that failed). takeover_at: cells start in another colour and
    turn into HeLa colour one by one (over `takeover_span` s). count: text under the field, e.g. "{n} CELLS"."""
    p = S.p
    t = S.t
    k0 = 1.0 if p.get("still") else S.k(0.0, 0.7, ease_out, "whoosh")
    cx, cy, R = p.get("x", 960), p.get("y", 545), p.get("r", 360)
    # the eyepiece: dark rim, warm lit field
    circle(c, cx, cy + 14, R + 40, "#000000", 0.25 * k0)
    circle(c, cx, cy, R + 34, "#2A2119", k0)
    circle(c, cx, cy, R + 34, "#8A6A2A", k0, 3)
    g = skia.GradientShader.MakeRadial(skia.Point(cx, cy - R * 0.2), R * 1.15,
                                       [skia.Color4f(0.98, 0.94, 0.86, k0), skia.Color4f(0.82, 0.74, 0.58, k0)])
    c.drawCircle(cx, cy, R, skia.Paint(Shader=g, AntiAlias=True))
    c.save(); pth = skia.Path(); pth.addCircle(cx, cy, R); c.clipPath(pth, doAntiAlias=True)
    for j in range(1, 4):                                     # faint grid of the counting chamber
        for s_ in (-1, 1):
            line(c, cx + s_ * j * R / 4, cy - R, cx + s_ * j * R / 4, cy + R, "#B9A47E", 1.5, 0.35 * k0)
            line(c, cx - R, cy + s_ * j * R / 4, cx + R, cy + s_ * j * R / 4, "#B9A47E", 1.5, 0.35 * k0)
    mx = p.get("max", 64)
    n0 = p.get("n0", 1)
    rnd = random.Random(p.get("seed", 7))
    pos = []
    for i in range(mx):
        rr = R * 0.84 * math.sqrt((i + 0.5) / mx)
        th = i * 2.39996 + rnd.uniform(-0.15, 0.15)
        pos.append((cx + math.cos(th) * rr, cy + math.sin(th) * rr))
    if p.get("pos"):                                           # fixed cell places (offsets from the centre)
        pos = [(cx + dx, cy + dy) for dx, dy in p["pos"]][:mx]
    cr = p.get("cell_r", R * 0.84 * math.sqrt(1 / mx) * 0.95)
    t0 = S.at(p.get("at", 1e9))
    step = p.get("step", 1.2)
    born = [0.0] * mx                                          # time each cell appears (n0 at 0)
    parent = list(range(mx))
    n, gen = n0, 0
    while n < mx and t0 < 1e8:
        tg = t0 + gen * step
        S.k(tg, 0.6, ease_out, "pop")
        for i in range(n, min(mx, 2 * n)):
            born[i] = tg
            parent[i] = i - n
        n *= 2; gen += 1
    for i in range(n0, mx):
        if t0 >= 1e8:
            born[i] = 1e9
    td = S.at(p.get("die_at", 1e9))
    kd = clamp((t - td) / 1.6) if t >= td else 0.0
    if p.get("die_at") is not None:
        S.k(td, 0.4, ease, "thud")
    tt = S.at(p.get("takeover_at", 1e9))
    span = p.get("takeover_span", 3.0)
    if p.get("takeover_at") is not None:
        S.ticks(tt, tt + span)
    other = p.get("other_col", "#8FB0C8")
    trnd = random.Random(11)
    alive = 0
    for i in range(mx):
        if i >= n0 and t < born[i]:
            continue
        kb = 1.0 if i < n0 else ease_out((t - born[i]) / 0.6)
        if kd > 0 and t >= td and i >= n0 and born[i] > td:
            continue
        alive += 1
        px_, py_ = pos[parent[i]] if i >= n0 else pos[i]
        x = mix(px_, pos[i][0], kb) + math.sin(t * 0.9 + i * 1.3) * cr * 0.06
        y = mix(py_, pos[i][1], kb) + math.cos(t * 0.8 + i * 0.7) * cr * 0.06
        r = cr * mix(0.55, 1.0, kb) * (1 + 0.04 * math.sin(t * 2 + i)) * mix(1.0, 0.6, kd)
        if p.get("takeover_at") is not None:
            ft = clamp((t - (tt + trnd.random() * span)) / 0.4)
            col = blend_hex(other, CYTO_C, ft)
            nuc = blend_hex("#3E5F7A", NUC_C, ft)
            edge = blend_hex("#4F6E86", EDGE_C, ft)
        else:
            col, nuc, edge = CYTO_C, NUC_C, EDGE_C
        if kd > 0:
            col, nuc, edge = blend_hex(col, "#9A9286", kd), blend_hex(nuc, "#6E675E", kd), blend_hex(edge, "#6E675E", kd)
        draw_cell(c, x, y, r, k0 * mix(1.0, 0.45, kd), col=col, edge=edge, nuc=nuc)
    c.restore()
    vg = skia.GradientShader.MakeRadial(skia.Point(cx, cy), R, [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0),
                                                                skia.Color4f(0.1, 0.06, 0.02, 0.45 * k0)], [0, 0.78, 1])
    c.drawCircle(cx, cy, R, skia.Paint(Shader=vg, AntiAlias=True))
    if p.get("count"):
        kc = S.k(S.at(p.get("count_at", p.get("at", 0.3))), 0.4, ease_out, None)
        text(c, p["count"].format(n=alive, g=gen), cx, cy + R + 78, "black", 40, fg(S), kc, track=4)
    if p.get("side"):                                          # labels left / right of the field
        for sd in p["side"]:
            ks = S.k(S.at(sd["at"]), 0.45, back, "pop")
            if ks > 0:
                sx = sd.get("x", cx - R - 300 if sd.get("left", True) else cx + R + 300)
                c.save(); pop_scale(c, sx, sd.get("y", cy), ks)
                pill(c, sx, sd.get("y", cy), sd["text"], "black", sd.get("size", 32), sd.get("col", INK), WHITE,
                     clamp(ks * 2), pad=26, track=2)
                c.restore()
    caps(c, S, p.get("caps"))
    notes(c, S, p.get("notes"))


CYTO_C, NUC_C, EDGE_C = "#D98C9A", "#6B3A7A", "#8E4A5C"


def blend_hex(a, b, k):
    from draw import blend
    return blend(a, b, k)


# ---------------------------------------------------------------- spread: one source, many labs around it
def spread(c, S):
    """A centre icon with satellites appearing around it on an ellipse, joined by dashed lines.
    items: dict(icon, label, at) - or labs=N plain microscopes from `at`, one every `step` s."""
    p = S.p
    t = S.t
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 140, 60, p.get("hl"))
    cx, cy = p.get("x", 960), p.get("y", 575)
    rx, ry = p.get("rx", 640), p.get("ry", 320)
    items = p.get("items")
    if not items:
        t0, st = S.at(p.get("at", 0.5)), p.get("step", 0.25)
        items = [dict(icon=p.get("lab_icon", "microscope"), at=t0 + i * st) for i in range(p.get("labs", 12))]
    n = len(items)
    kc = S.k(S.at(p.get("center_at", 0.0)), 0.55, back, "pop")
    for i, it in enumerate(items):
        ang = -math.pi / 2 + i / n * math.tau + p.get("rot", 0.0)
        x, y = cx + math.cos(ang) * rx, cy + math.sin(ang) * ry
        ti = S.at(it["at"])
        kl = S.k(ti, 0.5, ease_out, None)
        if kl > 0:
            pp = paint(GOLD, 0.8 * kl, 4); pp.setPathEffect(skia.DashPathEffect.Make([14, 12], -t * 30))
            c.drawLine(cx, cy, mix(cx, x, kl), mix(cy, y, kl), pp)
            f = (t * 0.5 + i * 0.37) % 1.0
            if kl >= 1:
                draw_cell(c, mix(cx, x, f), mix(cy, y, f), 13, math.sin(f * math.pi))
        ks = S.k(ti + 0.35, 0.45, back, "pop" if i < 16 else None)
        if ks > 0:
            c.save(); pop_scale(c, x, y, ks)
            circle(c, x, y + 6, 74, "#000000", 0.18)
            circle(c, x, y, 74, PAPER_OLD)
            circle(c, x, y, 74, it.get("col", "#8A6A2A"), 1, 5)
            icon(c, it["icon"], x, y, it.get("size", 108), **it.get("kw", {}))
            c.restore()
            if it.get("label"):
                ly = y + (110 if y >= cy - 10 else -110)
                text(c, it["label"], x, ly, "black", it.get("lsize", 30), fg(S), clamp((t - ti - 0.5) / 0.3), track=2)
    if kc > 0:
        c.save(); pop_scale(c, cx, cy, kc)
        g = skia.GradientShader.MakeRadial(skia.Point(cx, cy), 230, [skia.Color4f(0.95, 0.72, 0.35, 0.35), skia.Color4f(0, 0, 0, 0)])
        c.drawCircle(cx, cy, 230, skia.Paint(Shader=g))
        circle(c, cx, cy, 120, PAPER_OLD)
        circle(c, cx, cy, 120, GOLD, 1, 7)
        icon(c, p.get("center", "flask"), cx, cy, p.get("center_size", 170), **p.get("center_kw", {}))
        c.restore()
        if p.get("center_label"):
            pill(c, cx, cy + 160, p["center_label"], "black", 28, RED, WHITE, clamp(kc * 2), pad=22, track=2)
    caps(c, S, p.get("caps"))
    notes(c, S, p.get("notes"))


DOC.update({"portrait_w": portrait_w, "culture": culture, "spread": spread})
