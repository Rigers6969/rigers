"""Extra icons for documentary episodes (19th-century medicine, archive look). Registered into draw.ICONS on import.

Same rules as draw.py: drawn centred on (0, 0) in a 100 x 100 box (keep inside +-80), scaled by draw.icon().
"""
from __future__ import annotations

import math

import skia

import draw as D
from draw import INK, WHITE, RED, GOLD, paint, rrect, circle, line, text, _shadow_ellipse

SKIN = "#E9C9A6"
WOOD = "#5A4030"
STONE = "#CDBF9F"
GERM = "#9DB04A"
WATER = "#4F8F98"


def _outline_fill(c, shapes, fill, edge=INK, w=5.0):
    """Draw a set of shapes as one silhouette: thick outline first, then the fill on top."""
    for kind, args in shapes:
        if kind == "rr":
            x, y, ww, hh, r = args
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, ww, hh), r, r), paint(edge, 1, w))
        elif kind == "path":
            c.drawPath(args, paint(edge, 1, w))
    for kind, args in shapes:
        if kind == "rr":
            x, y, ww, hh, r = args
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, ww, hh), r, r), paint(fill))
        elif kind == "path":
            c.drawPath(args, paint(fill))


def i_hand(c, col=None, germs=False, wet=False, clean=0.0):
    """An open right hand, palm facing us, with a dark sleeve. germs: specks on it; clean (0..1) fades them."""
    col = col or SKIN
    th = skia.Path()
    th.moveTo(-22, 14); th.lineTo(-40, -4); th.quadTo(-46, -12, -38, -16); th.lineTo(-18, -2); th.close()
    shapes = [("rr", (-24, -12, 48, 50, 16)),
              ("rr", (-23, -50, 11, 44, 5.5)), ("rr", (-11, -58, 11, 52, 5.5)),
              ("rr", (1, -55, 11, 50, 5.5)), ("rr", (13, -44, 10, 40, 5)),
              ("path", th)]
    _outline_fill(c, shapes, col)
    for x in (-17.5, -5.5, 6.5):
        line(c, x, -8, x, -2, "#C9A27E", 1.6)
    rrect(c, -27, 34, 54, 30, 4, "#2B2F38")
    rrect(c, -27, 34, 54, 7, 3, "#E8E2D6")
    if germs and clean < 1:
        a = 1 - clean
        pts = [(-18, -40, 3.6), (-6, -48, 3.0), (6, -38, 4.0), (17, -30, 3.2), (-12, -20, 3.4), (3, -14, 2.6),
               (14, -6, 3.8), (-16, 2, 3.0), (-2, 6, 4.2), (10, 18, 3.0), (-12, 22, 3.6), (-34, -8, 2.8), (0, -28, 2.4)]
        for x, y, r in pts:
            circle(c, x, y, r + 1.4, "#4D5A1E", 0.8 * a)
            circle(c, x, y, r, GERM, a)
    if wet:
        for x, y in ((-20, -30), (8, -22), (-4, 10), (16, 4)):
            circle(c, x, y, 2.6, "#BFE3EA", 0.9)


def i_basin(c, col=None):
    col = col or "#DCD3C3"
    _shadow_ellipse(c, 46, 90)
    line(c, -30, 10, -40, 44, WOOD, 5); line(c, 30, 10, 40, 44, WOOD, 5)
    p = skia.Path(); p.moveTo(-48, -6); p.quadTo(-44, 24, 0, 26); p.quadTo(44, 24, 48, -6); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 3))
    c.drawOval(skia.Rect.MakeXYWH(-48, -14, 96, 16), paint("#EFE9DD"))
    c.drawOval(skia.Rect.MakeXYWH(-42, -11, 84, 10), paint(WATER))
    c.drawOval(skia.Rect.MakeXYWH(-48, -14, 96, 16), paint(INK, 1, 3))


