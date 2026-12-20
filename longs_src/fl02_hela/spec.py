"""The Forgotten Lab #2 - The Woman Whose Cells Never Died (Henrietta Lacks and the HeLa cells).

Told with dignity: she is a person, not a specimen. No graphic medical detail. Every claim is checked; sources are in
UPLOAD below (Johns Hopkins Medicine, NIH, Scientific American, NPR / AP / PBS on the 2021 lawsuit and 2023
settlement, Nature / Smithsonian on the 2013 genome, the WHO / UN on the 2021 award, Johns Hopkins Hub).
People are drawn as generic silhouettes, labelled with their names - never anyone's real likeness.
"""
import skia

import draw as D
from draw import RED, GREEN, GOLD, INK, WHITE

SLUG = "the-forgotten-lab-002-henrietta-lacks"
TITLE = "The Woman Whose Cells Never Died"
CHANNEL = "THE FORGOTTEN LAB"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "-4%", "-2Hz"
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20   # the film grain makes frames heavier; 20 keeps the file a sensible size

BROWN = "#5A4636"
TEAL = "#2F6F78"
SOFT = "#B8A88C"


def chapter(n, title, name, size=120):
    words = ["one", "two", "three", "four", "five", "six", "seven"][n - 1]
    return dict(kind="chapter", dark=True, num=n, label=f"CHAPTER {n}", title=title, chapter_name=name, hold=0.6, size=size,
                lines=[f"Chapter {words}. {name}."])


