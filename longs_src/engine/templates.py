"""Scene templates for the long-video explainer engine.

Every template is draw(c, S) with S the Scene: S.t = time in the scene, S.dur, S.p = the scene's params,
S.at(x) = time of a trigger (a word of the narration, or seconds), S.k(t0, d, fn, sfx) = animation progress
that also registers a sound effect at t0.
"""
from __future__ import annotations

import math

import skia

import draw as _D
from draw import (W, H, INK, MUTED, RED, BLUE, GREEN, GOLD, ORANGE, WHITE, PAPER, LINE, NIGHT,
                  arrow, back, blend, card, circle, clamp, ease, ease_out, highlight_text, icon, line,
                  mix, paint, pill, rrect, shadow_rrect, text, text_w, wrap)


def fmt(v, dec=0, prefix="", suffix=""):
    s = f"{v:,.{dec}f}"
    return f"{prefix}{s}{suffix}"


def pop_scale(c, x, y, k):
    s = max(0.001, k)
    c.translate(x, y); c.scale(s, s); c.translate(-x, -y)


def fg(S):
    return WHITE if S.dark else INK


def sub(S):
    return "#9AA3B5" if S.dark else MUTED


def title_top(c, S, s, at=0.0, y=170, size=64, hl=None):
    k = S.k(S.at(at), 0.5, ease_out, "whoosh")
    if hl:
        highlight_text(c, s, W / 2, y - 30 * (1 - k), "anton", size, fg(S), hl, a=k)
    else:
        text(c, s, W / 2, y - 30 * (1 - k), "anton", size, fg(S), a=k, track=1.0)


# ---------------------------------------------------------------- tag: an item with a swinging price tag
def tag(c, S):
    p = S.p
    t = S.t
    ki = S.k(0.0, 0.55, back, "pop")
    c.save(); pop_scale(c, 720, 560, ki)
    icon(c, p["item"], 720, 560, 470, a=clamp(ki * 2))
    c.restore()
    t0 = S.at(p.get("at", 0.6))
    kt = S.k(t0, 0.5, back, "ding")
    if kt > 0:
        sw = math.sin((t - t0) * 6) * math.exp(-(t - t0) * 2.0) * 10
        c.save(); c.translate(1300, 210); c.rotate(sw); c.scale(kt, kt)
        line(c, 0, -60, 0, 52, sub(S), 4)
        tw_ = max(420, text_w(p["price"], "anton", 150) + 120)
        shadow_rrect(c, -tw_ / 2, 40, tw_, 250, 30, strength=0.35)
        pth = skia.Path()
        pth.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-tw_ / 2, 40, tw_, 250), 30, 30))
        c.drawPath(pth, paint(GOLD))
        c.drawPath(pth, paint(INK, 1, 5))
        circle(c, 0, 72, 13, PAPER if not S.dark else NIGHT); circle(c, 0, 72, 13, INK, 1, 4)
        text(c, p["price"], 0, 180, "anton", 150, INK)
        c.restore()
    if p.get("stamp"):
        ts = S.at(p.get("stamp_at", t0 + 1.2))
        ks = S.k(ts, 0.28, ease_out, "stamp")
        if ks > 0:
            sc = mix(2.2, 1.0, ks)
            c.save(); c.translate(1300, 690); c.rotate(-8); c.scale(sc, sc)
            w = text_w(p["stamp"], "anton", 84, 2) + 60
            rrect(c, -w / 2, -62, w, 124, 14, RED, ks * 0.12)
            rrect(c, -w / 2, -62, w, 124, 14, RED, ks, 8)
            text(c, p["stamp"], 0, 0, "anton", 84, RED, ks, track=2)
            c.restore()
    if p.get("top"):
        title_top(c, S, p["top"], p.get("top_at", 0.0), 150, 56)


# ---------------------------------------------------------------- badges: a row of big numbers with labels
def badges(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 200, 70, p.get("hl"))
    items = p["items"]
    n = len(items)
    gap = 560 if n == 2 else 480
    x0 = W / 2 - gap * (n - 1) / 2
    for i, it in enumerate(items):
        k = S.k(S.at(it["at"]), 0.5, back, "pop")
        if k <= 0:
            continue
        x, y = x0 + gap * i, 590
        c.save(); pop_scale(c, x, y, k)
        col = it.get("col", RED)
        circle(c, x, y + 10, 200, "#000000", 0.08)
        circle(c, x, y, 200, col)
        circle(c, x, y, 176, WHITE, 0.25, 4)
        text(c, it["v"], x, y - 18, "anton", 150, WHITE)
        text(c, it.get("small", ""), x, y + 92, "black", 30, WHITE, 0.9, track=3)
        c.restore()
        a = clamp((S.t - S.at(it["at"]) - 0.2) / 0.3)
        text(c, it["label"], x, y + 290, "black", 44, fg(S), a, track=2)
        if it.get("sub"):
            text(c, it["sub"], x, y + 345, "semi", 32, sub(S), a)


