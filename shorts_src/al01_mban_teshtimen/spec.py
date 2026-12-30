"""AL 01 - Çfarë Ndodh Nëse Mban Teshtimën? (Albanian 3D GLSL Short · Ilir Viral Fast)"""

SLUG = "albanian-3d-001-cfare-ndodh-nese-mban-teshtimen"
NUM = 1
TITLE = ("ÇFARË NDODH NËSE", "MBAN TESHTIMËN?")
TITLE_SIZE = 92
HUD = "PRESIONI I AJRIT · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

VOICE = "sq-AL-IlirNeural"
RATE = "+14%"
PITCH = "+2Hz"

LINES = [
    dict(text="Kurrë mos e mbyll hundën për të mbajtur një teshtimë — ja çfarë ndodh brenda tre sekondave.", shots=[1]),
    dict(text="Një teshtimë normale e nxjerr ajrin me njëqind e gjashtëdhjetë kilometra në orë.", shots=[2]),
    dict(text="Blloko daljen, dhe gjithë ai presion nuk ka nga të shkojë.", shots=[3]),
    dict(text="Presioni brenda rrugëve të frymëmarrjes rritet deri në njëzet e katër herë.", shots=[4]),
    dict(text="Kjo valë goditëse kthehet mbrapsht direkt drejt sinuseve dhe veshëve të tu.", shots=[5]),
    dict(text="Në raste të rralla, mjekët kanë parë daulle veshi të çara dhe dëmtime në fyt.", shots=[6]),
    dict(text="Zemra jote nuk ndalon kur teshtin — ky është vetëm një mit.", shots=[7]),
    dict(text="Prandaj herën tjetër, lëre të dalë lirshëm — dhe prandaj...", shots=[8]),
]
KEYS = ["kurrë", "hundën", "teshtimë", "160", "gjashtëdhjetë", "blloko", "presion", "24",
        "katër", "valë", "veshëve", "daulle", "zemra", "mit", "lirshëm"]
PUNCH = ["kurrë", "gjashtëdhjetë", "blloko", "katër", "valë", "daulle", "mit"]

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
        v = int(160 * ease(u * 1.3))
        return dict(label="SHPEJTËSIA E AJRIT", value=f"{v} KM/H", color=CYN, sub="SI NJË URAGAN I KATEGORISË 2")
    if s == 3:
        return dict(label="DALJA E BLLOKUAR", value="KURTH", size=130, color=ORG, vcolor=ORG, sub="PRESIONI KTHEHET BRENDA")
    if s == 4:
        v = 1 + int(23 * ease(u * 1.25))
        return dict(label="PRESIONI I AJRIT", value=f"{v}×", bar=v / 24, color=RED if v > 12 else ORG,
                    vcolor=RED if v > 12 else (255, 255, 255), sub="DERI NË 24× MË I LARTË SE NORMALJA")
    if s == 5:
        return dict(label="OBJEKTIVI I VALËS", value="VESHËT", size=120, color=RED, vcolor=RED, sub="SINUSET DHE TUBAT E VESHIT")
    if s == 6:
        return dict(label="RASTE TË RRALLA", value="RREZIK", size=125, color=RED, vcolor=RED, sub="DAULLE VESHI E ÇARË · FYTI")
    if s == 7:
        return dict(label="A NDALON ZEMRA?", value="MIT", size=145, color=GRN, vcolor=GRN, sub="RITMI NDRYSHON · NUK NDALON KURRË")
    if s == 8:
        return dict(label="KËSHILLA", value="LËRE TË DALË", size=105, color=YEL, vcolor=YEL, sub="NË NJË FACOLETË OSE BËRRYL")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[2].start + 0.4, 0.45), (sh[4].start + 0.35, 0.8), (sh[5].start + 0.3, 0.65)],
        "flash": [(sh[4].start + 0.35, 0.35), (sh[7].start + 0.35, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.55, 55),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.35, 0.9, 44),
        ("glitch", sh[4].start + 0.38),
        ("boom", sh[5].start + 0.3, 0.6, 54),
        ("beep", sh[7].start + 0.35, 1318.5, 0.28),
        ("shimmer", sh[7].start + 0.4),
        ("riser", sh[8].start, 0.8),
    ]


UPLOAD = {
    "title": "Çfarë Ndodh Nëse Mban Teshtimën? 🤧💥 #shorts",
    "description": (
        "Kur mbyll hundën për të mbajtur një teshtimë, presioni i ajrit rritet deri në 24 herë "
        "dhe kthehet drejt sinuseve dhe veshëve. Shpjegim shkencor i thjeshtuar; jo këshillë mjekësore.\n\n"
        "#shkence #trupi #shqip #fakte #shorts"
    ),
    "tags": ["cfare ndodh nese mban teshtimen", "fakte shkencore shqip", "trupi i njeriut", "shqip", "shorts"],
    "pinned": "Trego të vërtetën — e mban teshtimën në publik apo e lë të dalë? 🤧👇",
}