SCENES = [
    # ------------------------------------------------------------ cold open
    dict(kind="hospital", dark=True, sign="THE JOHNS HOPKINS HOSPITAL", lights_at=0.2,
         caps=[dict(text="BALTIMORE  ·  1951", at=0.2, y=120, size=62, track=4)],
         lines=["In 1951, a young mother of five walked into a hospital in Baltimore, "
                "because she knew something was wrong."]),
    dict(kind="culture", dark=True, n0=2, max=2, r=330, cell_r=100, pos=[(-150, 20), (150, -20)],
         notes=[dict(text="NOBODY ASKED HER", at="asked", y=990, col=RED)],
         caps=[dict(text="A SMALL SAMPLE", at="sample", y=110, size=58, track=4)],
         lines=["During her treatment, a doctor took a small sample of her cells.",
                "Nobody asked her. Nobody told her."]),
    dict(kind="culture", dark=True, n0=1, max=64, r=360, at="grew", step=0.75, count="{n} CELLS", count_at="grew",
         caps=[dict(text="THEY DIDN'T DIE", at="die", y=110, size=58, track=4, col=GOLD)],
         lines=["Those cells did something no human cells had ever done in a lab before. They didn't die.",
                "They grew, and grew, and kept on growing."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="SHE DIED IN 1951", at="died", size=120),
        dict(text="HER CELLS ARE STILL ALIVE", at="cells", size=110, hl={"alive": GOLD})],
         lines=["She died that same year. She was thirty-one.",
                "Her cells are still alive today, in laboratories all over the world."]),
    dict(kind="spread", dark=True, center="flask", labs=12, at="polio", step=0.55, center_at=0.1,
         lines=["They helped test the polio vaccine. They helped show that a virus can cause cancer.",
                "They have been used in more than a hundred and ten thousand scientific papers."]),
    dict(kind="statement", dark=True, icon="woman", icon_size=230, icon_at="family", heads=[
        dict(text="FOR MORE THAN 20 YEARS", at="twenty", size=110),
        dict(text="HER FAMILY DIDN'T KNOW", at="idea", size=110, hl={"didnt": RED})],
         lines=["And for more than twenty years, her own family had no idea."]),
    dict(kind="title", dark=True, kicker="THE FORGOTTEN LAB", heads=["THE WOMAN WHOSE", "CELLS NEVER DIED"],
         hl={"never": RED}, size=120, icon="dish", hold=1.2,
         lines=["This is her story. Her name was Henrietta Lacks."]),

    # ------------------------------------------------------------ chapter 1
    chapter(1, "A GIRL FROM VIRGINIA", "A girl from Virginia"),
    dict(kind="portrait_w", dark=True, name=["HENRIETTA", "LACKS"], name_size=112, years="1920  –  1951",
         plate="AN ILLUSTRATION, NOT A PHOTO",
         info=[dict(text="BORN IN ROANOKE, VIRGINIA", at="Roanoke", size=36),
               dict(text="BIRTH NAME: LORETTA PLEASANT", at="Loretta", size=36)],
         lines=["Henrietta Lacks was born on August first, 1920, in Roanoke, Virginia.",
                "She was born Loretta Pleasant. But the world would come to know her as Henrietta."]),
    dict(kind="stampicon", dark=True, icon="tobacco", size=460, y=560, icon_at=0.2, title="CLOVER, VIRGINIA", title_at="Clover",
         notes=[dict(text="HER MOTHER DIED IN 1924", at="mother", y=880, col=BROWN),
                dict(text="THE TOBACCO FIELDS", at="tobacco", y=960, col=TEAL)],
         lines=["When she was a small child, her mother died, and her father took the family to Clover, Virginia, "
                "where their relatives lived.",
                "She grew up there, working in the tobacco fields with her family."]),
    dict(kind="compare", dark=True, title="A FAMILY OF HER OWN", title_at="married",
         left=dict(icon="woman", title="HENRIETTA", sub="married in 1941", at="Henrietta", col=BROWN),
         right=dict(icon="person", title="DAVID LACKS", sub="her husband", at="David", kw=dict(col="#3B2E25")),
         mid="+", mid_at="David",
         lines=["In 1941, Henrietta married David Lacks.",
                "Within a few years, they had moved to Maryland, to Turner Station, a Black community near Baltimore."]),
    dict(kind="spread", dark=True, title="FIVE CHILDREN", title_at="five", center="portrait_w", center_size=190,
         y=600, ry=285, rx=600, items=[
        dict(icon="person", label="LAWRENCE", at="Lawrence", kw=dict(col=BROWN)),
        dict(icon="person", label="ELSIE", at="Elsie", kw=dict(col=TEAL)),
        dict(icon="person", label="DAVID JR.", at=("David", 0), kw=dict(col=BROWN)),
        dict(icon="person", label="DEBORAH", at="Deborah", kw=dict(col=TEAL)),
        dict(icon="person", label="JOSEPH", at="Joseph", kw=dict(col=BROWN))],
         lines=["They had five children: Lawrence, Elsie, David Junior, Deborah, and Joseph."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="30 YEARS OLD", at=0.3, size=120),
        dict(text="SOMETHING WAS WRONG", at="wrong", size=120, hl={"wrong": RED})],
         lines=["By the start of 1951, Henrietta was thirty years old, with a young family.",
                "And she could tell that something was wrong with her body."]),

    # ------------------------------------------------------------ chapter 2
    chapter(2, "JOHNS HOPKINS, 1951", "Johns Hopkins, 1951"),
    dict(kind="hospital", dark=True, sign="THE JOHNS HOPKINS HOSPITAL", lights_at=0.2,
         caps=[dict(text="JANUARY 29, 1951", at="January", y=110, size=86),
               dict(text="BALTIMORE, MARYLAND", at="Baltimore", y=195, size=34, font="black", track=6, col=GOLD)],
         lines=["On January twenty-ninth, 1951, she went to the Johns Hopkins Hospital in Baltimore."]),
    dict(kind="statement", dark=True, icon="hospital", icon_size=230, heads=[
        dict(text="ONE OF FEW HOSPITALS", at="few", size=110),
        dict(text="THAT TREATED BLACK PATIENTS", at="Black", size=90),
        dict(text="IN SEGREGATED WARDS", at="segregated", size=90, hl={"segregated": RED})],
         lines=["At the time, it was one of the few hospitals in the area that would treat Black patients.",
                "And even there, patients were kept apart, in segregated wards."]),
    dict(kind="stampicon", dark=True, icon="cell", size=400, y=500, icon_at=0.2, title="THE DIAGNOSIS", title_at="examined",
         notes=[dict(text="CERVICAL CANCER", at="cancer", y=860, col=RED),
                dict(text="TREATMENT: RADIUM, THE STANDARD THEN", at="radium", y=950, col=BROWN)],
         lines=["A doctor examined her and found a tumor on her cervix. It was cancer.",
                "She began treatment with radium, the standard treatment for that kind of cancer at the time."]),
    dict(kind="culture", dark=True, n0=2, max=2, r=330, cell_r=100, pos=[(-150, 20), (150, -20)],
         side=[dict(text="HEALTHY TISSUE", at="healthy", left=True, col=TEAL),
               dict(text="THE TUMOR", at="tumor", left=False, col=RED)],
         notes=[dict(text="WITHOUT ASKING HER", at="asking", y=995, col=RED)],
         lines=["During that treatment, without asking her, a doctor took two small samples of tissue.",
                "One of healthy tissue, and one from the tumor."]),
    dict(kind="compare", dark=True,
         left=dict(icon="book", kw=dict(label="1951"), title="1951", sub="no rule required consent", at=0.3,
                   verdict="LEGAL, AND COMMON", verdict_at="common", col=RED),
         right=dict(icon="letter", title="TODAY", sub="patients are usually asked", at="Today",
                    verdict="CONSENT", verdict_at="consent", col=GREEN),
         mid="VS", mid_at="Today",
         lines=["She was never asked. She was never told.",
                "Today, patients are usually asked for their consent before their tissue is used in research.",
                "But in 1951, no rule required it. Taking cells like this was legal, and common."]),
    dict(kind="flow", dark=True, nodes=[
        dict(icon="dish", label="HER TUMOR SAMPLE", at="sample", col=BROWN, x=560),
        dict(icon="microscope", label="GEORGE GEY'S LAB", at="Gey", col=BROWN, x=1360)],
         edges=[dict(a=0, b=1, at="sent", col=GOLD, pad=200, dots=True, dot_icon="cell", dot_size=46)],
         footer="A NEARBY LAB AT HOPKINS", footer_at="nearby",
         lines=["The tumor sample was sent to a nearby lab, run by a researcher named George Gey."]),

    # ------------------------------------------------------------ chapter 3
    chapter(3, "THE CELLS THAT LIVED", "The cells that lived"),
    dict(kind="portrait", dark=True, name=["GEORGE", "GEY"], years="1899  –  1970", beard="none",
         plate="TISSUE CULTURE LAB, HOPKINS",
         info=[dict(text="CELL RESEARCHER", at="team"), dict(text="GOAL: CELLS THAT LIVE ON", at="alive", size=36)],
         lines=["George Gey and his team had spent years trying to do something nobody had managed: "
                "keep human cells alive and dividing outside the body, again and again, without end."]),
    dict(kind="culture", dark=True, n0=8, max=8, r=340, die_at="die",
         caps=[dict(text="SAMPLE AFTER SAMPLE", at="Sample", y=110, size=58, track=4)],
         notes=[dict(text="THEY ALWAYS DIED OUT", at="die", y=990, col=BROWN)],
         lines=["Sample after sample had failed.", "The cells would live for a while, and then die."]),
    dict(kind="culture", dark=True, n0=1, max=64, r=360, at="different", step=0.95, count="{n} CELLS", count_at="different",
         side=[dict(text="DOUBLING ROUGHLY", at="doubled", left=True, col=BROWN, y=500),
               dict(text="EVERY 20-24 HOURS", at="twenty", left=True, col=RED, y=580)],
         lines=["Henrietta's cells were different.",
                "They doubled roughly every twenty to twenty-four hours.",
                "And they just kept on dividing."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="HENRIETTA LACKS", at=0.3, size=110),
        dict(text="HE  +  LA", at="He", size=130),
        dict(text="HELA", at="HeLa", size=150, hl={"hela": GOLD})],
         lines=["Following the lab's usual habit, the sample was named with the first two letters of her first and last names.",
                "He. La. HeLa."]),
    dict(kind="stampicon", dark=True, icon="flask", size=560, y=540, icon_at=0.2,
         title="THE FIRST 'IMMORTAL' HUMAN CELL LINE", title_at="first",
         notes=[dict(text="GROWN AGAIN AND AGAIN, WITHOUT DYING OUT", at="over", y=900, col=BROWN)],
         lines=["It became the first human cell line that could be grown in a lab, over and over, without dying out.",
                "Scientists call it immortal."]),
    dict(kind="portrait_w", dark=True, name=["HENRIETTA", "LACKS"], name_size=112, years="1920  –  1951",
         plate="AN ILLUSTRATION, NOT A PHOTO",
         info=[dict(text="DIED OCTOBER 4, 1951", at="October"), dict(text="AGE 31", at="thirty")],
         lines=["Henrietta never knew any of this.",
                "Her cancer spread quickly. She died at Johns Hopkins on October fourth, 1951.",
                "She was thirty-one years old."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="SHE LEFT FIVE CHILDREN", at="behind", size=110),
        dict(text="HER CELLS LIVED ON", at="lived", size=120, hl={"lived": GOLD})],
         lines=["She left behind her husband and five children.", "Her cells lived on."]),

    # ------------------------------------------------------------ chapter 4
    chapter(4, "WHAT HELA MADE POSSIBLE", "What HeLa made possible", size=96),
    dict(kind="spread", dark=True, center="flask", labs=12, at="Soon", step=0.3, center_at=0.1,
         notes=[dict(text="SHARED FREELY", at="freely", y=1010, col=TEAL)],
         lines=["George Gey shared the cells with other scientists, freely, along with the methods his lab had developed.",
                "Soon, HeLa cells were growing in labs across the country, and then around the world."]),
    dict(kind="stampicon", dark=True, icon="virus", size=420, y=520, icon_at="polio", title="THE 1950s: POLIO", title_at="polio",
         notes=[dict(text="THOUSANDS OF CHILDREN PARALYZED EVERY YEAR", at="paralyzed", y=830, col=RED, size=30),
                dict(text="A VACCINE NEEDED TESTING", at="test", y=915, col=BROWN),
                dict(text="HELA CELLS CAN BE INFECTED BY POLIO", at="infect", y=1000, col=TEAL, size=30)],
         lines=["In the early 1950s, polio paralyzed thousands of children every year.",
                "Jonas Salk had a vaccine. But to test it on a huge scale, scientists needed enormous numbers of human cells, "
                "cells that polio could infect. HeLa cells could."]),
    dict(kind="stampicon", dark=True, icon="hospital", size=440, y=500, icon_at=0.2, title="TUSKEGEE INSTITUTE  ·  ALABAMA",
         title_at="Tuskegee",
         notes=[dict(text="RUSSELL W. BROWN", at="Russell", y=800, col=BROWN),
                dict(text="JAMES H. M. HENDERSON", at="Henderson", y=885, col=BROWN),
                dict(text="A FACTORY FOR HELA CELLS", at="factory", y=970, col=TEAL)],
         lines=["So at the Tuskegee Institute in Alabama, a team led by two Black scientists, Russell Brown and James Henderson, "
                "set up a factory for HeLa cells."]),
    dict(kind="counter", dark=True, value=20000, prefix="ABOUT ", size=180, label="TUBES OF CELLS EVERY WEEK",
         sub="Tuskegee Institute, at its peak", icon="flask", col=GOLD, at="twenty", count=1.4,
         lines=["At its peak, it shipped about twenty thousand tubes of cells every week, "
                "helping to prove that the polio vaccine worked."]),
    dict(kind="stampicon", dark=True, icon="virus", size=380, y=500, icon_at="virus", kw=dict(col="#8C6FA8"),
         title="A VIRUS BEHIND A CANCER", title_at="virus",
         notes=[dict(text="HARALD ZUR HAUSEN  ·  HPV-18 IN HELA", at="eighteen", y=780, col=BROWN),
                dict(text="NOBEL PRIZE, 2008", at="Nobel", y=865, col=GOLD),
                dict(text="HELPED LEAD TO THE HPV VACCINE", at="vaccine", y=950, col=GREEN)],
         lines=["In the 1980s, the German scientist Harald zur Hausen found a virus, H P V type eighteen, inside HeLa cells.",
                "His work helped prove that some viruses can cause cancer. It won a Nobel Prize in 2008.",
                "And it helped lead to the HPV vaccine, which now protects against cervical cancer, "
                "the same disease that took Henrietta's life."]),
    dict(kind="icons_row", dark=True, title="WHAT HELA CELLS HELPED STUDY", items=[
        dict(icon="cell", label="CANCER", at="cancer"),
        dict(icon="virus", label="VIRUSES", at="viruses"),
        dict(icon="dna", label="GENES", at="genes"),
        dict(icon="flask", label="DRUGS & TOXINS", at="drugs", lsize=34, kw=dict(label=""))],
         footer="WITHOUT EXPERIMENTING ON PEOPLE", footer_at="without", footer_hl={"people": TEAL},
         lines=["Over the decades, HeLa cells were used to study cancer, viruses, genes, "
                "and how human cells react to drugs and toxins, without experimenting on people."]),
    dict(kind="counter", dark=True, value=110000, suffix="+", label="SCIENTIFIC PAPERS",
         sub="that used HeLa cells, 1953 to 2018 (NIH)", icon="letter", col=GOLD, at="hundred", count=1.4,
         lines=["The National Institutes of Health counted more than one hundred and ten thousand scientific papers "
                "that used HeLa cells, between 1953 and 2018."]),
    dict(kind="culture", dark=True, n0=40, max=40, r=330, y=585, takeover_at="taken", takeover_span=3.0,
         caps=[dict(text="1966  ·  STANLEY GARTLER", at="1966", y=150, size=58, track=3)],
         side=[dict(text="OTHER CELL LINES", at="other", left=True, col="#4F6E86"),
               dict(text="HELA", at="taken", left=False, col=RED)],
         lines=["HeLa cells grew so well that they caused a problem of their own.",
                "In 1966, a geneticist named Stanley Gartler reported that many other human cell lines in labs "
                "had been quietly taken over by HeLa."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="COMPANIES SOLD HER CELLS", at=0.3, size=110),
        dict(text="ALMOST NOBODY KNEW HER NAME", at="name", size=100, hl={"name": RED})],
         lines=["Careers were built on HeLa, and companies came to sell the cells to laboratories.",
                "But the woman they came from? Almost nobody knew her name."]),

    # ------------------------------------------------------------ chapter 5
    chapter(5, "THE FAMILY FINDS OUT", "The family finds out"),
    dict(kind="stampicon", dark=True, icon="letter", size=420, y=520, icon_at=0.2, title="THE EARLY 1970s", title_at="1970s",
         notes=[dict(text="RESEARCHERS CONTACTED THE FAMILY", at="contacted", y=840, col=BROWN),
                dict(text="THEY TOOK BLOOD SAMPLES", at="blood", y=930, col=RED)],
         lines=["In the early 1970s, researchers contacted the Lacks family and took blood samples.",
                "Scientists wanted to understand HeLa's genetics, partly to track HeLa cells that had mixed into other cultures."]),
    dict(kind="statement", dark=True, icon="person", icon_size=200, kw=dict(col=BROWN), heads=[
        dict(text="NEVER FULLY TOLD", at="fully", size=120),
        dict(text="WHAT THE BLOOD WAS FOR", at="blood", size=100, hl={"for": RED})],
         lines=["According to later accounts, her children were never fully told what the blood was for.",
                "Some believed they were being tested for the cancer that had killed their mother."]),
    dict(kind="spread", dark=True, center="portrait_w", center_size=190, labs=10, at="alive", step=0.3, center_at=0.1,
         notes=[dict(text="MORE THAN 20 YEARS AFTER HER DEATH", at="twenty", y=1010, col=BROWN)],
         lines=["Around that time, more than twenty years after her death, her family learned that her cells were still alive, "
                "in labs around the world."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="BOUGHT AND SOLD FOR YEARS", at=0.3, size=100, col=SOFT),
        dict(text="NEVER ASKED", at="asked", size=130),
        dict(text="NEVER PAID", at="paid", size=130, hl={"paid": RED})],
         lines=["Her cells had been bought and sold for years.",
                "Her family had never been asked, and had never been paid."]),
    dict(kind="stampicon", dark=True, icon="headstone", size=460, y=520, icon_at=0.2, title="AN UNMARKED GRAVE", title_at="unmarked",
         notes=[dict(text="2010: A HEADSTONE AT LAST", at="2010", y=860, col=GOLD),
                dict(text="DONATED BY DR. ROLAND PATTILLO", at="donated", y=950, col=BROWN)],
         lines=["For decades, Henrietta lay in an unmarked grave in Virginia, near her mother.",
                "In 2010, a headstone was finally placed there, donated by Doctor Roland Pattillo, "
                "a scientist who had once worked with George Gey."]),
    dict(kind="stampicon", dark=True, icon="book", size=440, y=520, icon_at=0.2, kw=dict(label="2010"),
         title="2010  ·  A BOOK", title_at="book",
         notes=[dict(text="REBECCA SKLOOT", at="Skloot", y=850, col=BROWN),
                dict(text="THE IMMORTAL LIFE OF HENRIETTA LACKS", at="Immortal", y=940, col=TEAL, size=30)],
         lines=["That same year, a book by the journalist Rebecca Skloot, The Immortal Life of Henrietta Lacks, "
                "became a best-seller, and made her name known around the world."]),

    # ------------------------------------------------------------ chapter 6
    chapter(6, "WHOSE DNA?", "Whose DNA?"),
    dict(kind="stampicon", dark=True, icon="dna", size=520, y=540, icon_at=0.2, title="MARCH 2013", title_at="March",
         notes=[dict(text="THE HELA GENOME, PUBLISHED ONLINE", at="genome", y=880, col=BROWN),
                dict(text="NOBODY ASKED THE FAMILY", at="Nobody", y=970, col=RED)],
         lines=["In March 2013, a team of scientists in Germany published the full genetic code of HeLa cells, "
                "the genome, online.",
                "Nobody asked the Lacks family."]),
    dict(kind="flow", dark=True, title="A GENOME IS ALSO A FAMILY'S", title_at="relatives", nodes=[
        dict(icon="portrait_w", label="HENRIETTA", at=0.3, col=GOLD, x=560),
        dict(icon="person", label="CHILDREN & GRANDCHILDREN", at="children", col=GOLD, x=1360, kw=dict(col=SOFT))],
         edges=[dict(a=0, b=1, at="children", col=GOLD, pad=200, dots=True, dot_icon="dna", dot_size=50)],
         footer="TAKEN DOWN, WITH AN APOLOGY", footer_at="apologized", footer_hl={"apology": GREEN},
         lines=["But a genome can reveal things about a person's relatives too. Part of Henrietta's genome is her "
                "children's and grandchildren's.",
                "After the family raised concerns, the scientists took the data down, and apologized."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="PROUD OF WHAT HELA DID", at="proud", size=110),
        dict(text="THEY WANTED A SAY", at="say", size=130, hl={"say": GOLD})],
         lines=["The family made clear they were proud of what HeLa had done for science. They didn't want to stop the research.",
                "They wanted a say."]),
    dict(kind="checklist", dark=True, icon="dna", title="AUGUST 2013  ·  THE NIH AGREEMENT", title_at="August", items=[
        dict(text="APPLY TO USE THE DATA", at="apply", size=46),
        dict(text="A REVIEW GROUP DECIDES", at="reviews", size=46),
        dict(text="2 MEMBERS FROM THE FAMILY", at="Two", size=46),
        dict(text="CREDIT HENRIETTA LACKS", at="acknowledge", size=46)],
         lines=["In August 2013, the National Institutes of Health reached an agreement with the family.",
                "Scientists who want to use the full HeLa genome data must now apply, and a working group reviews each request.",
                "Two of its members are from the Lacks family.",
                "And researchers must acknowledge Henrietta Lacks in their work."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="SIXTY-TWO YEARS LATER", at="sixty", size=100, col=SOFT),
        dict(text="THE FAMILY HAD A SAY", at="say", size=130, hl={"say": GREEN})],
         lines=["Sixty-two years after her cells were taken, her family finally had a say in how part of them was used."]),

    # ------------------------------------------------------------ chapter 7
    chapter(7, "SEVENTY YEARS LATER", "Seventy years later"),
    dict(kind="stampicon", dark=True, icon="scales", size=460, y=520, icon_at=0.2, title="OCTOBER 4, 2021", title_at="October",
         notes=[dict(text="70 YEARS TO THE DAY AFTER SHE DIED", at="seventy", y=840, col=BROWN),
                dict(text="HER ESTATE SUED THERMO FISHER SCIENTIFIC", at="sued", y=920, col=RED, size=30),
                dict(text="THE COMPANY: IT WAS FILED TOO LATE", at="late", y=1000, col=BROWN, size=30)],
         lines=["On October fourth, 2021, exactly seventy years after Henrietta died, her estate sued the biotech company "
                "Thermo Fisher Scientific.",
                "The family's lawyers argued that the company kept profiting from cells taken without consent, "
                "long after their origin was widely known.",
                "The company argued the case had been filed too late."]),
    dict(kind="stampicon", dark=True, icon="scales", size=440, y=520, icon_at=0.2, title="AUGUST 1, 2023", title_at="August",
         stamp="SETTLED", stamp_at="settlement", stamp_col=GREEN,
         notes=[dict(text="HER 103RD BIRTHDAY", at="birthday", y=880, col=GOLD),
                dict(text="TERMS: CONFIDENTIAL", at="confidential", y=965, col=BROWN)],
         lines=["On August first, 2023, the two sides announced a settlement.",
                "It was Henrietta's birthday. She would have been one hundred and three.",
                "The terms were kept confidential."]),
    dict(kind="icons_row", dark=True, title="HOW SHE IS HONORED", title_at="honored", items=[
        dict(icon="medal", label="A WHO AWARD", sub="2021, Geneva", at="World", lsize=36),
        dict(icon="hospital", label="A BUILDING", sub="at Johns Hopkins", at="building", lsize=36),
        dict(icon="headstone", label="HER HEADSTONE", sub="Virginia, 2010", at="hers", lsize=36)],
         lines=["She has been honored too. In 2021, the World Health Organization gave Henrietta Lacks a special award. "
                "Her son Lawrence accepted it in Geneva.",
                "Johns Hopkins has said it could have, and should have, done more to inform and work with her family. "
                "In 2024, it broke ground on a building named in her honor.",
                "And her grave is no longer unmarked. The name on it is hers."]),
    dict(kind="culture", dark=True, n0=1, max=64, r=360, at="incubator", step=0.6,
         lines=["Every day, somewhere in the world, a scientist opens an incubator, and Henrietta's cells are still growing."]),
    dict(kind="portrait_w", dark=True, name=["HENRIETTA", "LACKS"], name_size=112, years="1920  –  1951",
         plate="AN ILLUSTRATION, NOT A PHOTO",
         info=[dict(text="A DAUGHTER", at="daughter"), dict(text="A WIFE", at="wife"),
               dict(text="A MOTHER OF FIVE", at="mother")],
         lines=["But she was never just a sample.",
                "She was a daughter, a wife, and a mother of five, from the tobacco fields of Virginia.",
                "Her name was Henrietta Lacks. And it deserves to be remembered."]),
    dict(kind="statement", dark=True, icon="cell", icon_size=200, heads=[
        dict(text="YOUR CELLS.", at=0.3, size=120),
        dict(text="SHOULD THEY ASK YOU FIRST?", at="asking", size=110, hl={"ask": GOLD})],
         lines=["So here's my question for you.",
                "If a doctor removed some of your cells, should anyone be allowed to use them for research without asking you first?",
                "Tell me in the comments."]),
    dict(kind="endcard", dark=True, kicker="NEXT WEDNESDAY", heads=["THE MAN WHO COULDN'T", "MAKE NEW MEMORIES"], size=72,
         hl={"memories": RED}, sub_at="subscribe", hold=15.0,
         lines=["If this story stayed with you, subscribe for more of the people behind science's biggest discoveries.",
                "Next Wednesday: the man who couldn't make new memories."]),
]