# ---------------------------------------------------------------- counter: one big number counting up
def counter(c, S):
    p = S.p
    t0 = S.at(p.get("at", 0.2))
    dc = p.get("count", 1.3)
    k = S.k(t0, 0.45, back, "pop")
    S.ticks(t0, t0 + dc)
    v = p["value"] * ease_out((S.t - t0) / dc)
    if S.t >= t0 + dc:
        S.k(t0 + dc, 0.3, ease, "ding")
    y = 560 if p.get("icon") else 500
    if p.get("icon"):
        ki = S.k(0.0, 0.5, back, None)
        c.save(); pop_scale(c, W / 2, 300, ki)
        icon(c, p["icon"], W / 2, 300, 230, a=clamp(ki * 2))
        c.restore()
    s = p.get("show") if (p.get("show") and S.t >= t0 + dc) else fmt(v, p.get("dec", 0), p.get("prefix", ""), p.get("suffix", ""))
    c.save(); pop_scale(c, W / 2, y, k)
    col = p.get("col", GREEN)
    text(c, s, W / 2, y, "anton", p.get("size", 230), col, clamp(k * 2), shadow=8 if not S.dark else 0)
    c.restore()
    a = clamp((S.t - t0 - 0.3) / 0.35)
    text(c, p.get("label", ""), W / 2, y + 175, "black", 50, fg(S), a, track=4)
    if p.get("sub"):
        text(c, p["sub"], W / 2, y + 240, "semi", 34, sub(S), a)


# ---------------------------------------------------------------- reveal: the membership card rising out of the dark
def reveal(c, S):
    p = S.p
    t = S.t
    t0 = S.at(p.get("at", 0.0))
    k = S.k(t0, 1.0, ease_out, "riser")
    if k > 0:
        g = skia.GradientShader.MakeRadial(skia.Point(W / 2, 560), 520, [skia.Color4f(0.12, 0.37, 0.75, 0.55 * k), skia.Color4f(0, 0, 0, 0)])
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
        c.save(); c.translate(W / 2, mix(900, 560, k)); c.rotate(mix(-14, -6, k) + math.sin(t * 1.3) * 1.5)
        icon(c, "card", 0, 0, 640, a=k, tier=p.get("tier", "GOLD STAR"))
        c.restore()
        for i in range(14):
            ang = i / 14 * math.tau + t * 0.3
            r = 380 + 30 * math.sin(t * 2 + i)
            circle(c, W / 2 + math.cos(ang) * r, 560 + math.sin(ang) * r * 0.55, 3 + 2 * math.sin(i), GOLD, 0.5 * k)
    for key, y in (("line1", 160), ("line2", 940)):
        if p.get(key):
            kk = S.k(S.at(p.get(key + "_at", 0.0)), 0.45, ease_out, "whoosh")
            text(c, p[key], W / 2, y, "anton", 76, WHITE, kk, track=3)


# ---------------------------------------------------------------- title: the episode title card
def title(c, S):
    p = S.p
    k0 = S.k(0.0, 0.5, ease_out, "boom")
    text(c, p.get("kicker", ""), W / 2, 300, "black", 34, RED, k0, track=8)
    for i, ln in enumerate(p["heads"]):
        k = S.k(0.15 + i * 0.25, 0.5, back, None)
        c.save(); pop_scale(c, W / 2, 470 + i * 170, k)
        highlight_text(c, ln, W / 2, 470 + i * 170, "anton", p.get("size", 150), fg(S), p.get("hl", {}), a=clamp(k * 2))
        c.restore()
    if p.get("portrait"):
        from icons_doc import draw_bust
        ki = S.k(0.6, 0.8, ease_out, "pop")
        draw_bust(c, W / 2, 885, p.get("portrait_size", 260) * mix(0.9, 1.0, ki), a=ki, beard=p.get("beard", "whiskers"))
    elif p.get("icon"):
        ki = S.k(0.6, 0.6, back, "pop")
        c.save(); c.translate(W / 2, 860); c.rotate(-6 + math.sin(S.t * 1.5) * 2)
        icon(c, p["icon"], 0, 0, 300 * ki, a=clamp(ki * 2), tier=p.get("tier"))
        c.restore()


