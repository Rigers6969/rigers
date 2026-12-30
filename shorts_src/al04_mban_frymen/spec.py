"""AL 04 - Çfarë Ndodh Nëse Mban Frymën? (Albanian 3D GLSL Short · Ilir Viral Fast)"""

SLUG = "albanian-3d-004-cfare-ndodh-nese-mban-frymen"
NUM = 4
TITLE = ("ÇFARË NDODH NËSE", "MBAN FRYMËN?")
TITLE_SIZE = 94
HUD = "OKSIGJENI NË GJAK · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

VOICE = "sq-AL-IlirNeural"
RATE = "+14%"
PITCH = "+2Hz"

LINES = [
    dict(text="Ja çfarë ndodh vërtet brenda trupit tënd sekondë pas sekonde kur mban frymën.", shots=[1]),
    dict(text="Për tridhjetë sekondat e para, niveli i oksigjenit pothuajse nuk bie fare.", shots=[2]),
    dict(text="Në gjashtëdhjetë sekonda, grumbullohet dioksidi i karbonit — dhe pikërisht AI të bën të marrësh frymë, jo mungesa e oksigjenit.", shots=[3]),
    dict(text="Rrahjet e zemrës ngadalësohen vetë me një refleks të lashtë që e ndajmë me balenat.", shots=[4]),
    dict(text="Në minutën e dytë, shpretka shtrydh qeliza shtesë të kuqe gjaku direkt në venat e tua.", shots=[5]),
    dict(text="Pas minutës së tretë, truri nis të ruajë oksigjenin vetëm për organet kryesore.", shots=[6]),
    dict(text="Prandaj nuk mund ta mbash frymën përgjithmonë — truri të detyron të marrësh frymë vetë.", shots=[7]),
    dict(text="Zhytësit profesionistë arrijnë mbi dhjetë minuta. Sa është rekordi yt?", shots=[8]),
]
KEYS = ["trupit", "frymën", "tridhjetë", "oksigjenit", "gjashtëdhjetë", "karbonit", "zemrës",
        "balenat", "dytë", "shpretka", "tretë", "truri", "dhjetë", "rekordi"]
PUNCH = ["tridhjetë", "gjashtëdhjetë", "AI", "balenat", "shpretka", "tretë", "dhjetë"]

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
        v = int(30 * ease(u * 1.25))
        return dict(label="0:30 · OKSIGJENI", value="99%", color=GRN, vcolor=GRN, sub=f"{v} SEKONDA · ENDE I PLOTË")
    if s == 3:
        v = 30 + int(30 * ease(u * 1.2))
        return dict(label="RRITJA E CO₂", value=f"{v} SEK", bar=v / 120, color=ORG, vcolor=ORG, sub="CO₂ SHKAKTON NEVOJËN PËR FRYMË")
    if s == 4:
        bpm = 72 - int(18 * ease(u * 1.2))
        return dict(label="REFLEKSI I BALENËS", value=f"{bpm} BPM", color=CYN, vcolor=CYN, sub="ZEMRA NGADALËSOHET PËR TË RUAJTUR O₂")
    if s == 5:
        return dict(label="2:00 · SHPRETKA", value="+10% GJAK", size=115, color=YEL, vcolor=YEL, sub="LËSHON QELIZA SHTESË OKSIGJENI")
    if s == 6:
        return dict(label="3:00+ · EMERGJENCË", value="TRURI PARI", size=110, color=RED, vcolor=RED, sub="GJAKU SHKON TE ORGANET KRYESORE")
    if s == 7:
        return dict(label="MBROJTJA E TRURIT", value="AUTOMATIKE", size=105, color=GRN, vcolor=GRN, sub="TRURI TË DETYRON TË MARRËSH FRYMË")
    if s == 8:
        return dict(label="REKORDI BOTËROR", value="11+ MIN", size=130, color=YEL, vcolor=YEL, sub="MOS E PROVO KURRË VETËM NË UJË")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[3].start + 0.4, 0.45), (sh[6].start + 0.35, 0.7)],
        "flash": [(sh[5].start + 0.35, 0.3), (sh[7].start + 0.35, 0.28)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 52),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.3, 0.6, 46),
        ("shimmer", sh[5].start + 0.35),
        ("boom", sh[6].start + 0.35, 0.8, 42),
        ("beep", sh[7].start + 0.35, 1174.6, 0.25),
        ("riser", sh[8].start, 0.9),
    ]


UPLOAD = {
    "title": "Çfarë Ndodh Brenda Trupit Kur Mban Frymën? 🫁⏱️ #shorts",
    "description": (
        "Shumica mendojnë se mungesa e oksigjenit të bën të marrësh frymë — në fakt është rritja e dioksidit të karbonit. "
        "Ndërkohë zemra ngadalësohet si te balenat dhe shpretka lëshon qeliza të reja gjaku. "
        "Shpjegim shkencor (mos e praktiko kurrë në ujë; jo këshillë mjekësore).\n\n"
        "#shqip #fakte #shkence #trupi #kuriozitete #shorts #tiktokalbania"
    ),
    "tags": ["cfare ndodh kur mban frymen", "fakte shkencore shqip", "trupi i njeriut", "shkence shqip", "shorts shqip"],
    "pinned": "Sa sekonda e mban dot frymën rehatshëm? Shkruaje rekordin tënd poshtë 👇🫁",
}