def thumbnail(c):
    """1280x720: dark old-film look, a woman's portrait silhouette on the right with glowing cells,
    'HER CELLS NEVER DIED' on the left."""
    import math
    import random
    from icons_doc import draw_bust_woman, draw_cell
    w, h = 1280, 720
    c.clear(D.C("#100C08"))
    g = skia.GradientShader.MakeRadial(skia.Point(960, 360), 520, [D.C("#7A5634", 0.95), D.C("#100C08", 0.0)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=g))
    draw_bust_woman(c, 965, 375, 640, glow="#9C7448", inner="#3A2A1C")
    v = skia.GradientShader.MakeRadial(skia.Point(w / 2, h / 2), w * 0.7, [D.C("#000000", 0.0), D.C("#000000", 0.55)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=v))
    # a glowing round dish of cells in the lower right
    cx, cy, R = 1125, 560, 128
    gl = skia.GradientShader.MakeRadial(skia.Point(cx, cy), R * 1.6, [D.C("#F2B632", 0.45), D.C("#F2B632", 0.0)])
    c.drawCircle(cx, cy, R * 1.6, skia.Paint(Shader=gl))
    D.circle(c, cx, cy, R + 14, "#2A2119"); D.circle(c, cx, cy, R + 14, "#8A6A2A", 1, 3)
    gg = skia.GradientShader.MakeRadial(skia.Point(cx, cy - 30), R * 1.1, [D.C("#FBF1DC"), D.C("#D8C6A0")])
    c.drawCircle(cx, cy, R, skia.Paint(Shader=gg, AntiAlias=True))
    rnd = random.Random(5)
    for i in range(26):
        rr = R * 0.84 * ((i + 0.5) / 26) ** 0.5
        th = i * 2.39996
        draw_cell(c, cx + rr * math.cos(th), cy + rr * math.sin(th), 16 + rnd.uniform(-2, 2))
    D.text(c, "HER CELLS", 60, 140, "condensed", 140, WHITE, align="l", shadow=10)
    D.text(c, "NEVER", 60, 295, "condensed", 170, WHITE, align="l", shadow=10)
    dw = D.text_w("DIED", "condensed", 128) + 70
    D.rrect(c, 50, 385, dw, 150, 14, RED)
    D.text(c, "DIED", 50 + dw / 2, 462, "condensed", 128, WHITE)
    D.pill(c, 60, 615, "NO ONE ASKED HER", "black", 34, GOLD, INK, pad=26, track=2, align="l")