# ---------------------------------------------------------------- hbars: horizontal bars
def hbars(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    rows = p["rows"]
    mx = max(r["v"] for r in rows)
    x0, x1 = 260, 1660
    y0 = 380 if len(rows) == 2 else 330
    gap = 230 if len(rows) == 2 else 190
    for i, r in enumerate(rows):
        t0 = S.at(r["at"])
        k = S.k(t0, 0.9, ease_out, "swipe")
        y = y0 + i * gap
        a = clamp((S.t - t0) / 0.25)
        text(c, r["label"], x0, y - 62, "black", 38, fg(S), a, "l", track=2)
        rrect(c, x0, y - 30, x1 - x0, 70, 35, LINE if not S.dark else "#263044", a)
        w = max(70, (x1 - x0) * r["v"] / mx) * k
        if w > 0:
            rrect(c, x0, y - 30, w, 70, 35, r.get("col", BLUE), a)
        show = r.get("show", "")
        tx = x0 + w + 24
        inside = (x0 + w) > x1 - 420
        text(c, show, (x0 + w - 30) if inside else tx, y + 5, "anton", 60, WHITE if inside else fg(S),
             clamp((S.t - t0 - 0.5) / 0.3), "r" if inside else "l")
    if p.get("note"):
        t0 = S.at(p["note_at"])
        k = S.k(t0, 0.45, back, "ding")
        if k > 0:
            c.save(); pop_scale(c, W / 2, 900, k)
            w = text_w(p["note"], "anton", 86, 1) + 90
            shadow_rrect(c, W / 2 - w / 2, 900 - 70, w, 140, 26)
            rrect(c, W / 2 - w / 2, 900 - 70, w, 140, 26, p.get("note_col", GREEN))
            text(c, p["note"], W / 2, 900, "anton", 86, WHITE, track=1)
            c.restore()


# ---------------------------------------------------------------- vbars: vertical bars side by side
def vbars(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 150, 60, p.get("hl"))
    rows = p["rows"]
    mx = p.get("max", max(r["v"] for r in rows))
    n = len(rows)
    gap = 460
    xs = [W / 2 - gap * (n - 1) / 2 + gap * i for i in range(n)]
    base, top = 880, 300
    line(c, xs[0] - 260, base, xs[-1] + 260, base, fg(S), 5)
    for x, r in zip(xs, rows):
        t0 = S.at(r["at"])
        k = S.k(t0, 0.9, ease_out, "swipe")
        h = (base - top) * r["v"] / mx * k
        a = clamp((S.t - t0) / 0.2)
        if h > 0:
            rrect(c, x - 120, base - h, 240, h, 18, r.get("col", BLUE), a)
            rrect(c, x - 120, base - h, 240, 26, 13, WHITE, 0.18 * a)
        text(c, r.get("show", ""), x, base - h - 70, "anton", 100, r.get("col", BLUE), clamp((S.t - t0 - 0.5) / 0.3))
        text(c, r["label"], x, base + 60, "black", 42, fg(S), a, track=2)
        if r.get("sub"):
            text(c, r["sub"], x, base + 110, "semi", 30, sub(S), a)
    if p.get("note"):
        kn = S.k(S.at(p["note_at"]), 0.45, ease_out, "pop")
        text(c, p["note"], W / 2, 1000, "semi", 34, sub(S), kn)


# ---------------------------------------------------------------- icons_row: a row of icons with labels
def icons_row(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 190, 66, p.get("hl"))
    items = p["items"]
    n = len(items)
    gap = min(440, 1500 / max(1, n - 1)) if n > 1 else 0
    x0 = W / 2 - gap * (n - 1) / 2
    for i, it in enumerate(items):
        t0 = S.at(it["at"])
        k = S.k(t0, 0.5, back, "pop")
        x, y = x0 + gap * i, 520
        if k <= 0:
            continue
        card(c, x - 180, y - 190, 360, 470, clamp(k * 2), border=it.get("border"))
        c.save(); pop_scale(c, x, y - 30, k)
        icon(c, it["icon"], x, y - 30, 230, **it.get("kw", {}))
        c.restore()
        a = clamp((S.t - t0 - 0.15) / 0.3)
        text(c, it["label"], x, y + 160, "black", it.get("lsize", 40), INK, a, track=2)
        if it.get("sub"):
            text(c, it["sub"], x, y + 215, "semi", 30, MUTED, a)
    if p.get("footer"):
        kf = S.k(S.at(p["footer_at"]), 0.45, back, "ding")
        c.save(); pop_scale(c, W / 2, 930, kf)
        highlight_text(c, p["footer"], W / 2, 930, "anton", 80, fg(S), p.get("footer_hl", {}), a=clamp(kf * 2))
        c.restore()


# ---------------------------------------------------------------- chapter: part number + title on a sliding band
def chapter(c, S):
    p = S.p
    k = S.k(0.0, 0.6, ease_out, "boom")
    band, ink = ("#E9DFC9", INK) if S.dark else (INK, WHITE)
    text(c, f"{p['num']:02d}", W - 160, 520, "anton", 620, WHITE if S.dark else INK, 0.05 * k, "r")
    bw = 1400 * k
    rrect(c, W / 2 - 700, 470, bw, 190, 0, band)
    rrect(c, W / 2 - 700, 470, 26 * k, 190, 0, RED)
    kt = S.k(0.25, 0.5, ease_out, None)
    text(c, p.get("label", f"PART {p['num']}"), W / 2 - 640, 420 - 20 * (1 - kt), "black", 40, RED, kt, "l", track=8)
    base_sz = p.get("size", 120)
    max_w = 1260
    measured = text_w(p["title"], "anton", base_sz, track=2)
    fit_sz = min(base_sz, base_sz * max_w / max(1.0, measured))
    text(c, p["title"], W / 2 - 640 + 60 * (1 - kt), 568, "anton", fit_sz, ink, kt, "l", track=2)


# ---------------------------------------------------------------- cards2: membership cards side by side
def cards2(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    items = p["items"]
    xs = [W / 2 - 420, W / 2 + 420] if len(items) == 2 else [W / 2]
    for x, it in zip(xs, items):
        t0 = S.at(it["at"])
        k = S.k(t0, 0.55, back, "pop")
        if k <= 0:
            continue
        c.save(); c.translate(x, 520); c.rotate(mix(-20, -4, k) + math.sin(S.t * 1.2 + x) * 1.2); c.scale(k, k)
        icon(c, "card", 0, 0, 560, col=it.get("col", BLUE), tier=it.get("tier"))
        c.restore()
        a = clamp((S.t - t0 - 0.2) / 0.3)
        text(c, it["name"], x, 790, "black", 44, fg(S), a, track=3)
        kp = S.k(S.at(it.get("price_at", it["at"])) + 0.3, 0.45, back, "ding")
        if kp > 0:
            c.save(); pop_scale(c, x, 900, kp)
            pill(c, x, 900, it["price"], "anton", 70, it.get("col", BLUE), WHITE, pad=40, track=1)
            c.restore()


# ---------------------------------------------------------------- share: 100% bars split into parts
def share(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 160, 62, p.get("hl"))
    rows = p["rows"]
    x0, x1 = 200, 1720
    for i, r in enumerate(rows):
        y = (420 if len(rows) == 1 else 330 + i * 450)
        t0 = S.at(r["at"])
        k = S.k(t0, 0.5, ease_out, "swipe")
        if k <= 0:
            continue
        text(c, r["title"], x0, y - 90, "black", 40, fg(S), k, "l", track=2)
        if r.get("total"):
            text(c, r["total"], x1, y - 90, "anton", 52, fg(S), k, "r")
        rrect(c, x0, y - 50, x1 - x0, 110, 20, LINE if not S.dark else "#263044", k)
        xx = x0
        for j, sg in enumerate(r["segs"]):
            ts = S.at(sg.get("at", r["at"]))
            ks = S.k(ts, 0.8, ease_out, "swipe" if j else None)
            w = (x1 - x0) * sg["frac"] * ks
            if w > 1:
                c.save()
                c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y - 50, x1 - x0, 110), 20, 20), doAntiAlias=True)
                c.drawRect(skia.Rect.MakeXYWH(xx, y - 50, w, 110), paint(sg["col"]))
                c.restore()
                al = clamp((S.t - ts - 0.4) / 0.3)
                lx = xx + (x1 - x0) * sg["frac"] / 2
                if sg["frac"] > 0.18:
                    text(c, sg.get("show", ""), lx, y + 5, "anton", 64, WHITE, al)
                    text(c, sg["label"], lx, y + 105, "black", 32, fg(S), al, track=2)
                else:
                    tx = xx + w / 2
                    arrow(c, tx, y + 170, tx, y + 72, al, sg["col"], 6, head=22)
                    text(c, sg.get("show", ""), tx, y + 215, "anton", 64, sg["col"], al)
                    text(c, sg["label"], tx, y + 270, "black", 28, fg(S), al, track=2)
            xx += (x1 - x0) * sg["frac"]
    if p.get("note"):
        kn = S.k(S.at(p["note_at"]), 0.45, back, "ding")
        if kn > 0:
            c.save(); pop_scale(c, W / 2, 980, kn)
            highlight_text(c, p["note"], W / 2, 980, "anton", 70, fg(S), p.get("note_hl", {}), a=clamp(kn * 2))
            c.restore()


