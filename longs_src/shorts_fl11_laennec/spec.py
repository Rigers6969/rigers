"""The Forgotten Lab - Rene Laennec (1781-1826). 1816 rolled paper tube; died of tuberculosis Aug 13, 1826; his nephew is said to have heard it with the
stethoscope (Cardiology Journal 2007). Rival on the stethoscope: 28K views with 223 subs in 2 days."""
from draw import RED, GOLD, GREEN
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-011-laennec-stethoscope"
TITLE = "The stethoscope told its inventor he was dying"
HOOK = "His invention heard him dying"
SCENES = [
    dict(kind="portrait", dark=True, lead=0.05, name=["RENÉ", "LAENNEC"], name_size=120, years="1781  –  1826", beard="none", plate="DOCTOR, PARIS",
         info=[dict(text="MADE THE STETHOSCOPE", at="stethoscope"), dict(text="THEN GOT SICK HIMSELF", at="dying")],
         lines=["This doctor invented the stethoscope. Ten years later, it showed that he was dying."]),
    dict(kind="stampicon", dark=True, icon="woman", size=460, y=520, icon_at=0.1, title="PARIS, 1816", title_at="sixteen",
         lines=["In eighteen sixteen, he had to listen to a young woman's heart. Doctors did that with an ear on the chest. He thought it was improper."]),
    dict(kind="statement", dark=True, heads=[dict(text="A ROLLED SHEET OF PAPER", at="rolled", size=90, hl={"paper": GOLD}), dict(text="LOUDER THAN HIS EAR", at="louder", size=90)],
         lines=["So he rolled up some paper. And her heart sounded louder than ever."]),
    dict(kind="statement", dark=True, heads=[dict(text="HE LEARNED THE SOUND", at="learned", size=92), dict(text="OF SICK LUNGS", at="lungs", hl={"sick": RED})],
         lines=["He built it out of wood, and learned the sound of sick lungs. Above all, tuberculosis."]),
    dict(kind="stampicon", dark=True, icon="headstone", size=480, y=520, icon_at="nephew", title="TUBERCULOSIS, AGE 45", title_at="forty-five",
         lines=["Then he got sick himself. It's said that his nephew listened with the stethoscope, and heard it. He died at forty-five."]),
]
UPLOAD = {"title": "His Own Invention Told Him He Was Dying 🩺💀 #shorts",
          "description": "René Laennec made the first stethoscope in Paris in 1816, from a rolled sheet of paper. He used it to study diseases of the chest, including tuberculosis. He died of tuberculosis in 1826, aged 45. According to later accounts, his nephew made the diagnosis with a stethoscope.\n\n#history #stethoscope #laennec #medicine #shorts",
          "tags": ["laennec", "stethoscope", "who invented the stethoscope", "tuberculosis", "medical history", "the forgotten lab"],
          "pinned": "Would you want to know? 👇"}
