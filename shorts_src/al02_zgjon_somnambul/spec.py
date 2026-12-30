"""AL 02 - Çfarë Ndodh Nëse Zgjon Një Somnambul? (Albanian 3D GLSL Short · Ilir Viral Fast)"""

SLUG = "albanian-3d-002-cfare-ndodh-nese-zgjon-nje-somnambul"
NUM = 2
TITLE = ("ÇFARË NDODH NËSE", "ZGJON NJË SOMNAMBUL?")
TITLE_SIZE = 86
HUD = "GJUMI I THELLË · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

VOICE = "sq-AL-IlirNeural"
RATE = "+14%"
PITCH = "+2Hz"

LINES = [
    dict(text="Gjithë jetën na kanë thënë të mos zgjojmë kurrë një somnambul — por ja çfarë ndodh vërtet.", shots=[1]),
    dict(text="Miti i vjetër thotë se mund të pësojnë atak në zemër nga tronditja.", shots=[2]),
    dict(text="Në fakt, kjo nuk është e vërtetë — nuk ka asnjë rast të regjistruar.", shots=[3]),
    dict(text="Kur dikush ecën në gjumë, pjesa e lëvizjes në tru është zgjuar, por pjesa e vetëdijes po fle thellë.", shots=[4]),
    dict(text="Sytë i kanë hapur, por askush nuk është vërtet në shtëpi.", shots=[5]),
    dict(text="Nëse i tund ose u bërtet, zgjohen në panik total dhe mund të godasin nga frika.", shots=[6]),
    dict(text="Dhe më e çuditshmja? Në mëngjes nuk do të mbajnë mend asgjë.", shots=[7]),
    dict(text="Rreziku i vërtetë nuk je ti — janë shkallët dhe dyert e hapura.", shots=[8]),
    dict(text="Prandaj kapja krahun butësisht dhe ktheje ngadalë në krevat.", shots=[9]),
    dict(text="A ke njohur ndonjëherë dikë që ecën në gjumë? — dhe prandaj...", shots=[10]),
]
KEYS = ["somnambul", "atak", "zemër", "miti", "vërtetë", "tru", "sytë", "panik",
        "frika", "mbajnë", "shkallët", "krevat", "gjumë"]
PUNCH = ["kurrë", "atak", "vërtetë", "panik", "asgjë", "shkallët", "krevat"]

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
        return dict(label="MITI I VJETËR", value="ATAK ZEMRE?", size=105, color=RED, vcolor=RED, sub="A TË VRITET VËRTET NGA TRONDITJA?")
    if s == 3:
        return dict(label="E VËRTETA MJEKËSORE", value="MIT", size=145, color=GRN, vcolor=GRN, sub="ZERO RASTE TË REGJISTRUARA")
    if s == 4:
        return dict(label="TRURI NË GJUMË", value="50 / 50", size=130, color=CYN, vcolor=CYN, sub="LËVIZJA ZGJUAR · VETËDIJA NË GJUMË")
    if s == 5:
        return dict(label="SYTË HAPUR", value="NË GJUMË", size=115, color=ORG, vcolor=ORG, sub="TRURI NUK E KUPTON KU NDODHET")
    if s == 6:
        return dict(label="NËSE E TUND", value="PANIK", size=135, color=RED, vcolor=RED, sub="MUND TË GODASË NGA FRIKA")
    if s == 7:
        return dict(label="NË MËNGJES", value="0% KUJTESË", size=110, color=CYN, vcolor=CYN, sub="NUK MBAJNË MEND ASGJË")
    if s == 8:
        return dict(label="RREZIKU I VËRTETË", value="SHKALLËT", size=115, color=RED, vcolor=RED, sub="RRËZIME · DYER TË HAPURA")
    if s == 9:
        return dict(label="ÇFARË TË BËSH", value="KTHEJE NË KREVAT", size=86, color=GRN, vcolor=GRN, sub="BUTËSISHT · PA ZHURMË")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[2].start + 0.3, 0.45), (sh[6].start + 0.25, 0.8), (sh[8].start + 0.3, 0.55)],
        "flash": [(sh[3].start + 0.3, 0.28), (sh[6].start + 0.25, 0.4)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 50),
        ("boom", sh[2].start + 0.3, 0.6, 52),
        ("beep", sh[3].start + 0.3, 1318.5, 0.25),
        ("shimmer", sh[3].start + 0.35),
        ("riser", sh[5].start, 1.0),
        ("boom", sh[6].start + 0.25, 0.9, 42),
        ("glitch", sh[6].start + 0.28),
        ("whoosh", sh[7].start + 0.2),
        ("boom", sh[8].start + 0.3, 0.7, 46),
        ("shimmer", sh[9].start + 0.35),
    ]


UPLOAD = {
    "title": "Çfarë Ndodh Nëse Zgjon Një Somnambul? 🌙🚶 #shorts",
    "description": (
        "Miti se zgjimi i një somnambuli shkakton atak në zemër është i rremë — por zgjimi i papritur "
        "shkakton panik dhe konfuzion ekstrem. Ja çfarë duhet të bësh vërtet. Shpjegim shkencor (jo këshillë mjekësore).\n\n"
        "#shqip #fakte #shkence #gjumi #kuriozitete #shorts #tiktokalbania"
    ),
    "tags": ["cfare ndodh nese zgjon nje somnambul", "somnambul", "fakte shkencore shqip", "gjumi", "shorts shqip"],
    "pinned": "A ke ecur ndonjëherë në gjumë ose a ke njohur dikë që ecën në gjumë? 🌙👇",
}