# ---------------------------------------------------------------- flow: boxes / icons joined by arrows
def flow(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    nodes = p["nodes"]
    n = len(nodes)
    gap = 1500 / max(1, n - 1)
    pos = []
    for i, nd in enumerate(nodes):
        pos.append((nd.get("x", 210 + gap * i if n > 1 else W / 2), nd.get("y", 540)))
    for e in p.get("edges", []):
        a_, b_ = e["a"], e["b"]
        t0 = S.at(e.get("at", nodes[b_]["at"]))
        k = S.k(t0, 0.6, ease_out, "swipe")
        (xa, ya), (xb, yb) = pos[a_], pos[b_]
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        r0 = e.get("pad", 170)
        arrow(c, xa + ux * r0, ya + uy * r0, xb - ux * r0, yb - uy * r0, k, e.get("col", INK if not S.dark else WHITE), 8,
              curve=e.get("curve", 0.0), dash=e.get("dash", 0))
        if e.get("label"):
            al = clamp((S.t - t0 - 0.4) / 0.3)
            cv = e.get("curve", 0.0)
            if cv:
                px_, py_ = -dy / L, dx / L                       # the side the arc bends to
                off = 0.5 * cv * L + 55 * (1 if cv > 0 else -1)
                mx_, my_ = (xa + xb) / 2 + px_ * off, (ya + yb) / 2 + py_ * off
            else:
                mx_, my_ = (xa + xb) / 2, (ya + yb) / 2 - 60
            pill(c, mx_, my_ + e.get("ly", 0), e["label"], "black", 28, e.get("col", INK), WHITE, al, track=2)
        if e.get("dots") and k >= 1:
            for d in range(3):
                f = ((S.t * 0.6 + d / 3) % 1.0)
                x = mix(xa + ux * r0, xb - ux * r0, f); y = mix(ya + uy * r0, yb - uy * r0, f)
                icon(c, e.get("dot_icon", "coin"), x, y - 4, e.get("dot_size", 56), a=math.sin(f * math.pi))
    for (x, y), nd in zip(pos, nodes):
        t0 = S.at(nd["at"])
        k = S.k(t0, 0.5, back, "pop")
        if k <= 0:
            continue
        c.save(); pop_scale(c, x, y, k)
        if nd.get("icon"):
            circle(c, x, y + 8, 150, "#000000", 0.07)
            circle(c, x, y, 150, WHITE if not S.dark else _D.PANEL_DARK)
            circle(c, x, y, 150, nd.get("col", INK if not S.dark else WHITE), 1, 6)
            icon(c, nd["icon"], x, y, 190, **nd.get("kw", {}))
        else:
            w = max(300, text_w(nd["text"], "anton", 64) + 80)
            shadow_rrect(c, x - w / 2, y - 80, w, 160, 26)
            rrect(c, x - w / 2, y - 80, w, 160, 26, nd.get("col", INK))
            text(c, nd["text"], x, y, "anton", 64, WHITE)
        c.restore()
        if nd.get("label"):
            text(c, nd["label"], x, y + 200, "black", 36, fg(S), clamp((S.t - t0 - 0.15) / 0.3), track=2)
        if nd.get("sub"):
            text(c, nd["sub"], x, y + 248, "semi", 28, sub(S), clamp((S.t - t0 - 0.15) / 0.3))
    if p.get("footer"):
        kf = S.k(S.at(p["footer_at"]), 0.45, back, "ding")
        c.save(); pop_scale(c, W / 2, 940, kf)
        highlight_text(c, p["footer"], W / 2, 940, "anton", 74, fg(S), p.get("footer_hl", {}), a=clamp(kf * 2))
        c.restore()


# ---------------------------------------------------------------- statement: big sentence(s) with marker highlights
def statement(c, S):
    p = S.p
    lines = p["heads"]
    n = len(lines)
    has_icon = bool(p.get("icon"))
    y0 = (560 if has_icon else 540) - (n - 1) * 85 + (90 if has_icon else 0)
    if has_icon:
        ki = S.k(S.at(p.get("icon_at", 0.0)), 0.5, back, "pop")
        c.save(); pop_scale(c, W / 2, y0 - 230, ki)
        icon(c, p["icon"], W / 2, y0 - 230, p.get("icon_size", 260), a=clamp(ki * 2), **p.get("kw", {}))
        c.restore()
    for i, ln in enumerate(lines):
        t0 = S.at(ln.get("at", 0.0))
        k = S.k(t0, 0.45, back, "pop" if i else "whoosh")
        y = y0 + i * 170
        kh = clamp((S.t - t0 - 0.25) / 0.3)
        c.save(); pop_scale(c, W / 2, y, k)
        highlight_text(c, ln["text"], W / 2, y, "anton", ln.get("size", 120), ln.get("col", fg(S)), ln.get("hl", {}),
                       a=clamp(k * 2), hl_k=ease_out(kh))
        c.restore()


# ---------------------------------------------------------------- people: 10x10 grid of people, some highlighted
def people(c, S):
    p = S.p
    states = p["states"]
    cur = None
    for st in states:
        if S.t >= S.at(st["at"]):
            cur = st
    k0 = S.k(0.0, 0.5, ease_out, "whoosh")
    gx, gy, sp = 170, 200, 68
    pct = 0.0
    if cur:
        t0 = S.at(cur["at"])
        prev = 0.0
        idx = states.index(cur)
        if idx > 0:
            prev = states[idx - 1]["pct"]
        kk = ease_out((S.t - t0) / 1.2)
        pct = mix(prev, cur["pct"], kk)
    S.ticks(S.at(states[0]["at"]), S.at(states[0]["at"]) + 1.2)
    lit = pct
    for i in range(100):
        r, col_ = divmod(i, 10)
        x, y = gx + col_ * sp, gy + r * sp
        on = i < lit
        part = clamp(lit - i) if not on else 1.0
        cc = blend(LINE if not S.dark else _D.GRID_DARK, p.get("col", GREEN), part if i < math.ceil(lit) else 0)
        icon(c, "person", x, y, 52 * k0 if k0 < 1 else 52, a=k0, col=cc)
    if cur:
        a = clamp((S.t - S.at(cur["at"])) / 0.3)
        done_ = S.t >= S.at(cur["at"]) + 1.2
        text(c, cur["show"] if (cur.get("show") and done_) else f"{pct:.1f}%", 1320, 440, "anton", 220, p.get("col", GREEN), a)
        text(c, cur["label"], 1320, 600, "black", 44, fg(S), a, track=3)
        if cur.get("sub"):
            text(c, cur["sub"], 1320, 660, "semi", 34, sub(S), a)
        if cur.get("big"):
            kb = S.k(S.at(cur.get("big_at", cur["at"])) + 0.4, 0.45, back, "ding")
            c.save(); pop_scale(c, 1320, 800, kb)
            pill(c, 1320, 800, cur["big"], "anton", 58, INK if not S.dark else WHITE, WHITE if not S.dark else INK, clamp(kb * 2), pad=36, track=1)
            c.restore()


# ---------------------------------------------------------------- math: lines of a calculation
def math_(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    lines = p["rows"]
    x0, x1 = 420, 1500
    y0 = 360
    gap = 140
    cw = 1260
    if lines:
        k0 = S.k(S.at(lines[0]["at"]), 0.4, ease_out, None)
        card(c, W / 2 - cw / 2, y0 - 100, cw, gap * len(lines) + 80, k0)
    for i, ln in enumerate(lines):
        t0 = S.at(ln["at"])
        k = S.k(t0, 0.4, ease_out, "pop")
        y = y0 + i * gap
        if k <= 0:
            continue
        text(c, ln.get("op", ""), x0 - 50, y, "anton", 64, MUTED, k, "c")
        text(c, ln["left"], x0, y, "black", 46, INK, k, "l", track=1)
        text(c, ln["right"], x1 + 60 * (1 - k), y, "anton", 76, ln.get("col", INK), k, "r")
        if i < len(lines) - 1:
            line(c, x0, y + gap / 2, x1, y + gap / 2, LINE, 3, k)
    r = p.get("result")
    if r:
        kr = S.k(S.at(r["at"]), 0.5, back, "ding")
        if kr > 0:
            y = y0 + gap * len(lines) + 70
            c.save(); pop_scale(c, W / 2, y, kr)
            w = text_w(r["text"], "anton", 80, 1) + 100
            shadow_rrect(c, W / 2 - w / 2, y - 70, w, 140, 24)
            rrect(c, W / 2 - w / 2, y - 70, w, 140, 24, r.get("col", GREEN))
            text(c, r["text"], W / 2, y, "anton", 80, WHITE, track=1)
            c.restore()


# ---------------------------------------------------------------- cycle: nodes around a loop with spinning arrows
def cycle(c, S):
    p = S.p
    nodes = p["nodes"]
    n = len(nodes)
    cx, cy, R = W / 2, 560, (380 if n == 3 else 330)
    spin = S.at(p.get("spin_at", 1e9))
    rot = max(0.0, S.t - spin) * 0.6
    k0 = S.k(0.0, 0.6, ease_out, "whoosh")
    for i in range(n):
        a0 = -math.pi / 2 + i / n * math.tau + 0.32
        a1 = -math.pi / 2 + (i + 1) / n * math.tau - 0.32
        t0 = S.at(nodes[(i + 1) % n]["at"]) if i + 1 < n else S.at(p.get("close_at", nodes[-1]["at"]))
        ka = S.k(t0, 0.6, ease_out, None)
        if ka > 0:
            pts = [(cx + math.cos(mix(a0, a1, j / 30 * ka)) * R, cy + math.sin(mix(a0, a1, j / 30 * ka)) * R) for j in range(31)]
            arrow(c, pts[-3][0], pts[-3][1], pts[-1][0], pts[-1][1], 1.0, RED, 10, head=30)
            path = skia.Path(); path.moveTo(*pts[0])
            for q in pts[1:]:
                path.lineTo(*q)
            c.drawPath(path, paint(RED, 1, 10))
    if rot > 0:
        for d in range(n * 2):
            ang = -math.pi / 2 + d / (n * 2) * math.tau + rot
            icon(c, "coin", cx + math.cos(ang) * R, cy + math.sin(ang) * R, 48, a=0.85)
    for i, nd in enumerate(nodes):
        ang = -math.pi / 2 + i / n * math.tau
        x, y = cx + math.cos(ang) * R, cy + math.sin(ang) * R
        t0 = S.at(nd["at"])
        k = S.k(t0, 0.5, back, "pop")
        if k <= 0:
            continue
        hot = S.t >= t0 and (i == n - 1 or S.t < S.at(nodes[i + 1]["at"]) + 0.6)
        c.save(); pop_scale(c, x, y, k * (1.06 if hot else 1.0))
        fs = 54 if len(nd["label"]) < 16 else 46
        w = max(330, text_w(nd["label"], "anton", fs) + 70)
        shadow_rrect(c, x - w / 2, y - 62, w, 124, 62)
        rrect(c, x - w / 2, y - 62, w, 124, 62, nd.get("col", INK) if hot else (WHITE if not S.dark else _D.PANEL_DARK))
        rrect(c, x - w / 2, y - 62, w, 124, 62, nd.get("col", INK), 1, 5)
        text(c, nd["label"], x, y, "anton", fs, WHITE if hot else nd.get("col", INK))
        c.restore()
    if p.get("center"):
        kc = S.k(S.at(p.get("center_at", 0.0)), 0.5, back, None)
        c.save(); pop_scale(c, cx, cy, kc)
        icon(c, p.get("center_icon", "card"), cx, cy - 10, 220, a=clamp(kc * 2) * k0)
        c.restore()
        text(c, p["center"], cx, cy - 125, "black", 34, fg(S), kc, track=3)


# ---------------------------------------------------------------- quote: a quote card
def quote(c, S):
    p = S.p
    k = S.k(0.0, 0.5, ease_out, "whoosh")
    text(c, "\u201C", 330, 330, "anton", 420, RED, 0.9 * k)
    qs = p.get("size", 70)
    lines = wrap(p["text"], "xb", qs, 1250)
    y0 = 540 - (len(lines) - 1) * 50
    t0 = S.at(p.get("at", 0.3))
    for i, ln in enumerate(lines):
        kl = S.k(t0 + i * 0.5, 0.5, ease_out, None)
        text(c, ln, 400, y0 + i * 100, "xb", qs, fg(S), kl, "l")
    kw = S.k(S.at(p.get("who_at", t0 + len(lines) * 0.5)), 0.45, ease_out, "pop")
    line(c, 400, y0 + len(lines) * 100 + 10, 400 + 80 * kw, y0 + len(lines) * 100 + 10, RED, 6, kw)
    text(c, p["who"], 400, y0 + len(lines) * 100 + 70, "black", 38, RED, kw, "l", track=2)
    if p.get("who_sub"):
        text(c, p["who_sub"], 400, y0 + len(lines) * 100 + 120, "semi", 30, sub(S), kw, "l")


# ---------------------------------------------------------------- store: top-down warehouse, path past the aisles
def store(c, S):
    p = S.p
    k0 = S.k(0.0, 0.5, ease_out, "whoosh")
    X0, Y0, WW, HH = 360, 150, 1200, 800
    card(c, X0, Y0, WW, HH, k0, 20, "#FBFAF6")
    for i in range(6):
        x = X0 + 150 + i * 160
        rrect(c, x, Y0 + 220, 60, 400, 8, "#D9D3C5", k0)
    rrect(c, X0 + 80, Y0 + 30, WW - 160, 90, 12, "#EADFC8", k0)
    text(c, p.get("goal_label", "ROTISSERIE CHICKEN"), X0 + WW / 2 + 70, Y0 + 75, "black", 30, INK, k0, track=3)
    icon(c, "chicken", X0 + WW / 2 - 260, Y0 + 72, 90, a=k0)
    rrect(c, X0 + WW / 2 - 110, Y0 + HH - 14, 220, 28, 6, GREEN, k0)
    text(c, "ENTRANCE", X0 + WW / 2, Y0 + HH + 40, "black", 28, MUTED, k0, track=3)
    pts = [(X0 + WW / 2, Y0 + HH - 30), (X0 + WW / 2, Y0 + 680), (X0 + 260, Y0 + 680), (X0 + 260, Y0 + 170),
           (X0 + 700, Y0 + 170), (X0 + 700, Y0 + 640), (X0 + 1030, Y0 + 640), (X0 + 1030, Y0 + 150)]
    t0 = S.at(p.get("walk_at", 0.8))
    t1 = S.at(p.get("walk_end", t0 + 6.0))
    f = clamp((S.t - t0) / max(0.1, t1 - t0))
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(segs)
    dist = f * total
    path = skia.Path(); path.moveTo(*pts[0])
    acc, cur = 0.0, pts[0]
    for i, L in enumerate(segs):
        if acc + L <= dist:
            path.lineTo(*pts[i + 1]); cur = pts[i + 1]; acc += L
        else:
            r = (dist - acc) / L
            cur = (mix(pts[i][0], pts[i + 1][0], r), mix(pts[i][1], pts[i + 1][1], r))
            path.lineTo(*cur)
            break
    pp = paint(RED, 1, 9); pp.setPathEffect(skia.DashPathEffect.Make([20, 16], -S.t * 40))
    c.drawPath(path, pp)
    stops = [(X0 + 260, Y0 + 430), (X0 + 700, Y0 + 400), (X0 + 1030, Y0 + 420)]
    stop_f = [0.30, 0.62, 0.92]
    got = 0
    for (sx, sy), it, sf in zip(stops, p["items"], stop_f):
        ts = t0 + sf * (t1 - t0)
        k = S.k(ts, 0.45, back, "pop")
        icon(c, it["icon"], sx + 120, sy, 130, a=k0)
        if k > 0:
            got += 1
            c.save(); pop_scale(c, sx + 120, sy - 100, k)
            pill(c, sx + 120, sy - 100, "+ " + it["label"], "black", 26, RED, WHITE, track=1)
            c.restore()
    circle(c, cur[0], cur[1], 22, INK, k0)
    icon(c, "cart", cur[0], cur[1] - 60, 80, a=k0)
    card(c, 1620, 420, 260, 220, k0)
    text(c, "IN YOUR CART", 1750, 470, "black", 26, MUTED, k0, track=2)
    text(c, str(got), 1750, 570, "anton", 120, RED, k0)


# ---------------------------------------------------------------- vsgrid: many items vs few items
def vsgrid(c, S):
    p = S.p
    for side, (cx, d) in (("left", (520, p["left"])), ("right", (1400, p["right"]))):
        t0 = S.at(d["at"])
        k = S.k(t0, 0.5, ease_out, "swipe")
        if k <= 0:
            continue
        card(c, cx - 380, 170, 760, 760, k)
        text(c, d["title"], cx, 240, "black", 44, INK, k, track=3)
        n, cols = d["n"], d["cols"]
        sz = 600 / cols
        shown = int(n * ease_out((S.t - t0) / 1.4))
        for i in range(shown):
            r, q = divmod(i, cols)
            x = cx - 300 + q * sz
            y = 300 + r * sz
            rrect(c, x + sz * 0.1, y + sz * 0.1, sz * 0.8, sz * 0.8, sz * 0.15, d.get("col", MUTED), 0.9)
        kb = S.k(t0 + 1.2, 0.45, back, "ding")
        if kb > 0:
            c.save(); pop_scale(c, cx, 870, kb)
            pill(c, cx, 870, d["show"], "anton", 64, d.get("col", MUTED), WHITE, pad=40, track=1)
            c.restore()
    if p.get("note"):
        kn = S.k(S.at(p["note_at"]), 0.45, ease_out, None)
        text(c, p["note"], W / 2, 1000, "semi", 30, sub(S), kn)


# ---------------------------------------------------------------- checklist: icon + list of checked items
def checklist(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    has_icon = bool(p.get("icon"))
    if has_icon:
        ki = S.k(0.0, 0.5, back, "pop")
        c.save(); pop_scale(c, 520, 560, ki)
        icon(c, p["icon"], 520, 560, 520, a=clamp(ki * 2))
        c.restore()
    cx_mark = 960 if has_icon else 300
    tx_base = 1030 if has_icon else 375
    items = p["items"]
    y0 = 560 - (len(items) - 1) * 62
    for i, it in enumerate(items):
        t0 = S.at(it["at"])
        tq = S.at(it.get("q_at", it["at"]))
        kq = S.k(tq, 0.4, back, "pop" if "q_at" in it else None)
        k = S.k(t0, 0.4, back, "stamp" if it.get("mark") == "x" and "q_at" in it else "tick2")
        y = y0 + i * 124
        if kq > 0:
            text(c, it["text"], tx_base + 30 * (1 - kq), y, "black", it.get("size", 52), fg(S), clamp(kq * 2), "l", track=1)
        if k <= 0:
            continue
        mark = it.get("mark", "check")
        col = GREEN if mark == "check" else RED
        c.save(); pop_scale(c, cx_mark, y, k)
        circle(c, cx_mark, y, 38, col)
        if mark == "check":
            pth = skia.Path(); pth.moveTo(cx_mark - 18, y + 2); pth.lineTo(cx_mark - 5, y + 15); pth.lineTo(cx_mark + 20, y - 12)
            c.drawPath(pth, paint(WHITE, 1, 8))
        else:
            line(c, cx_mark - 14, y - 14, cx_mark + 14, y + 14, WHITE, 8); line(c, cx_mark + 14, y - 14, cx_mark - 14, y + 14, WHITE, 8)
        c.restore()


# ---------------------------------------------------------------- timeline: points on a line
def timeline(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    pts = p["points"]
    x0, x1, y = 220, 1700, 600
    k0 = S.k(S.at(pts[0]["at"]) - 0.3, 0.8, ease_out, None)
    line(c, x0, y, x0 + (x1 - x0) * k0, y, fg(S), 6)
    n = len(pts)
    for i, pt in enumerate(pts):
        x = pt.get("x", x0 + (x1 - x0) * (i + 0.5) / n)
        t0 = S.at(pt["at"])
        k = S.k(t0, 0.45, back, "pop")
        if k <= 0:
            continue
        col = pt.get("col", BLUE)
        c.save(); pop_scale(c, x, y, k)
        circle(c, x, y, 26, col); circle(c, x, y, 12, WHITE)
        up = pt.get("up", i % 2 == 0)
        yy = y - 170 if up else y + 170
        line(c, x, y + (-30 if up else 30), x, yy + (60 if up else -60), col, 4)
        text(c, pt["v"], x, yy, "anton", pt.get("size", 96), col)
        text(c, pt["label"], x, yy + (-80 if up else 80), "black", 34, fg(S), track=2)
        c.restore()
    if p.get("note"):
        kn = S.k(S.at(p["note_at"]), 0.45, back, "ding")
        c.save(); pop_scale(c, W / 2, 960, kn)
        highlight_text(c, p["note"], W / 2, 960, "anton", 70, fg(S), p.get("note_hl", {}), a=clamp(kn * 2))
        c.restore()


# ---------------------------------------------------------------- carousel: products sliding past
def carousel(c, S):
    p = S.p
    if p.get("title"):
        title_top(c, S, p["title"], p.get("title_at", 0.0), 170, 64, p.get("hl"))
    items = p["items"]
    speed = 170
    span = 460
    k0 = S.k(0.0, 0.5, ease_out, None)
    for i in range(len(items) * 2):
        it = items[i % len(items)]
        x = W + 200 + i * span - S.t * speed - 600
        x = (x + 200) % (span * len(items) * 2) - 200
        if -300 < x < W + 300:
            card(c, x - 190, 330, 380, 460, k0)
            icon(c, it["icon"], x, 500, 200, a=k0, **it.get("kw", {}))
            text(c, it["label"], x, 690, "black", 38, INK, k0, track=2)
            if (i % 3) == 0:
                pill(c, x, 360, "NEW", "black", 26, RED, WHITE, k0, track=3)
    if p.get("note"):
        kn = S.k(S.at(p["note_at"]), 0.45, back, "ding")
        c.save(); pop_scale(c, W / 2, 920, kn)
        highlight_text(c, p["note"], W / 2, 920, "anton", 84, fg(S), p.get("note_hl", {}), a=clamp(kn * 2))
        c.restore()


# ---------------------------------------------------------------- endcard: next episode + subscribe
def endcard(c, S):
    p = S.p
    k = S.k(0.0, 0.6, ease_out, "whoosh")
    text(c, p.get("kicker", "NEXT WEEK"), 150, 250, "black", 40, RED, k, "l", track=8)
    for i, ln in enumerate(p["heads"]):
        kl = S.k(0.2 + i * 0.2, 0.5, ease_out, None)
        highlight_text(c, ln, 150, 360 + i * 130, "anton", p.get("size", 110), fg(S), p.get("hl", {}), a=kl, align="l")
    kb = S.k(S.at(p.get("sub_at", 1.0)), 0.5, back, "ding")
    pulse = 1 + 0.04 * math.sin(S.t * 5)
    c.save(); pop_scale(c, 420, 800, kb * pulse)
    rrect(c, 150, 740, 540, 120, 60, RED, clamp(kb * 2))
    text(c, "SUBSCRIBE", 420, 800, "anton", 70, WHITE, clamp(kb * 2), track=2)
    c.restore()
    # room on the right for YouTube's end-screen video box
    rrect(c, 1040, 300, 760, 428, 24, WHITE if not S.dark else _D.PANEL_DARK, 0.5 * k)
    rrect(c, 1040, 300, 760, 428, 24, LINE if not S.dark else "#33405A", k, 4)


TEMPLATES = {
    "tag": tag, "badges": badges, "counter": counter, "reveal": reveal, "title": title, "hbars": hbars,
    "vbars": vbars, "icons_row": icons_row, "chapter": chapter, "cards2": cards2, "share": share, "flow": flow,
    "statement": statement, "people": people, "math": math_, "cycle": cycle, "quote": quote, "store": store,
    "vsgrid": vsgrid, "checklist": checklist, "timeline": timeline, "carousel": carousel, "endcard": endcard,
}