def i_scalpel(c, col=None):
    c.save(); c.rotate(-30)
    rrect(c, -10, -4, 56, 9, 3, "#3B3026")
    for x in (2, 14, 26, 38):
        line(c, x, -2, x, 3, "#6B5A48", 1.4)
    p = skia.Path(); p.moveTo(-10, -4); p.lineTo(-52, -6); p.quadTo(-60, 0, -50, 5); p.lineTo(-10, 5); p.close()
    c.drawPath(p, paint("#D9DEE4")); c.drawPath(p, paint(INK, 1, 2.2))
    line(c, -48, 0, -14, 0, WHITE, 1.2)
    c.restore()


def i_bed(c, col=None):
    col = col or "#E9E2D2"
    _shadow_ellipse(c, 44, 100)
    rrect(c, -50, -30, 7, 72, 2, WOOD); rrect(c, 43, -12, 7, 54, 2, WOOD)
    rrect(c, -46, 8, 92, 8, 2, WOOD)
    rrect(c, -44, -6, 88, 14, 3, WHITE); rrect(c, -44, -6, 88, 14, 3, INK, 1, 2)
    rrect(c, -42, -16, 20, 12, 5, WHITE); rrect(c, -42, -16, 20, 12, 5, INK, 1, 2)
    p = skia.Path(); p.moveTo(-24, -6); p.quadTo(-10, -22, 10, -14); p.quadTo(30, -10, 44, -6); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 2))


def _figure(c, col, shape):
    circle(c, 0, -34, 12, col)
    c.drawPath(shape, paint(col))


def i_doctor(c, col=None):
    """A 19th-century doctor: top hat and long frock coat."""
    col = col or INK
    _shadow_ellipse(c, 56, 60)
    rrect(c, -11, -70, 22, 22, 2, col); rrect(c, -18, -50, 36, 5, 2, col)
    p = skia.Path(); p.moveTo(-20, -20); p.quadTo(0, -26, 20, -20); p.lineTo(26, 54); p.lineTo(-26, 54); p.close()
    _figure(c, col, p)
    p2 = skia.Path(); p2.moveTo(-7, -21); p2.lineTo(0, 2); p2.lineTo(7, -21); p2.close()
    c.drawPath(p2, paint(WHITE, 0.9))


def i_midwife(c, col=None):
    """A midwife: bonnet and white apron."""
    col = col or "#5B4636"
    _shadow_ellipse(c, 56, 60)
    p = skia.Path(); p.moveTo(-20, -20); p.quadTo(0, -26, 20, -20); p.lineTo(32, 54); p.lineTo(-32, 54); p.close()
    _figure(c, col, p)
    c.drawArc(skia.Rect.MakeXYWH(-17, -52, 34, 34), 180, 180, True, paint(WHITE))
    c.drawArc(skia.Rect.MakeXYWH(-17, -52, 34, 34), 180, 180, False, paint(INK, 1, 1.6))
    rrect(c, -14, -4, 28, 50, 4, "#F3EEE4")


def i_priest(c, col=None):
    col = col or "#2B2420"
    _shadow_ellipse(c, 56, 60)
    p = skia.Path(); p.moveTo(-18, -20); p.quadTo(0, -26, 18, -20); p.lineTo(28, 54); p.lineTo(-28, 54); p.close()
    _figure(c, col, p)
    rrect(c, -2, -10, 4, 22, 1, GOLD); rrect(c, -8, -4, 16, 4, 1, GOLD)


def i_mother(c, col=None):
    """A woman in a long dress holding a swaddled baby."""
    col = col or "#6E5A4A"
    _shadow_ellipse(c, 56, 64)
    p = skia.Path(); p.moveTo(-18, -20); p.quadTo(0, -26, 18, -20); p.lineTo(34, 54); p.lineTo(-34, 54); p.close()
    _figure(c, col, p)
    circle(c, 0, -46, 8, col)
    c.drawOval(skia.Rect.MakeXYWH(-16, -12, 30, 18), paint("#F3EEE4"))
    circle(c, -10, -4, 6, SKIN)


