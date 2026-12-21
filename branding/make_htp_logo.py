"""How They Profit channel logo (YouTube profile picture). Run: python make_htp_logo.py"""
import math
from pathlib import Path
import skia

R = Path(__file__).resolve().parents[1]
ANTON = skia.Typeface.MakeFromFile(str(R / "fonts" / "Anton-Regular.ttf"))
S = 1600
NAVY, NAVY2, GOLD, GOLD2, GOLDD, RED, GREEN, WHITE = "#0B1220", "#1E2C4A", "#FFC83D", "#FFE08A", "#C98A12", "#FF4D3D", "#2BD47D", "#FFFFFF"


def col(h, a=1.0):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a * 255))


def P(h, a=1.0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


def bg(c):
    c.drawRect(skia.Rect.MakeWH(S, S), skia.Paint(Shader=skia.GradientShader.MakeRadial(
        (S * 0.5, S * 0.42), S * 0.75, [col(NAVY2), col(NAVY)])))


def coin(c, x, y, r):
    sh = P("#000000", 0.45); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))
    c.drawCircle(x + 10, y + 34, r, sh)
    c.drawCircle(x, y + r * 0.09, r, P(GOLDD))                      # coin edge (thickness)
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x - r, y - r), (x + r, y + r)], [col(GOLD2), col(GOLD), col("#E9A818")])))
    c.drawCircle(x, y, r * 0.82, P(GOLDD, 0.55, r * 0.035))         # inner ring
    f = skia.Font(ANTON, r * 1.25)
    w = f.measureText("$")
    m = f.getMetrics(); base = y - (m.fAscent + m.fDescent) / 2
    c.drawString("$", x - w / 2 + 6, base + 8, f, P(GOLDD))
    c.drawString("$", x - w / 2, base, f, P("#7A4E00"))
    # shine
    c.save(); c.clipPath(skia.Path().addCircle(x, y, r))
    p = skia.Path(); p.moveTo(x - r, y - r * 0.2); p.lineTo(x - r * 0.2, y - r); p.lineTo(x + r * 0.05, y - r); p.lineTo(x - r, y + r * 0.05); p.close()
    c.drawPath(p, P(WHITE, 0.28)); c.restore()


def glass(c, x, y, r):
    # magnifying glass: lens over the coin, handle to the lower right
    a = math.radians(45)
    hx0, hy0 = x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02
    hx1, hy1 = x + math.cos(a) * r * 1.95, y + math.sin(a) * r * 1.95
    sh = P("#000000", 0.4, r * 0.34); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
    c.drawLine(hx0 + 8, hy0 + 26, hx1 + 8, hy1 + 26, sh)
    c.drawLine(hx0, hy0, hx1, hy1, P(RED, 1, r * 0.3))
    c.drawLine(hx0, hy0, hx0 + (hx1 - hx0) * 0.25, hy0 + (hy1 - hy0) * 0.25, P("#B92B20", 1, r * 0.3))
    c.drawCircle(x, y, r, P(WHITE, 0.12))                          # glass tint
    c.drawCircle(x, y, r, P(WHITE, 1, r * 0.13))                   # rim
    c.drawArc(skia.Rect.MakeXYWH(x - r * 0.72, y - r * 0.72, r * 1.44, r * 1.44), 200, 55, False, P(WHITE, 0.6, r * 0.07))


def chart(c):
    # rising bars + arrow behind the coin
    bw, base = 150, 1210
    for i, (h, cl) in enumerate(((230, "#31415F"), (360, "#3A4D72"), (500, "#445A86"))):
        x = 300 + i * 200
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, base - h, bw, h), 22, 22), P(cl))
    p = skia.Path(); p.moveTo(300, 1000); p.lineTo(560, 840); p.lineTo(760, 900); p.lineTo(1180, 520)
    c.drawPath(p, P(GREEN, 1, 54) if False else _stroke(GREEN, 54))
    ah = skia.Path(); ah.moveTo(1265, 440); ah.lineTo(1095, 470); ah.lineTo(1235, 610); ah.close()
    c.drawPath(ah, P(GREEN))


def _stroke(h, w):
    p = P(h, 1, w); p.setStrokeJoin(skia.Paint.kRound_Join); return p


def logo_a(path):
    surf = skia.Surface(S, S); c = surf.getCanvas()
    bg(c)
    chart(c)
    coin(c, 740, 760, 330)
    glass(c, 740, 760, 405)
    surf.makeImageSnapshot().save(str(path))


def logo_b(path):
    surf = skia.Surface(S, S); c = surf.getCanvas()
    c.drawRect(skia.Rect.MakeWH(S, S), P(RED))
    c.drawRect(skia.Rect.MakeWH(S, S), skia.Paint(Shader=skia.GradientShader.MakeRadial((S * 0.5, S * 0.4), S * 0.8,
               [col("#FF6A4D"), col("#D9261A")])))
    f = skia.Font(ANTON, 560)
    txt = "HTP"
    w = f.measureText(txt); m = f.getMetrics(); base = 640 - (m.fAscent + m.fDescent) / 2
    sh = P("#000000", 0.35); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20))
    c.drawString(txt, (S - w) / 2 + 10, base + 22, f, sh)
    c.drawString(txt, (S - w) / 2, base, f, P(WHITE))
    coin(c, 800, 1150, 170)
    surf.makeImageSnapshot().save(str(path))


if __name__ == "__main__":
    out = R / "branding"
    logo_a(out / "How They Profit - logo A big.png")
    logo_b(out / "How They Profit - logo B big.png")
    print("ok")
