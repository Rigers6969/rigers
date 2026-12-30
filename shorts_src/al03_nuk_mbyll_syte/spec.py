"""AL 03 - Çfarë Ndodh Nëse Nuk Mbyll Sytë? (Albanian 3D GLSL Short · Ilir Viral Fast)"""

SLUG = "albanian-3d-003-cfare-ndodh-nese-nuk-mbyll-syte"
NUM = 3
TITLE = ("ÇFARË NDODH NËSE", "NUK MBYLL SYTË?")
TITLE_SIZE = 92
HUD = "MONITORIMI I SYRIT · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

VOICE = "sq-AL-IlirNeural"
RATE = "+14%"
PITCH = "+2Hz"

LINES = [
    dict(text="Provo të mos i mbyllësh sytë ndërsa sheh këtë video — ja çfarë ndodh sekondë pas sekonde.", shots=[1]),
    dict(text="Normalisht ti i mbyll sytë pesëmbëdhjetë herë çdo minutë pa e vënë re fare.", shots=[2]),
    dict(text="Pas vetëm dhjetë sekondash, shtresa e hollë e lotëve mbi sy fillon të çahet.", shots=[3]),
    dict(text="Në tridhjetë sekonda, shikimi mjegullohet dhe nervat japin një djegie të fortë.", shots=[4]),
    dict(text="Në gjashtëdhjetë sekonda, sytë përmbyten me lot emergjence për të larë pluhurin.", shots=[5]),
    dict(text="Sepse kornea nuk ka enë gjaku — ajo merr oksigjen direkt nga lotët e tu.", shots=[6]),
    dict(text="Nëse i mban hapur me orë të tëra, sipërfaqja thahet si xham i plasaritur.", shots=[7]),
    dict(text="Sa sekonda durore pa i mbyllur sytë? Shkruaje në koment — dhe prandaj...", shots=[8]),
]
KEYS = ["provo", "sytë", "pesëmbëdhjetë", "dhjetë", "lotëve", "tridhjetë", "mjegullohet",
        "gjashtëdhjetë", "emergjence", "kornea", "oksigjen", "xham", "sekonda", "koment"]
PUNCH = ["provo", "dhjetë", "tridhjetë", "gjashtëdhjetë", "oksigjen", "xham", "koment"]

YEL, RED, GRN, CYN, ORG = (255, 212, 0), (255, 72, 64), (90, 235, 130), (80, 220, 255), (255, 150, 40)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def params(k, shot, ctx):
    return [], []


def hud(k, shot, t, T, ctx):
    u = min(max(t / max(shot.dur, 1e-3), 0), 1)
    s = shot.id
    if s == 2:
        v = int(15 * ease(u * 1.3))
        return dict(label="RITMI NORMAL", value=f"{v}/MIN", color=CYN, sub="MBI 14,000 HERË ÇDO DITË")
    if s == 3:
        v = int(10 * ease(u * 1.2))
        return dict(label="PA MBYLLUR SYTË", value=f"{v} SEK", color=ORG, sub="SHTRESA E LOTËVE FILLON TË ÇAHET")
    if s == 4:
        v = 10 + int(20 * ease(u * 1.2))
        return dict(label="THARJA E KORNESË", value=f"{v} SEK", bar=v / 60, color=ORG, vcolor=ORG, sub="SHIKIM I MJEGULLT · DJEGIE")
    if s == 5:
        v = 30 + int(30 * ease(u * 1.2))
        return dict(label="LOT EMERGJENCE", value=f"{v} SEK", bar=1.0, color=CYN, vcolor=CYN, sub="GJËNDRAT E LOTËVE AKTIVIZOHEN")
    if s == 6:
        return dict(label="ZERO ENË GJAKU", value="O₂ LOTË", size=120, color=GRN, vcolor=GRN, sub="KORNEA MERR OKSIGJEN NGA LAGËSHTIA")
    if s == 7:
        return dict(label="ME ORË HAPUR", value="DËMTIM", size=125, color=RED, vcolor=RED, sub="QELIZAT E SIPËRFAQES THAHEN")
    if s == 8:
        return dict(label="SFIDA JOTE", value="SA SEK?", size=125, color=YEL, vcolor=YEL, sub="SHKRUAJE REKORDIN NË KOMENT")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[4].start + 0.4, 0.45), (sh[7].start + 0.3, 0.7)],
        "flash": [(sh[5].start + 0.35, 0.3), (sh[8].start + 0.25, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 55),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.4, 0.7, 50),
        ("shimmer", sh[5].start + 0.35),
        ("beep", sh[6].start + 0.3, 1046.5, 0.25),
        ("boom", sh[7].start + 0.3, 0.85, 44),
        ("riser", sh[8].start, 0.8),
    ]


UPLOAD = {
    "title": "Sa Sekonda Duron Pa I Mbyllur Sytë? 👁️⏱️ #shorts",
    "description": (
        "Kornea e syrit nuk ka enë gjaku — ajo merr oksigjen direkt nga shtresa mikroskopike e lotëve. "
        "Ja çfarë ndodh sekondë pas sekonde nëse nuk i mbyll sytë. Shpjegim shkencor (jo këshillë mjekësore).\n\n"
        "#shqip #fakte #shkence #trupi #kuriozitete #shorts #tiktokalbania"
    ),
    "tags": ["cfare ndodh nese nuk mbyll syte", "fakte shkencore shqip", "trupi i njeriut", "sfida", "shorts shqip"],
    "pinned": "Trego të vërtetën — sa sekonda durore pa i mbyllur sytë gjatë kësaj videoje? 👁️⏱️👇",
}