def i_bell(c, col=None):
    col = col or GOLD
    rrect(c, -4, -56, 8, 22, 3, WOOD)
    p = skia.Path(); p.moveTo(-10, -36); p.quadTo(-12, -6, -32, 16); p.lineTo(32, 16); p.quadTo(12, -6, 10, -36); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 3))
    rrect(c, -36, 12, 72, 8, 4, "#C8901C"); rrect(c, -36, 12, 72, 8, 4, INK, 1, 2.5)
    circle(c, 0, 26, 6, "#8A6414"); circle(c, 0, 26, 6, INK, 1, 2)
    line(c, -4, -28, -14, 6, WHITE, 3, 0.4)


def i_book(c, col=None, label="1861"):
    col = col or "#6B2E26"
    _shadow_ellipse(c, 48, 90)
    rrect(c, -36, -46, 74, 92, 4, "#EFE6D0"); rrect(c, -36, -46, 74, 92, 4, INK, 1, 2)
    rrect(c, -40, -50, 74, 92, 4, col); rrect(c, -40, -50, 74, 92, 4, INK, 1, 2.5)
    rrect(c, -40, -50, 10, 92, 2, "#4A1F19")
    rrect(c, -24, -30, 48, 24, 2, GOLD, 0.9)
    text(c, label, 0, -18, "black", 12, INK, track=1)
    for y in (12, 20, 28):
        line(c, -18, y, 22, y, GOLD, 1.5, 0.6)


def i_letter(c, col=None):
    col = col or "#F1E6CC"
    _shadow_ellipse(c, 48, 80)
    c.save(); c.rotate(-6)
    rrect(c, -36, -46, 72, 92, 3, col); rrect(c, -36, -46, 72, 92, 3, INK, 1, 2)
    for i, y in enumerate(range(-34, 30, 9)):
        line(c, -26, y, 26 - (i * 7) % 18, y, "#5A4636", 2, 0.7)
    circle(c, 18, 34, 10, RED); circle(c, 18, 34, 6, "#9E1F18")
    c.restore()


def i_microscope(c, col=None):
    col = col or "#B08A3E"
    _shadow_ellipse(c, 48, 80)
    rrect(c, -36, 36, 72, 10, 4, INK)
    p = skia.Path(); p.moveTo(-10, 36); p.quadTo(-30, 0, -6, -26); p.lineTo(4, -18); p.quadTo(-16, 4, 4, 36); p.close()
    c.drawPath(p, paint(INK))
    rrect(c, -18, 8, 44, 6, 2, INK)
    c.save(); c.translate(10, -22); c.rotate(-24)
    rrect(c, -8, -34, 16, 52, 3, col); rrect(c, -8, -34, 16, 52, 3, INK, 1, 2)
    rrect(c, -10, -40, 20, 8, 2, INK); rrect(c, -5, 18, 10, 10, 2, INK)
    c.restore()


def i_germ(c, col=None):
    """A chain of round bacteria (like streptococcus) - stylised, not to scale."""
    col = col or GERM
    pts = [(-40, 10), (-26, 2), (-12, -4), (2, -6), (16, -2), (28, 8), (36, 22)]
    for x, y in pts:
        circle(c, x, y, 9, "#4D5A1E")
        circle(c, x, y, 7.5, col)
        circle(c, x - 2.5, y - 2.5, 2.2, WHITE, 0.5)


