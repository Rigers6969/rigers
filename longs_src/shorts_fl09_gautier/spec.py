"""The Forgotten Lab - Marthe Gautier (1925-2022) and trisomy 21. Science History Institute; Nature 2014; Inserm ethics note 2014.
Credit is disputed by the Lejeune Foundation, so the script says 'she said' for her own account."""
from draw import RED, GOLD
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-009-marthe-gautier"
TITLE = "They misspelled her name on her own discovery"
HOOK = "They misspelled her name on her own discovery"
SCENES = [
    dict(kind="counter", dark=True, lead=0.05, value=47, label="CHROMOSOMES INSTEAD OF 46", icon="chromo", col=GOLD, at=0.1, count=0.9,
         lines=["Forty-seven chromosomes, instead of forty-six. That tiny extra piece explains Down syndrome."]),
    dict(kind="portrait_w", dark=True, name=["MARTHE", "GAUTIER"], name_size=112, years="1925  –  2022", plate="DOCTOR, PARIS",
         info=[dict(text="BUILT THE CELL LAB", at="cells"), dict(text="SAW THE EXTRA ONE", at="extra")],
         lines=["In nineteen fifties Paris, Marthe Gautier grew the cells herself, and saw the extra chromosome."]),
    dict(kind="statement", dark=True, heads=[dict(text="NO CAMERA", at=0.2), dict(text="SO A COLLEAGUE TOOK THE SLIDES", at="colleague", size=84)],
         lines=["But her microscope had no camera. She said a colleague, Jérôme Lejeune, took her slides to photograph them."]),
    dict(kind="statement", dark=True, heads=[dict(text="1. LEJEUNE", at=0.4, size=130), dict(text="2. GAUTHIER", at="second", size=130, hl={"gauthier": RED})],
         lines=["When the paper came out, his name was first. Hers was second, and it was spelled wrong."]),
    dict(kind="stampicon", dark=True, icon="medal", size=460, y=520, icon_at=0.2, title="RECOGNISED IN 2014", title_at="fourteen",
         lines=["Only in twenty fourteen did a French ethics committee recognise her decisive role. She was eighty-eight."]),
]
UPLOAD = {"title": "They Misspelled Her Name on Her Own Discovery 😡 #shorts",
          "description": "Marthe Gautier's cell cultures revealed the extra chromosome behind Down syndrome. The 1959 paper listed her second, as 'Gauthier'. In 2014 an Inserm ethics committee underlined her decisive role. The Lejeune Foundation disputes parts of her account.\n\n#history #womeninscience #genetics #science #shorts",
          "tags": ["marthe gautier", "down syndrome discovery", "women in science", "trisomy 21", "history", "the forgotten lab"],
          "pinned": "Had you ever heard her name before today? 👇"}
