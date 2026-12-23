"""The Forgotten Lab - Vivien Thomas (1910-1985). Nov 29, 1944 blue-baby operation, Johns Hopkins; stood on a step stool behind Alfred Blalock; paid and
classified as a janitor earlier; honorary Doctor of Laws and instructor of surgery 1976 (JHU, VUMC, ACC). Rivals: 690K and 322K views in 2 weeks."""
from draw import RED, GOLD, GREEN
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-012-vivien-thomas"
TITLE = "The man standing behind the surgeon knew more than him"
HOOK = "He knew more than the surgeon"
SCENES = [
    dict(kind="statement", dark=True, lead=0.05, heads=[dict(text="THE SURGEON HAD DONE IT ONCE", at=0.0, size=80), dict(text="THE MAN BEHIND HIM: HUNDREDS", at="hundreds", size=76, hl={"hundreds": GOLD})],
         lines=["The surgeon had practised this operation once. The man standing behind him had done it hundreds of times."]),
    dict(kind="portrait", dark=True, name=["VIVIEN", "THOMAS"], name_size=120, years="1910  –  1985", beard="none", plate="LAB TECHNICIAN",
         info=[dict(text="NO MEDICAL DEGREE", at="degree"), dict(text="PAID AS A JANITOR", at="janitor")],
         lines=["His name was Vivien Thomas. He had no medical degree, and for years he was paid as a janitor."]),
    dict(kind="stampicon", dark=True, icon="mother", size=460, y=520, icon_at=0.1, title="BALTIMORE, 1944", title_at="forty-four",
         lines=["In nineteen forty-four, a tiny baby girl was turning blue. Her heart couldn't send enough blood to her lungs."]),
    dict(kind="statement", dark=True, icon="scalpel", icon_size=250, heads=[dict(text="STEP BY STEP, FROM A STOOL", at="stool", size=84, hl={"stool": GOLD})],
         lines=["The surgeon, Alfred Blalock, wanted Thomas right behind him. So he stood on a stool, and guided him, step by step."]),
    dict(kind="stampicon", dark=True, icon="medal", size=460, y=520, icon_at=0.2, title="HONOURED IN 1976", title_at="seventy-six",
         lines=["The operation went on to save thousands of children. His honorary doctorate came in nineteen seventy-six, thirty-two years later."]),
]
UPLOAD = {"title": "The Man Behind the Surgeon Knew More Than Him 🫀 #shorts",
          "description": "Vivien Thomas worked out the 'blue baby' operation in the lab. On November 29, 1944, at Johns Hopkins, he stood on a step stool behind surgeon Alfred Blalock and guided him. Dr. Helen Taussig had brought them the problem. Thomas received an honorary doctorate in 1976.\n\n#history #vivienthomas #heartsurgery #medicine #shorts",
          "tags": ["vivien thomas", "alfred blalock", "helen taussig", "blue baby operation", "medical history", "the forgotten lab"],
          "pinned": "Did you learn his name in school? 👇"}