def i_hospital(c, col=None):
    """A classical building with a pediment (hospital, university)."""
    col = col or "#E6DAC0"
    _shadow_ellipse(c, 44, 110)
    rrect(c, -50, -6, 100, 48, 1, col); rrect(c, -50, -6, 100, 48, 1, INK, 1, 2.5)
    p = skia.Path(); p.moveTo(-54, -6); p.lineTo(0, -36); p.lineTo(54, -6); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 2.5))
    circle(c, 0, -18, 6, INK, 1, 2)
    for x in (-38, -24, 24, 38):
        rrect(c, x - 4, 2, 8, 36, 1, "#BBAE90")
    c.drawArc(skia.Rect.MakeXYWH(-10, 14, 20, 20), 180, 180, True, paint(WOOD))
    rrect(c, -10, 24, 20, 18, 0, WOOD)
    line(c, -56, 42, 56, 42, INK, 3)


def i_gate(c, col=None):
    col = col or INK
    for x in range(-40, 44, 10):
        line(c, x, -30, x, 46, col, 3.4)
        p = skia.Path(); p.moveTo(x - 4, -30); p.lineTo(x, -40); p.lineTo(x + 4, -30); p.close()
        c.drawPath(p, paint(col))
    line(c, -44, -10, 44, -10, col, 4); line(c, -44, 30, 44, 30, col, 4)
    c.drawArc(skia.Rect.MakeXYWH(-44, -58, 88, 56), 180, 180, False, paint(col, 1, 4))


def i_magnifier(c, col=None):
    col = col or INK
    circle(c, -8, -8, 30, "#CFE6EE", 0.35)
    circle(c, -8, -8, 30, col, 1, 7)
    c.save(); c.translate(14, 14); c.rotate(45)
    rrect(c, 2, -7, 40, 14, 6, WOOD)
    c.restore()


def i_badair(c, col=None):
    """'Bad air' (miasma): a sickly cloud with wavy fumes."""
    col = col or "#9AA27A"
    for x, y, r in ((-22, -8, 20), (0, -18, 24), (22, -8, 20)):
        circle(c, x, y, r, col)
    rrect(c, -42, -10, 84, 22, 11, col)
    for i, y in enumerate((24, 36, 48)):
        p = skia.Path(); p.moveTo(-36 + i * 6, y)
        for j in range(6):
            p.quadTo(-30 + i * 6 + j * 12, y - 6, -24 + i * 6 + j * 12, y)
        c.drawPath(p, paint(col, 0.8, 3.5))


def i_atmos(c, col=None):
    """'Something in the atmosphere': a crescent moon and stars."""
    col = col or GOLD
    a_ = skia.Path(); a_.addCircle(-8, -4, 32)
    b_ = skia.Path(); b_.addCircle(6, -14, 28)
    c.drawPath(skia.Op(a_, b_, skia.PathOp.kDifference_PathOp), paint(col))
    for x, y, r in ((30, 18, 5), (36, -30, 4), (-30, 36, 4), (14, 40, 3)):
        p = skia.Path()
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r * (2.2 if k % 2 == 0 else 0.9)
            (p.moveTo if k == 0 else p.lineTo)(x + math.cos(ang) * rr, y + math.sin(ang) * rr)
        p.close()
        c.drawPath(p, paint(col))


def i_brain(c, col=None):
    col = col or "#E3A3A6"
    c.drawOval(skia.Rect.MakeXYWH(-46, -34, 52, 62), paint(col))
    c.drawOval(skia.Rect.MakeXYWH(-6, -34, 52, 62), paint(col))
    c.drawOval(skia.Rect.MakeXYWH(-46, -34, 52, 62), paint(INK, 1, 3))
    c.drawOval(skia.Rect.MakeXYWH(-6, -34, 52, 62), paint(INK, 1, 3))
    line(c, 0, -30, 0, 26, INK, 3)
    for x0, s in ((-24, 1), (24, -1)):
        p = skia.Path(); p.moveTo(x0 - 12 * s, -18)
        p.quadTo(x0, -26, x0 + 8 * s, -12); p.quadTo(x0 + 14 * s, 0, x0, 6); p.quadTo(x0 - 12 * s, 12, x0 - 4 * s, 20)
        c.drawPath(p, paint("#A9656A", 1, 2.5))


