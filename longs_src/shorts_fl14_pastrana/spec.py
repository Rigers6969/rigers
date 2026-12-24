"""The Forgotten Lab - Julia Pastrana, d. Moscow, March 1860, days after her baby; both embalmed and exhibited by husband/manager Theodore Lent; remains later
in Norway; buried in Sinaloa de Leyva, Mexico, February 2013 after a campaign by artist Laura Anderson Barbata (NBC, TIME, RTE, Wikipedia).
Same theme as our best Short, Irish Giant (682 views, x4.4)."""
from draw import RED, GOLD, GREEN
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-014-153-years-to-be-buried"
TITLE = "She waited 153 years for her funeral"
HOOK = "Her funeral was 153 years late"
SCENES = [
    dict(kind="counter", dark=True, lead=0.05, value=153, suffix=" YEARS", label="FROM HER DEATH TO HER GRAVE", col=RED, at=0.1, count=2.0, size=210,
         lines=["She died in eighteen sixty. She was buried in twenty thirteen."]),
    dict(kind="portrait_w", dark=True, name=["JULIA", "PASTRANA"], name_size=116, years="DIED 1860", plate="SINGER AND DANCER, MEXICO",
         info=[dict(text="SANG AND DANCED", at="danced"), dict(text="SOLD AS A 'MONSTER'", at="monster")],
         lines=["Julia Pastrana sang and danced on stage. But a rare condition covered her face in hair, so posters sold her as a monster."]),
    dict(kind="stampicon", dark=True, icon="mother", size=460, y=520, icon_at=0.1, title="MOSCOW, 1860", title_at="Moscow",
         lines=["In Moscow, she had a baby boy. Within days, both of them were dead."]),
    dict(kind="statement", dark=True, heads=[dict(text="HER HUSBAND KEPT THE SHOW", at="husband", size=88, hl={"husband": RED}), dict(text="WITH THEIR BODIES", at="bodies")],
         lines=["Her husband was also her manager. And he kept the show going, with their preserved bodies."]),
    dict(kind="statement", dark=True, icon="headstone", icon_size=280, heads=[dict(text="HOME IN MEXICO, 2013", at="home", size=92, hl={"home": GOLD})],
         lines=["Her body ended up in Norway. Then an artist fought for years to bring her home. In Mexico, a whole town came to say goodbye."]),
]
UPLOAD = {"title": "She Waited 153 Years for Her Funeral 🕯️ #shorts",
          "description": "Julia Pastrana was a Mexican singer and dancer with a rare genetic condition. After she and her newborn son died in Moscow in 1860, their embalmed bodies were put on show. She was finally buried in Sinaloa de Leyva, Mexico, in February 2013, after a campaign led by artist Laura Anderson Barbata.\n\n#history #juliapastrana #mexico #medicalhistory #shorts",
          "tags": ["julia pastrana", "true history", "mexico history", "medical history", "forgotten people", "the forgotten lab"],
          "pinned": "Had you ever heard her name? 👇"}