UPLOAD = {
    "title": "The Woman Whose Cells Never Died (And No One Asked Her)",
    "description": (
        "In 1951, doctors at Johns Hopkins took a small sample of cells from Henrietta Lacks, a 30-year-old mother of five, "
        "without asking her. Her cells became HeLa, the first 'immortal' human cell line - used to test the polio vaccine, "
        "to link a virus to cancer, and in more than 110,000 scientific papers. Her family didn't find out for more than "
        "20 years. This is her story, and the fight over consent, privacy and fairness that followed.\n\n"
        "{CHAPTERS}\n\n"
        "Key facts:\n"
        "- Henrietta Lacks: born Loretta Pleasant, August 1, 1920, Roanoke, Virginia; grew up in Clover, Virginia, "
        "working on the family's tobacco farm; married David Lacks in 1941; five children\n"
        "- January 29, 1951: came to the Johns Hopkins Hospital, one of the few hospitals then treating Black patients; "
        "diagnosed with cervical cancer and treated with radium\n"
        "- Two tissue samples were taken during her treatment without her knowledge or consent - legal and common at the time\n"
        "- George Gey's tissue culture lab grew the cells; they doubled about every 20-24 hours; named HeLa (HEnrietta LAcks)\n"
        "- She died at Johns Hopkins on October 4, 1951, aged 31\n"
        "- Gey shared the cells freely; Johns Hopkins says it never sold or profited from HeLa cells\n"
        "- 1953: Tuskegee Institute (Russell W. Brown, James H. M. Henderson) mass-produced HeLa cells for polio vaccine "
        "testing - at its peak about 20,000 tube cultures a week\n"
        "- 1980s: Harald zur Hausen found HPV-18 in HeLa cells; Nobel Prize 2008; his work led to the HPV vaccine\n"
        "- 1966: Stanley Gartler reported that many other cell lines had been taken over by HeLa\n"
        "- NIH: more than 110,000 publications used HeLa cells, 1953-2018\n"
        "- Early 1970s: researchers took blood samples from the family; the family learned about HeLa in the 1970s\n"
        "- 2010: headstone donated by Dr. Roland Pattillo; Rebecca Skloot's book 'The Immortal Life of Henrietta Lacks'\n"
        "- March 2013: a HeLa genome was posted online without the family's consent and taken down; August 7, 2013: "
        "NIH-Lacks family agreement (controlled access, 2 family members on the review working group, acknowledgement)\n"
        "- October 4, 2021: her estate sued Thermo Fisher Scientific; August 1, 2023 (her 103rd birthday): settlement, "
        "terms confidential\n"
        "- 2021: WHO Director-General's award, accepted by her son Lawrence Lacks; 2024: Johns Hopkins broke ground on "
        "a building named in her honor\n\n"
        "Sources: Johns Hopkins Medicine 'Honoring Henrietta' pages; NIH (2013 HeLa genome agreement, Office of Science "
        "Policy HeLa pages); Scientific American ('Hidden Black Scientists Proved the Polio Vaccine Worked'); "
        "Nature and Smithsonian (2013 HeLa genome); NPR, AP / PBS NewsHour (2021 lawsuit, 2023 settlement); "
        "UN News / WHO (2021 award); Johns Hopkins Hub (Henrietta Lacks building); Embryo Project Encyclopedia (ASU); "
        "Library of Virginia; Rebecca Skloot, 'The Immortal Life of Henrietta Lacks' (2010).\n"
        "Illustrations are generic reconstructions, not photos or likenesses. AI voice.\n\n"
        "Subscribe for more of the people behind science's biggest discoveries.\n\n"
        "#henriettalacks #hela #history"
    ),
    "tags": ["henrietta lacks", "hela cells", "hela", "immortal cells", "the immortal life of henrietta lacks",
             "medical history", "history of medicine", "medical ethics", "informed consent", "polio vaccine",
             "black history", "science history", "history documentary", "the forgotten lab"],
    "pinned": "If a doctor removed some of your cells, should anyone be allowed to use them for research without asking you first? 👇",
}