def i_table(c, col=None):
    """An autopsy table with a covered body (just a sheet - nothing graphic)."""
    col = col or "#D8D2C6"
    _shadow_ellipse(c, 46, 100)
    rrect(c, -50, 4, 100, 8, 2, "#8C8F94"); line(c, -40, 12, -40, 44, "#5E6166", 5); line(c, 40, 12, 40, 44, "#5E6166", 5)
    p = skia.Path(); p.moveTo(-46, 4); p.quadTo(-44, -14, -32, -16); p.quadTo(-26, -26, -18, -16)
    p.quadTo(10, -18, 30, -10); p.quadTo(42, -8, 46, 4); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 2.5))


def i_portrait(c, col=None, beard="whiskers"):
    draw_bust(c, 0, 0, 100, beard=beard)


def draw_bust(c, x, y, s, a=1.0, beard="whiskers", frame=GOLD, inner="#2A2119", fig="#0E0B08", glow="#6B5236"):
    """An oval portrait frame with a 19th-century gentleman's silhouette. s = frame height in px."""
    if a <= 0.003:
        return
    c.save(); c.translate(x, y); sc = s / 100; c.scale(sc, sc)
    if a < 0.999:
        c.saveLayerAlpha(skia.Rect.MakeXYWH(-50, -60, 100, 120), int(255 * a))
    ov = skia.Rect.MakeXYWH(-40, -50, 80, 100)
    g = skia.GradientShader.MakeRadial(skia.Point(0, -8), 52, [D.C(glow), D.C(inner)])
    c.drawOval(ov, skia.Paint(Shader=g, AntiAlias=True))
    c.save(); pth = skia.Path(); pth.addOval(ov); c.clipPath(pth, doAntiAlias=True)
    body = skia.Path(); body.moveTo(-40, 50); body.quadTo(-34, 22, -14, 18); body.lineTo(14, 18); body.quadTo(34, 22, 40, 50); body.close()
    c.drawPath(body, paint(fig))
    rrect(c, -7, 8, 14, 14, 3, fig)
    c.drawOval(skia.Rect.MakeXYWH(-14, -30, 28, 40), paint(fig))
    if beard == "whiskers":
        c.drawOval(skia.Rect.MakeXYWH(-14.5, 0, 7, 13), paint(fig)); c.drawOval(skia.Rect.MakeXYWH(7.5, 0, 7, 13), paint(fig))
    elif beard == "full":
        p = skia.Path(); p.moveTo(-14, -4); p.quadTo(-16, 22, 0, 26); p.quadTo(16, 22, 14, -4); p.close()
        c.drawPath(p, paint(fig))
    p = skia.Path(); p.moveTo(-6, 18); p.lineTo(0, 30); p.lineTo(6, 18); p.close()
    c.drawPath(p, paint("#D9CFBC", 0.85))
    c.restore()
    c.drawOval(ov, paint(frame, 1, 5))
    c.drawOval(skia.Rect.MakeXYWH(-36, -46, 72, 92), paint("#8A6A2A", 1, 1.4))
    if a < 0.999:
        c.restore()
    c.restore()


D.ICONS.update({
    "hand": i_hand, "basin": i_basin, "scalpel": i_scalpel, "bed": i_bed, "doctor": i_doctor, "midwife": i_midwife,
    "priest": i_priest, "mother": i_mother, "bell": i_bell, "book": i_book, "letter": i_letter, "microscope": i_microscope,
    "germ": i_germ, "hospital": i_hospital, "gate": i_gate, "magnifier": i_magnifier, "badair": i_badair,
    "atmos": i_atmos, "brain": i_brain, "table": i_table, "portrait": i_portrait,
})


