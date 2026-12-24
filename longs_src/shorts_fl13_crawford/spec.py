"""The Forgotten Lab - Jane Todd Crawford and Ephraim McDowell, Danville, Kentucky, December 1809 (traditionally Christmas morning). About 60 miles on
horseback, 22.5 lb tumour, no anaesthetic, home after about 25 days; d. 1842 (Kentucky Historical Society, ASU Embryo Project, Wikipedia).
Rival: 542K views with 555 subs. Posted on Christmas Day. Moving scene instead of cards."""
from draw import RED, GOLD, GREEN
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.04"
SLUG = "the-forgotten-lab-short-013-christmas-surgery"
TITLE = "Christmas 1809: awake on the table"
HOOK = "Christmas 1809. Wide awake."
SCENES = [
    dict(kind="surgery", dark=True, lead=0.05, people=3, tremble=1.5, big="NO ANAESTHETIC", at=0.2, col=RED,
         lines=["Christmas morning, eighteen oh nine. A woman is cut open on a table, wide awake. She sings hymns."]),
    dict(kind="portrait_w", dark=True, name=["JANE TODD", "CRAWFORD"], name_size=100, years="DIED 1842", plate="KENTUCKY",
         info=[dict(text="60 MILES BY HORSE", at="sixty"), dict(text="TOLD SHE WAS PREGNANT", at="pregnant")],
         lines=["Jane Todd Crawford had been told she was pregnant. She wasn't. So she rode sixty miles on a horse to reach this doctor."]),
    dict(kind="counter", dark=True, value=22.5, dec=1, suffix=" LB", label="THE TUMOUR", sub="about 10 kilos", col=RED, at=0.2, count=1.4,
         lines=["Inside her was a tumour of twenty-two and a half pounds. Nobody was known to have survived having one cut out."]),
    dict(kind="surgery", dark=True, people=1, big="EPHRAIM McDOWELL", sub="A SMALL-TOWN SURGEON", at="McDowell", patient="#F0DFC0",
         lines=["Doctor Ephraim McDowell warned her it was an experiment. She told him to do it."]),
    dict(kind="statement", dark=True, heads=[dict(text="HOME IN 25 DAYS", at="twenty-five", hl={"home": GOLD}), dict(text="THEN 32 MORE YEARS", at="thirty-two", size=92)],
         lines=["About twenty-five days later, she rode home. And she lived for thirty-two more years."]),
]
UPLOAD = {"title": "Christmas 1809: She Was Awake for the Whole Surgery 🎄🔪 #shorts",
          "description": "In December 1809, by tradition on Christmas morning, Dr. Ephraim McDowell removed a 22.5 pound ovarian tumour from Jane Todd Crawford in Danville, Kentucky. There was no anaesthetic yet. It is remembered as the first successful operation of its kind.\n\n#history #medicalhistory #christmas #surgery #shorts",
          "tags": ["jane todd crawford", "ephraim mcdowell", "first ovariotomy", "surgery without anesthesia", "medical history", "the forgotten lab"],
          "pinned": "Would you have made that ride? 👇"}
