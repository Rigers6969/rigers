"""Day 17 - What Happens If You Hold In a Sneeze?  (What If Lab, sim 017)"""

SLUG = "what-if-lab-017-what-happens-if-you-hold-in-a-sneeze"
NUM = 17
TITLE = ("WHAT HAPPENS IF YOU", "HOLD IN A SNEEZE?")
TITLE_SIZE = 96
HUD = "AIRWAY PRESSURE · LIVE"
MOOD = "mystery"
LOOP_TITLE = True
COVER_AT = 0.8

LINES = [
    dict(text="What happens if you pinch your nose and hold in a sneeze?", shots=[1]),
    dict(text="A normal sneeze blasts air out at up to 160 kilometers per hour.", shots=[2]),
    dict(text="Block the exit, and all that pressure has nowhere to go.", shots=[3]),
    dict(text="Pressure inside your airways can jump up to 24 times higher.", shots=[4]),
    dict(text="That shockwave shoots straight toward your sinuses and your ears.", shots=[5]),
    dict(text="In rare cases, doctors have seen ruptured eardrums and even popped throat tissue.", shots=[6]),
    dict(text="Your heart does not actually stop when you sneeze — that part is a myth.", shots=[7]),
    dict(text="So next time, grab a tissue and let it out. Do you hold yours in?", shots=[8]),
]
KEYS = ["pinch", "nose", "sneeze", "160", "block", "exit", "pressure", "24", "times", "shockwave",
        "sinuses", "ears", "rare", "eardrums", "heart", "myth", "tissue", "out"]
PUNCH = ["160", "nowhere", "24", "shockwave", "ears", "eardrums", "myth", "out"]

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
        return dict(label="SNEEZE AIR SPEED", value=f"{v} KM/H", color=CYN, sub="LIKE A CATEGORY 2 HURRICANE GUST")
    if s == 3:
        return dict(label="EXIT BLOCKED", value="TRAPPED", size=130, color=ORG, vcolor=ORG, sub="PRESSURE REDIRECTS INWARD")
    if s == 4:
        v = 1 + int(23 * ease(u * 1.25))
        return dict(label="AIRWAY PRESSURE", value=f"{v}×", bar=v / 24, color=RED if v > 12 else ORG,
                    vcolor=RED if v > 12 else (255, 255, 255), sub="UP TO 24× HIGHER THAN A NORMAL SNEEZE")
    if s == 5:
        return dict(label="SHOCKWAVE TARGET", value="EARS & SINUSES", size=105, color=RED, vcolor=RED, sub="EUSTACHIAN TUBES TAKE THE HIT")
    if s == 6:
        return dict(label="RARE INJURIES", value="EARDRUM", size=125, color=RED, vcolor=RED, sub="DOCUMENTED IN MEDICAL CASE REPORTS")
    if s == 7:
        return dict(label="DOES YOUR HEART STOP?", value="MYTH", size=140, color=GRN, vcolor=GRN, sub="RHYTHM BRIEFLY SHIFTS · NEVER STOPS")
    if s == 8:
        return dict(label="VERDICT", value="LET IT OUT", size=125, color=YEL, vcolor=YEL, sub="INTO A TISSUE OR YOUR ELBOW")
    return None


def draw(d, k, shot, t, T, ctx):
    return


def fx(ctx):
    sh = {s.id: s for s in ctx.shots}
    return {
        "shake": [(sh[2].start + 0.5, 0.45), (sh[4].start + 0.4, 0.8), (sh[5].start + 0.3, 0.65)],
        "flash": [(sh[4].start + 0.4, 0.35), (sh[7].start + 0.4, 0.25)],
    }


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [
        ("boom", 0.0, 0.5, 55),
        ("whoosh", sh[2].start + 0.2),
        ("riser", sh[3].start, 1.0),
        ("boom", sh[4].start + 0.4, 0.9, 44),
        ("glitch", sh[4].start + 0.42),
        ("boom", sh[5].start + 0.3, 0.6, 54),
        ("beep", sh[7].start + 0.4, 1318.5, 0.28),
        ("shimmer", sh[7].start + 0.45),
        ("riser", sh[8].start, 0.9),
    ]


UPLOAD = {
    "title": "What Happens If You Hold In a Sneeze? 🤧💥",
    "description": (
        "Pinching your nose to stifle a sneeze forces high-speed airway pressure back toward your "
        "sinuses and Eustachian tubes — up to 24 times higher pressure than a normal sneeze. "
        "Simplified science explainer; not medical advice.\n\n"
        "#whatif #science #humanbody #sneeze #shorts"
    ),
    "tags": ["what happens if you hold in a sneeze", "holding a sneeze", "human body facts", "what if", "deep field44", "shorts"],
    "pinned": "Be honest — do you stifle your sneezes in public or let them rip? 🤧👇",
}