# ---------------------------------------------------------------- added for The Forgotten Lab #2 (HeLa): cells, lab, family
CYTO = "#D98C9A"      # stained cell body (pink)
CYTO_EDGE = "#8E4A5C"
NUCLEUS = "#6B3A7A"   # stained nucleus (purple)
MEDIUM = "#E58A86"    # pink culture medium


def draw_cell(c, x, y, r, a=1.0, col=CYTO, edge=CYTO_EDGE, nuc=NUCLEUS):
    """One round stained cell (pink body, purple nucleus) - stylised, not to scale."""
    if a <= 0.003 or r <= 0.5:
        return
    circle(c, x, y, r, col, 0.88 * a)
    circle(c, x, y, r, edge, 0.9 * a, max(1.2, r * 0.08))
    circle(c, x + r * 0.08, y - r * 0.05, r * 0.42, nuc, 0.9 * a)
    circle(c, x - r * 0.25, y - r * 0.3, r * 0.14, WHITE, 0.35 * a)


def i_cell(c, col=None, **kw):
    draw_cell(c, 0, 0, 44, col=col or CYTO)


def i_dish(c, col=None, **kw):
    """A glass Petri dish seen from above, with a few cells growing in it."""
    D._shadow_ellipse(c, 52, 110, 0.14)
    circle(c, 0, 0, 52, "#EAF2F2", 0.55)
    circle(c, 0, 0, 52, "#7E9A9E", 1, 3.2)
    circle(c, 0, 0, 46, "#7E9A9E", 0.6, 1.4)
    for x, y, r in ((-16, -10, 9), (2, -18, 8), (14, 2, 10), (-4, 12, 9), (-22, 12, 7), (22, -18, 7), (8, 24, 7)):
        draw_cell(c, x, y, r, col=col or CYTO)
    c.drawArc(skia.Rect.MakeXYWH(-44, -44, 88, 88), 200, 60, False, paint(WHITE, 0.7, 3))


def i_flask(c, col=None, label="HeLa", **kw):
    """A lab culture flask on its side, pink medium inside, with a handwritten-style label."""
    D._shadow_ellipse(c, 40, 110, 0.14)
    c.save(); c.rotate(-8)
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-50, -28, 76, 58), 8, 8))
    c.drawPath(body, paint("#EAF2F2", 0.6))
    c.save(); c.clipPath(body, doAntiAlias=True)
    rrect(c, -50, 6, 76, 30, 0, col or MEDIUM, 0.9)
    c.restore()
    c.drawPath(body, paint("#6E8487", 1, 3))
    rrect(c, 26, -12, 16, 22, 3, "#EAF2F2", 0.6); rrect(c, 26, -12, 16, 22, 3, "#6E8487", 1, 2.5)
    rrect(c, 40, -16, 14, 30, 3, "#3B6F8C"); rrect(c, 40, -16, 14, 30, 3, INK, 1, 2)
    if label:
        rrect(c, -40, -20, 44, 20, 3, "#F6F0E0")
        rrect(c, -40, -20, 44, 20, 3, "#8A7A60", 1, 1.4)
        text(c, label, -18, -10, "serif_i", 13, INK)
    c.restore()


def i_dna(c, col=None, **kw):
    """A double helix."""
    a_col, b_col = col or "#C9A24A", "#7FA7C9"
    pts_a, pts_b = [], []
    for i in range(41):
        y = -62 + i * 3.1
        ph = i / 40 * math.tau * 1.5
        pts_a.append((math.sin(ph) * 28, y)); pts_b.append((-math.sin(ph) * 28, y))
    for i in range(2, 40, 4):
        (xa, y), (xb, _) = pts_a[i], pts_b[i]
        line(c, xa, y, xb, y, "#B9A47E", 3.2)
    for pts, cc in ((pts_b, b_col), (pts_a, a_col)):
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.drawPath(p, paint(INK, 1, 10)); c.drawPath(p, paint(cc, 1, 6.5))


def i_tobacco(c, col=None, **kw):
    """A large tobacco leaf."""
    col = col or "#8A9A4A"
    p = skia.Path(); p.moveTo(0, 60); p.cubicTo(-58, 20, -46, -46, 0, -66); p.cubicTo(46, -46, 58, 20, 0, 60); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint("#3E4A1E", 1, 3))
    line(c, 0, 66, 0, -56, "#D8DDB0", 3.2)
    for y in (-36, -16, 4, 24):
        for s in (-1, 1):
            q = skia.Path(); q.moveTo(0, y + 10); q.quadTo(s * 18, y, s * 34, y - 10)
            c.drawPath(q, paint("#D8DDB0", 0.8, 2))


def i_virus(c, col=None, **kw):
    """A generic round virus particle with spikes (stylised)."""
    col = col or "#C97B5A"
    for k in range(14):
        ang = k / 14 * math.tau
        x0, y0 = math.cos(ang) * 34, math.sin(ang) * 34
        x1, y1 = math.cos(ang) * 50, math.sin(ang) * 50
        line(c, x0, y0, x1, y1, INK, 6); line(c, x0, y0, x1, y1, col, 3.4)
        circle(c, x1, y1, 6, INK); circle(c, x1, y1, 4.4, col)
    circle(c, 0, 0, 36, INK); circle(c, 0, 0, 33, col)
    for x, y in ((-12, -8), (10, -14), (6, 10), (-10, 14), (16, 2)):
        circle(c, x, y, 4.5, "#8C4A34", 0.8)


def i_scales(c, col=None, **kw):
    """Scales of justice."""
    col = col or GOLD
    D._shadow_ellipse(c, 56, 70, 0.14)
    rrect(c, -4, -50, 8, 100, 3, col); rrect(c, -4, -50, 8, 100, 3, INK, 1, 2)
    rrect(c, -26, 48, 52, 10, 4, col); rrect(c, -26, 48, 52, 10, 4, INK, 1, 2)
    line(c, -52, -40, 52, -40, INK, 7); line(c, -52, -40, 52, -40, col, 4)
    circle(c, 0, -54, 7, col); circle(c, 0, -54, 7, INK, 1, 2)
    for s in (-1, 1):
        x = s * 46
        line(c, x, -40, x - 16, 0, INK, 1.8); line(c, x, -40, x + 16, 0, INK, 1.8)
        c.drawArc(skia.Rect.MakeXYWH(x - 22, -12, 44, 24), 0, 180, True, paint(col))
        c.drawArc(skia.Rect.MakeXYWH(x - 22, -12, 44, 24), 0, 180, True, paint(INK, 1, 2))


def i_headstone(c, col=None, **kw):
    """A simple headstone in grass, with flowers."""
    col = col or "#A9A49A"
    D._shadow_ellipse(c, 50, 120, 0.16)
    p = skia.Path(); p.moveTo(-34, 50); p.lineTo(-34, -24); p.arcTo(skia.Rect.MakeXYWH(-34, -58, 68, 68), 180, 180, False)
    p.lineTo(34, 50); p.close()
    c.drawPath(p, paint(col)); c.drawPath(p, paint(INK, 1, 3))
    for y in (-14, -2, 10):
        line(c, -18, y, 18, y, "#6E6A62", 2.4, 0.7)
    rrect(c, -56, 46, 112, 10, 5, "#6F8A3E")
    for x, cc in ((-44, RED), (-36, GOLD), (40, WHITE), (47, RED)):
        line(c, x, 48, x, 34, "#4E6A2A", 2)
        circle(c, x, 32, 4.5, cc)


def i_medal(c, col=None, **kw):
    """An award medal with a ribbon."""
    col = col or GOLD
    for s, cc in ((-1, "#2F6F78"), (1, "#7FA7C9")):
        p = skia.Path(); p.moveTo(s * 6, -62); p.lineTo(s * 26, -62); p.lineTo(s * 10, -10); p.lineTo(-s * 6, -10); p.close()
        c.drawPath(p, paint(cc)); c.drawPath(p, paint(INK, 1, 2))
    circle(c, 0, 18, 36, "#C8901C"); circle(c, 0, 16, 36, col); circle(c, 0, 16, 36, INK, 1, 2.5)
    circle(c, 0, 16, 26, "#FFD36A", 0.7, 2.5)
    pth = skia.Path()
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = 15 if k % 2 == 0 else 6.5
        (pth.moveTo if k == 0 else pth.lineTo)(math.cos(ang) * rr, 16 + math.sin(ang) * rr)
    pth.close()
    c.drawPath(pth, paint("#9B6A0E"))


def draw_bust_woman(c, x, y, s, a=1.0, frame=GOLD, inner="#2A2119", fig="#0E0B08", glow="#6B5236"):
    """An oval portrait frame with a generic woman's silhouette (1940s-style short curled hair, small collar).
    A plain illustration, not anyone's likeness. s = frame height in px."""
    if a <= 0.003:
        return
    c.save(); c.translate(x, y); sc = s / 100; c.scale(sc, sc)
    if a < 0.999:
        c.saveLayerAlpha(skia.Rect.MakeXYWH(-50, -60, 100, 120), int(255 * a))
    ov = skia.Rect.MakeXYWH(-40, -50, 80, 100)
    g = skia.GradientShader.MakeRadial(skia.Point(0, -8), 52, [D.C(glow), D.C(inner)])
    c.drawOval(ov, skia.Paint(Shader=g, AntiAlias=True))
    c.save(); pth = skia.Path(); pth.addOval(ov); c.clipPath(pth, doAntiAlias=True)
    body = skia.Path(); body.moveTo(-38, 50); body.quadTo(-32, 24, -12, 20); body.lineTo(12, 20); body.quadTo(32, 24, 38, 50); body.close()
    c.drawPath(body, paint(fig))
    rrect(c, -6, 6, 12, 18, 3, fig)
    c.drawOval(skia.Rect.MakeXYWH(-13, -28, 26, 37), paint(fig))
    c.drawOval(skia.Rect.MakeXYWH(-19, -36, 38, 34), paint(fig))            # a 1940s bob: rounded top,
    rrect(c, -18.5, -22, 37, 30, 11, fig)                                     # softly curled ends
    for cx_, cy_ in ((-15, 6.5), (-8.5, 8.5), (8.5, 8.5), (15, 6.5)):
        circle(c, cx_, cy_, 4.6, fig)
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(-9 if sx < 0 else 0, 18, 9, 7), paint("#D9CFBC", 0.85))
    c.restore()
    c.drawOval(ov, paint(frame, 1, 5))
    c.drawOval(skia.Rect.MakeXYWH(-36, -46, 72, 92), paint("#8A6A2A", 1, 1.4))
    if a < 0.999:
        c.restore()
    c.restore()


def i_portrait_w(c, col=None, **kw):
    draw_bust_woman(c, 0, 0, 100)


def i_woman(c, col=None, **kw):
    """A woman in a 1940s dress (small figure, like the people in the other icons)."""
    col = col or "#6E5A4A"
    D._shadow_ellipse(c, 56, 60)
    p = skia.Path(); p.moveTo(-16, -20); p.quadTo(0, -26, 16, -20); p.lineTo(30, 54); p.lineTo(-30, 54); p.close()
    _figure(c, col, p)
    c.drawOval(skia.Rect.MakeXYWH(-15, -50, 30, 22), paint(col))


D.ICONS.update({
    "cell": i_cell, "dish": i_dish, "flask": i_flask, "dna": i_dna, "tobacco": i_tobacco, "virus": i_virus,
    "scales": i_scales, "headstone": i_headstone, "medal": i_medal, "portrait_w": i_portrait_w, "woman": i_woman,
})
