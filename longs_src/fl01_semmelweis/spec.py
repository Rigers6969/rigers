"""The Forgotten Lab #1 - The Doctor They Locked Away for Saying 'Wash Your Hands' (Ignaz Semmelweis).

Script: ready_videos/03-semmelweis.json, lightly edited, plus a few checked details (childbed fever, Hebra, Klein,
St. Rochus under 1%). Numbers: Semmelweis's own clinic figures (First Clinic monthly deaths, 1841-46 averages).
"""
import math

import skia

import draw as D
from draw import RED, GREEN, GOLD, INK, MUTED, WHITE

SLUG = "the-forgotten-lab-001-semmelweis"
TITLE = "The Doctor They Locked Away for Saying 'Wash Your Hands'"
CHANNEL = "THE FORGOTTEN LAB"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "-4%", "-2Hz"
THEME = "archive"
FONT_MAP = {"anton": "serif", "xb": "serif_i"}
MUSIC = "doc"
BPM = 60
CRF = 20   # the film grain makes frames heavier; 20 keeps the file a sensible size

BROWN = "#5A4636"
TEAL = "#2F6F78"


def chapter(n, title, name):
    words = ["one", "two", "three", "four", "five", "six", "seven"][n - 1]
    return dict(kind="chapter", dark=True, num=n, label=f"CHAPTER {n}", title=title, chapter_name=name, hold=0.6,
                lines=[f"Chapter {words}. {name}."])


SCENES = [
    # ------------------------------------------------------------ cold open
    dict(kind="hospital", dark=True, sign="ALLGEMEINES KRANKENHAUS", lights_at=0.2,
         mark=dict(at="certain", label="ONE WARD"),
         caps=[dict(text="VIENNA  ·  THE 1840s", at=0.2, y=120, size=62, track=4)],
         lines=["In the 1840s, in one of the most advanced hospitals in the world, "
                "women would beg on their knees not to be taken to a certain ward."]),
    dict(kind="hospital", dark=True, still=True, sign="ALLGEMEINES KRANKENHAUS", lights_at=-5, gate=True, gate_at=0.0,
         figures=dict(at="street", pos=[(330, 150), (430, 140), (1560, 150), (1660, 135)]),
         notes=[dict(text="RATHER THAN THE WRONG DAY", at="wrong", y=1010, col=RED)],
         lines=["Some of them were so afraid that they gave birth in the street, outside the hospital gates, "
                "rather than be admitted on the wrong day."]),
    dict(kind="ward", dark=True, label="MATERNITY WARD", deaths=5, at="dying", step=0.55,
         lines=["They knew something the doctors didn't want to believe.",
                "In that ward, mothers were dying at a terrifying rate."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="LAUGHED AT", at="laughed", size=130), dict(text="PUSHED OUT", at="pushed", size=130),
        dict(text="LOCKED AWAY", at="locked", size=130, hl={"locked": RED})],
         lines=["And the cause was something so simple, so ordinary, that when one young doctor finally figured it out, "
                "his colleagues laughed at him, pushed him out, and he ended his life locked away."]),
    dict(kind="basin", dark=True, wash_at="wash", hands_at=0.1, label="WASH YOUR HANDS", label_at="hands",
         caps=[dict(text="HIS DISCOVERY", at=0.1, y=130, size=64, track=4)],
         lines=["His discovery was this: doctors should wash their hands."]),
    dict(kind="title", dark=True, kicker="THE FORGOTTEN LAB", heads=["THE DOCTOR WHO SAID", "WASH YOUR HANDS"],
         hl={"wash": RED}, size=120, portrait=True, hold=1.2,
         lines=["This is the story of Ignaz Semmelweis."]),

    # ------------------------------------------------------------ chapter 1
    chapter(1, "TWO CLINICS", "Two clinics"),
    dict(kind="hospital", dark=True, sign="ALLGEMEINES KRANKENHAUS", lights_at=0.2,
         caps=[dict(text="1846", at="1846", y=110, size=96),
               dict(text="VIENNA GENERAL HOSPITAL", at="General", y=200, size=34, font="black", track=6, col=GOLD)],
         lines=["The year is 1846. Vienna.",
                "The Vienna General Hospital is enormous and famous, a place where doctors from all over Europe come to train."]),
    dict(kind="clinics", dark=True, title="ONE MATERNITY DEPARTMENT", title_at=0.1,
         left=dict(sign="FIRST CLINIC", at="two"), right=dict(sign="SECOND CLINIC", at="clinics"), days_at="alternating",
         lines=["It has a maternity department split into two clinics.",
                "Women are admitted to one or the other on alternating days."]),
    dict(kind="clinics", dark=True,
         left=dict(sign="FIRST CLINIC", at=0.0, role_icon="doctor", role="DOCTORS & STUDENTS", role_at="doctors"),
         right=dict(sign="SECOND CLINIC", at=0.0, role_icon="midwife", role="MIDWIVES", role_at="midwives", col=BROWN),
         same=[dict(text="SAME BUILDING", at="building"), dict(text="SAME PATIENTS", at="patients"),
               dict(text="RUN DIFFERENTLY", at="differently", col=RED)],
         lines=["On paper, the two clinics are the same. Same building. Same kind of patients.",
                "But they are run differently.",
                "The First Clinic is where doctors and medical students deliver babies.",
                "The Second Clinic is run by midwives."]),
    dict(kind="stampicon", dark=True, icon="germ", size=620, y=520, icon_at=0.3, title="CHILDBED FEVER", title_at="childbed",
         notes=[dict(text="AN INFECTION AFTER GIVING BIRTH", at="infection", y=870, col=BROWN),
                dict(text="TODAY WE KNOW: BACTERIA", at="bacteria", y=950, col=TEAL)],
         lines=["And in the First Clinic, a disease called childbed fever is killing mothers.",
                "It's an infection that can strike a mother in the days after giving birth. Today, we know it's caused by bacteria.",
                "But in 1846, nobody knew that. And once it took hold, doctors could do almost nothing."]),
    dict(kind="people", dark=True, col=RED, states=[
        dict(at="ten", pct=9.9, label="DIED  ·  FIRST CLINIC", sub="average, 1841 to 1846", big="ABOUT 1 IN 10", big_at="ten")],
         lines=["In some years, around one in ten women who gave birth there died.",
                "In some terrible months, it was far worse."]),
    dict(kind="vbars", title="MOTHERS WHO DIED  ·  1841 TO 1846 AVERAGE", max=12, rows=[
        dict(label="FIRST CLINIC", v=9.9, show="9.9%", col=RED, at=0.2, sub="doctors & students"),
        dict(label="SECOND CLINIC", v=3.9, show="3.9%", col=GREEN, at="Second", sub="midwives")],
         lines=["In the Second Clinic, run by the midwives, the death rate was a fraction of that."]),
    dict(kind="statement", dark=True, icon="mother", icon_size=230, heads=[
        dict(text="EVERYONE KNEW", at="Everyone", size=120),
        dict(text="THE WOMEN BEGGED", at="begged", size=120, hl={"begged": RED})],
         lines=["Everyone in Vienna knew it. The women knew it.",
                "That's why they begged. That's why some of them preferred to give birth in the street."]),
    dict(kind="compare", dark=True, title="A GIANT CLUE", title_at="clue",
         left=dict(icon="mother", title="BORN IN THE STREET", sub="on the way to the hospital", at="street",
                   verdict="LESS FEVER", verdict_at="less", col=GREEN),
         right=dict(icon="doctor", title="DELIVERED BY DOCTORS", sub="inside the First Clinic", at="inside",
                    verdict="MORE FEVER", verdict_at="inside", col=RED),
         mid="VS", mid_at="inside",
         lines=["And here's a detail that should have been a giant clue:",
                "the women who gave birth in the street, on the way to the hospital, were much less likely to catch the fever "
                "than the women delivered by the doctors inside."]),

    # ------------------------------------------------------------ chapter 2
    chapter(2, "THE DETECTIVE", "The detective"),
    dict(kind="portrait", dark=True, name=["IGNAZ", "SEMMELWEIS"], years="1818  –  1865", plate="ASSISTANT DOCTOR, 1846",
         info=[dict(text="AGE 28", at="twenty"), dict(text="HUNGARIAN", at="Hungarian")],
         big="WHY?", big_at="Why", big_x=1480, big_y=850,
         lines=["A twenty-eight-year-old Hungarian doctor named Ignaz Semmelweis became obsessed with this question.",
                "Why? Why was the doctors' clinic so much deadlier than the midwives' clinic?"]),
    dict(kind="icons_row", dark=True, title="WHAT MOST DOCTORS BELIEVED", items=[
        dict(icon="badair", label="BAD AIR", sub="'miasma'", at="bad"),
        dict(icon="atmos", label="THE ATMOSPHERE", sub="something mysterious", at="mysterious", lsize=34),
        dict(icon="person", label="THE PATIENT", sub="their own body", at="own", kw=dict(col=BROWN))],
         lines=["At the time, most doctors believed diseases were caused by bad air, or by something mysterious in the atmosphere, "
                "or by the patient's own body."]),
    dict(kind="statement", dark=True, icon="book", icon_size=240, kw=dict(label="DATA"), heads=[
        dict(text="HE COLLECTED DATA", at="collected", size=120),
        dict(text="ONE IDEA AT A TIME", at="tested", size=120, hl={"one": GOLD})],
         lines=["Semmelweis did something unusual for his time.",
                "He collected data, and he tested ideas one at a time."]),
    dict(kind="checklist", dark=True, icon="magnifier", title="TESTING EACH IDEA", items=[
        dict(text="OVERCROWDING?", q_at="overcrowding", at="No", mark="x"),
        dict(text="THE WEATHER?", q_at="weather", at=("No", 1), mark="x"),
        dict(text="BIRTH POSITION?", q_at="position", at="Nothing", mark="x")],
         lines=["Was it overcrowding? No. The Second Clinic was actually more crowded.",
                "Was it the weather? No. Both clinics had the same weather.",
                "Was it the position women gave birth in? He changed it. Nothing happened."]),
    dict(kind="stampicon", dark=True, icon="bell", size=400, icon_at="bell", title="THE PRIEST'S BELL", title_at="priest",
         ring_at="ringing", ring_end="rites", x_at=("no", 0), stamp="DEATHS CONTINUED", stamp_at="continued",
         notes=[dict(text="A QUIET, DIFFERENT ROUTE", at="route", y=960, col=BROWN)],
         lines=["There was even a theory that the women were frightened to death by a priest, "
                "who walked through the First Clinic ringing a bell when he came to give last rites.",
                "So Semmelweis asked the priest to take a different route, quietly, with no bell.",
                "The deaths continued."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="NOTHING WORKED", at="Nothing", size=130),
        dict(text="THEN CAME 1847", at="1847", size=130, hl={"1847": RED})],
         lines=["Nothing worked.", "And then, in 1847, tragedy gave him the answer."]),

    # ------------------------------------------------------------ chapter 3
    chapter(3, "A FRIEND'S DEATH", "A friend's death"),
    dict(kind="portrait", dark=True, name=["JAKOB", "KOLLETSCHKA"], name_size=104, years="1803  –  1847", beard="none",
         plate="PROFESSOR, VIENNA",
         info=[dict(text="CLOSE FRIEND", at="friend"), dict(text="PERFORMED AUTOPSIES", at="autopsies")],
         lines=["Semmelweis had a close friend and colleague named Jakob Kolletschka, a professor who performed autopsies."]),
    dict(kind="stampicon", dark=True, icon="scalpel", size=640, icon_at=0.2, cut_at="cut",
         stamp="DIED  ·  MARCH 1847", stamp_at="died", stamp_size=60,
         notes=[dict(text="A STUDENT'S SCALPEL", at="student", y=200, col=BROWN)],
         lines=["During one examination, a student accidentally cut Kolletschka's finger with a scalpel.",
                "Within days, Kolletschka became very ill, and then he died."]),
    dict(kind="compare", title="THE SAME FINDINGS", title_at="exactly",
         left=dict(icon="table", title="KOLLETSCHKA", sub="his autopsy report", at="report"),
         right=dict(icon="bed", title="THE MOTHERS", sub="who died of childbed fever", at="mothers"),
         mid="=", mid_at="exactly",
         lines=["When Semmelweis read the report on his friend's death, he noticed something chilling.",
                "The findings looked almost exactly like those of the mothers dying of childbed fever."]),
    dict(kind="statement", dark=True, heads=[dict(text="EVERYTHING CLICKED", at="clicked", size=140, hl={"clicked": GOLD})],
         lines=["And suddenly, everything clicked."]),
    dict(kind="flow", dark=True, nodes=[
        dict(icon="table", label="AUTOPSY ROOM", at="autopsy", col=BROWN, x=360),
        dict(icon="hand", label="STRAIGHT ACROSS", at="walked", col=BROWN, kw=dict(germs=True), x=960),
        dict(icon="bed", label="MATERNITY WARD", at="maternity", col=BROWN, x=1560)],
         edges=[dict(a=0, b=1, at="walked", col=GOLD, pad=200, dots=True, dot_icon="germ", dot_size=46),
                dict(a=1, b=2, at="maternity", col=GOLD, pad=200, dots=True, dot_icon="germ", dot_size=46)],
         footer="NO HANDWASHING IN BETWEEN", footer_at="wash", footer_hl={"handwashing": RED},
         lines=["In the First Clinic, doctors and students often began their day in the autopsy room, "
                "studying the bodies of patients who had died.",
                "Then they walked straight to the maternity ward to examine women in labor.",
                "They didn't wash their hands properly in between.",
                "Why would they? Nobody knew about germs yet."]),
    dict(kind="compare", dark=True,
         left=dict(icon="doctor", title="DOCTORS & STUDENTS", at=0.2, verdict="AUTOPSIES, THEN BIRTHS", verdict_at=0.2, col=RED),
         right=dict(icon="midwife", title="MIDWIVES", at="midwives", verdict="NO AUTOPSIES", verdict_at="never", col=GREEN),
         lines=["The midwives in the Second Clinic never did autopsies."]),
    dict(kind="statement", dark=True, icon="hand", icon_size=250, kw=dict(germs=True), heads=[
        dict(text="CADAVEROUS PARTICLES", at="cadaverous", size=110, hl={"cadaverous": GOLD}),
        dict(text="THE DOCTORS WERE SPREADING IT", at="spreading", size=90, hl={"spreading": RED})],
         lines=["Semmelweis concluded that the doctors were carrying something from the autopsy room on their hands.",
                "He called it cadaverous particles.",
                "And they were passing it to the mothers. The doctors themselves were spreading the disease."]),

    # ------------------------------------------------------------ chapter 4
    chapter(4, "THE NEW RULE", "The new rule"),
    dict(kind="basin", dark=True, wash_at="wash", hands_at=0.1, label="CHLORINATED LIME", label_at="chlorinated",
         caps=[dict(text="MAY 1847", at="May", y=110, size=86),
               dict(text="THE NEW RULE", at="rule", y=195, size=34, font="black", track=6, col=GOLD)],
         lines=["In May 1847, he introduced a new rule.",
                "Before examining patients, every doctor and student had to wash their hands in a solution of chlorinated lime, "
                "a kind of chlorine disinfectant."]),
    dict(kind="flow", dark=True, title="WHY CHLORINE?", nodes=[
        dict(text="SMELL GONE", at="removed", col=BROWN, x=560, y=560),
        dict(text="CAUSE GONE?", at=("gone", 1), col=RED, x=1360, y=560)],
         edges=[dict(a=0, b=1, at=("gone", 1), col=GOLD, pad=260)],
         lines=["He chose chlorine because it removed the smell of the autopsy room, "
                "and he reasoned that if the smell was gone, whatever caused the disease might be gone too."]),
    dict(kind="linechart", title="FIRST CLINIC  ·  MOTHERS WHO DIED EACH MONTH, 1847", ymax=20, points=[
        dict(label="APRIL", v=18.3, at="eighteen", col=RED),
        dict(label="MAY", v=12.2, at=("eighteen", 0, 1.0), col=RED),
        dict(label="JUNE", v=2.2, at="two", col=GREEN),
        dict(label="JULY", v=1.2, at="lower", col=GREEN),
        dict(label="AUGUST", v=1.9, at=("lower", 0, 0.8), col=GREEN)],
         marker=dict(x=1.5, label="HANDWASHING STARTS (MID-MAY)", at="rule", col=GREEN),
         xsub="Vienna General Hospital, First Clinic - Semmelweis's own figures",
         note="JUNE 1847 TO FEB 1849: ABOUT 2% ON AVERAGE", note_at="Mothers", note_col=GREEN,
         lines=["The results were astonishing.",
                "In the months before the rule, the death rate in the First Clinic had been as high as about eighteen percent.",
                "Within a short time, it dropped to around two percent, and at times even lower.",
                "Mothers stopped dying. Just like that."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="SIMPLE. ALMOST FREE.", at="simple", size=120),
        dict(text="THOUSANDS OF LIVES", at="thousands", size=120, hl={"lives": GREEN})],
         lines=["This should have been the happy ending.",
                "A young doctor had found a simple, almost free way to save thousands of lives.",
                "All anyone had to do was wash their hands."]),
    dict(kind="portrait", dark=True, name=["FERDINAND", "VON HEBRA"], years="1816  –  1880", beard="full",
         plate="DERMATOLOGIST, VIENNA",
         info=[dict(text="IMPRESSED", at="impressed"), dict(text="SPREAD THE NEWS", at="news")],
         stamp="REMEMBER HIM", stamp_at="Remember", stamp_x=1390, stamp_y=850,
         lines=["A few colleagues were impressed. One of them, the dermatologist Ferdinand von Hebra, "
                "spread the news in a Vienna medical journal.",
                "Remember his name. He comes back later."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="THE BEGINNING OF", at="Instead", size=100),
        dict(text="HIS DOWNFALL", at="downfall", size=150, hl={"downfall": RED})],
         lines=["Instead, it was the beginning of his downfall."]),

    # ------------------------------------------------------------ chapter 5
    chapter(5, "THE BACKLASH", "The backlash"),
    dict(kind="statement", dark=True, icon="doctor", icon_size=240, heads=[
        dict(text="SENIOR DOCTORS WERE OFFENDED", at="offended", size=90),
        dict(text="WHAT THEY HEARD:", at="telling", size=64, col="#B8A88C"),
        dict(text="YOU CAUSED THEIR DEATHS", at="responsible", size=110, hl={"deaths": RED})],
         lines=["Many senior doctors were offended.",
                "Semmelweis was essentially telling them that they, the respected physicians, "
                "had been responsible for the deaths of their own patients."]),
    dict(kind="quote", dark=True, text="A gentleman's hands are clean.", at="gentleman", size=100,
         who="A VIEW SOME DOCTORS REPORTEDLY HELD", who_at="clean",
         lines=["Some reportedly argued that a gentleman's hands were clean."]),
    dict(kind="stampicon", dark=True, icon="germ", size=600, y=520, icon_at=0.2, title="IT DIDN'T FIT THE THEORIES", title_at="fit",
         stamp="NOT YET KNOWN", stamp_at="nobody",
         lines=["Others simply didn't believe it, because his explanation didn't fit the medical theories of the time.",
                "He couldn't show them the cause, because nobody yet knew that germs cause disease."]),
    dict(kind="checklist", dark=True, icon="portrait", title="IT DIDN'T HELP", items=[
        dict(text="SLOW TO PUBLISH", at="slow", mark="x"), dict(text="BLUNT", at="blunt", mark="x"),
        dict(text="ANGRY", at="angry", mark="x"), dict(text="IMPATIENT", at="impatient", mark="x"),
        dict(text="POWERFUL ENEMIES", at="enemies", mark="x")],
         lines=["It didn't help that Semmelweis was slow to publish his findings, "
                "and that when he did argue for them, he could be blunt, angry, and impatient.",
                "He made powerful enemies."]),
    dict(kind="stampicon", dark=True, icon="hospital", size=420, icon_at=0.2, title="1849", title_at="1849",
         stamp="NOT RENEWED", stamp_at="renewed",
         notes=[dict(text="HIS BOSS, PROFESSOR JOHANN KLEIN, WAS AGAINST HIM", at="Klein", y=960, col=BROWN, size=30)],
         lines=["Even his own boss, Professor Johann Klein, was against him.",
                "In 1849, his position at the hospital was not renewed."]),
    dict(kind="journey", river="Danube", cities=[
        dict(name="VIENNA", x=560, y=420, at=0.2, sub="AUSTRIA", col=RED),
        dict(name="PEST", x=1420, y=640, at="Pest", sub="NOW PART OF BUDAPEST", col=GREEN)],
         travel=dict(a=0, b=1, at="returned"),
         notes=[dict(text="HANDWASHING AGAIN", at="introduced", x=1420, y=800, col=TEAL),
                dict(text="DEATHS: UNDER 1%", at="percent", x=1420, y=880, col=GREEN)],
         lines=["He eventually left Vienna and returned to Hungary, to the city of Pest, now part of Budapest.",
                "There, at a small hospital, he introduced handwashing again.",
                "And again, the death rate of mothers fell dramatically, to under one percent."]),
    dict(kind="stampicon", dark=True, icon="book", size=400, icon_at=0.2, kw=dict(label="1861"),
         title="1861  ·  HIS BOOK", title_at="1861", stamp="DISMISSED", stamp_at="dismissed",
         notes=[dict(text="HARSH REVIEWS", at="harsh", y=960, col=BROWN)],
         lines=["In 1861, he finally published a full book on his discovery.",
                "Many reviews were harsh. Leading doctors across Europe dismissed it."]),
    dict(kind="letter", to="To my critics,", write_at=0.4, write_end="critics", sign_at="critics", seal_at="accusing",
         notes=[dict(text="HE ACCUSED THEM OF LETTING WOMEN DIE", at="accusing", y=1035, col=RED, size=30)],
         lines=["Frustrated and furious, Semmelweis wrote open letters to his critics, accusing them of letting women die."]),
    dict(kind="statement", dark=True, icon="brain", icon_at="illness", icon_size=220, heads=[
        dict(text="MORE AND MORE ERRATIC", at="erratic", size=110),
        dict(text="HISTORIANS STILL DEBATE WHY", at="debate", size=76, col="#B8A88C")],
         lines=["Over the next few years, his behavior became more and more erratic.",
                "Historians still debate exactly what was wrong.",
                "It may have been an illness affecting his brain, or the toll of years of rejection."]),

    # ------------------------------------------------------------ chapter 6
    chapter(6, "LOCKED AWAY", "Locked away"),
    dict(kind="gate", dark=True,
         caps=[dict(text="1865", at="1865", y=110, size=96),
               dict(text="AN ASYLUM NEAR VIENNA", at="asylum", y=200, size=34, font="black", track=6, col=GOLD)],
         notes=[dict(text="TOLD: A NEW INSTITUTE", at="told", y=1015, col=BROWN)],
         lines=["In 1865, his colleagues had him committed to an asylum near Vienna.",
                "He was tricked into going. He was told he was visiting a new institute."]),
    dict(kind="portrait", dark=True, name=["FERDINAND", "VON HEBRA"], years="1816  –  1880", beard="full",
         plate="DERMATOLOGIST, VIENNA",
         info=[dict(text="HIS EARLY SUPPORTER", at="supported")],
         stamp="LED HIM THERE", stamp_at="Hebra", stamp_x=1390, stamp_y=800,
         lines=["And the man who led him there was Ferdinand von Hebra.", "One of the few who had once supported him."]),
    dict(kind="gate", dark=True, still=True, close_at="realized",
         notes=[dict(text="BEATEN BY THE GUARDS", at="beaten", y=1015, col=RED)],
         lines=["When Semmelweis realized where he was and tried to leave, he was beaten by the guards."]),
    dict(kind="portrait", dark=True, name=["IGNAZ", "SEMMELWEIS"], years="1818  –  1865",
         info=[dict(text="DIED TWO WEEKS LATER", at="dead"), dict(text="AGE 47", at="forty"),
               dict(text="AN INFECTED WOUND ON HIS HAND", at="infected", size=34)],
         lines=["Two weeks later, Ignaz Semmelweis was dead.",
                "He was forty-seven years old.",
                "The cause was an infected wound on his hand, possibly from that beating."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="HE FOUGHT INFECTION", at="fought", size=130),
        dict(text="AND DIED OF ONE", at="died", size=130, hl={"one": RED})],
         lines=["The man who had fought to stop deadly infections died from one."]),

    # ------------------------------------------------------------ chapter 7
    chapter(7, "RIGHT ALL ALONG", "Right all along"),
    dict(kind="statement", dark=True, heads=[
        dict(text="THE CRUELEST PART", at="cruelest", size=90, col="#B8A88C"),
        dict(text="THE WORLD CAUGHT UP", at="caught", size=130)],
         lines=["And here's the cruelest part.", "Just a few years later, the world caught up."]),
    dict(kind="timeline", dark=True, title="TOO LATE FOR HIM", points=[
        dict(label="HANDWASHING", v="1847", at=0.3, col=GOLD, up=True),
        dict(label="PASTEUR: GERMS", v="1860s", at="Pasteur", col="#7FA7C9", up=False),
        dict(label="SEMMELWEIS DIES", v="1865", at=("microscopic", 0), col=RED, up=True),
        dict(label="LISTER: ANTISEPTICS", v="1867", at="Lister", col=GREEN, up=False)],
         note="GERM THEORY: HE WAS RIGHT", note_at="explained", note_hl={"right": GREEN},
         lines=["In the 1860s, the French scientist Louis Pasteur was showing that microscopic germs cause disease.",
                "In 1867, the British surgeon Joseph Lister began using antiseptics in surgery, and infections plummeted.",
                "Germ theory explained exactly what Semmelweis had seen."]),
    dict(kind="statement", dark=True, heads=[
        dict(text="RIGHT ALL ALONG", at="right", size=140, hl={"right": GREEN}),
        dict(text="HE NEVER SAW IT ADMITTED", at="live", size=80, col="#B8A88C")],
         lines=["He had been right all along.", "He just didn't live to see anyone admit it."]),
    dict(kind="icons_row", dark=True, title="HOW HE IS REMEMBERED", title_at="Today", items=[
        dict(icon="hand", label="HAND HYGIENE", sub="a pioneer", at="pioneer", lsize=36),
        dict(icon="hospital", label="A UNIVERSITY", sub="in Budapest", at="university", lsize=36),
        dict(icon="brain", label="A REFLEX", sub="in psychology", at="reflex", lsize=36)],
         lines=["Today, Semmelweis is remembered as a pioneer of hand hygiene and infection control.",
                "A university in Budapest carries his name.",
                "And there's even a term in psychology called the Semmelweis reflex."]),
    dict(kind="statement", dark=True, icon="brain", icon_size=200, heads=[
        dict(text="THE SEMMELWEIS REFLEX", at=0.1, size=100, hl={"reflex": GOLD}),
        dict(text="REJECTING NEW EVIDENCE", at="reject", size=100),
        dict(text="BECAUSE IT CLASHES WITH WHAT WE BELIEVE", at="contradicts", size=58, col="#B8A88C")],
         lines=["It describes our tendency to reject new evidence, simply because it contradicts what we already believe."]),
    dict(kind="basin", dark=True, wash_at="wash", hands_at=0.1,
         caps=[dict(text="NEXT TIME YOU WASH YOUR HANDS...", at="next", y=130, size=60)],
         lines=["So the next time you wash your hands, take a second to think about Ignaz Semmelweis."]),
    dict(kind="counter", dark=True, value=20, suffix=" SECONDS", label="THE IDEA THAT DESTROYED HIM",
         sub="something we teach to small children", icon="hand", col=GOLD, at="twenty", count=1.2,
         lines=["Something that takes twenty seconds, something we teach to small children, "
                "was once an idea so controversial that it destroyed the man who discovered it."]),
    dict(kind="endcard", dark=True, kicker="NEXT WEDNESDAY", heads=["THE WOMAN WHOSE", "CELLS NEVER DIED"], size=88,
         hl={"never": RED}, sub_at="subscribe", hold=15.0,
         lines=["If you liked this story, subscribe for more of the people science got wrong, and the ones who were right too early.",
                "Next Wednesday: the woman whose cells never died.",
                "And tell me in the comments: what's an idea people laugh at today, that will turn out to be right?"]),
]


def thumbnail(c):
    """1280x720: dark old-film look, the portrait glowing on the right, 'THEY LAUGHED AT HIM' on the left."""
    from icons_doc import draw_bust
    w, h = 1280, 720
    c.clear(D.C("#100C08"))
    g = skia.GradientShader.MakeRadial(skia.Point(960, 360), 520, [D.C("#7A5634", 0.95), D.C("#100C08", 0.0)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=g))
    draw_bust(c, 965, 375, 640, beard="none", glow="#9C7448", inner="#3A2A1C")
    v = skia.GradientShader.MakeRadial(skia.Point(w / 2, h / 2), w * 0.7, [D.C("#000000", 0.0), D.C("#000000", 0.55)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=v))
    c.save(); c.translate(1090, 610); c.rotate(-14)
    D.icon(c, "hand", 0, 0, 230, germs=True)
    c.restore()
    D.text(c, "THEY", 60, 150, "condensed", 150, WHITE, align="l", shadow=10)
    D.text(c, "LAUGHED", 60, 315, "condensed", 170, WHITE, align="l", shadow=10)
    D.rrect(c, 50, 405, 360, 150, 14, RED)
    D.text(c, "AT HIM", 230, 482, "condensed", 128, WHITE)
    D.pill(c, 60, 625, "FOR SAYING: WASH YOUR HANDS", "black", 30, GOLD, INK, pad=26, track=2, align="l")


UPLOAD = {
    "title": "The Doctor They Locked Away for Saying 'Wash Your Hands'",
    "description": (
        "In 1840s Vienna, women begged not to be taken to one maternity ward - because there, mothers were dying of "
        "childbed fever at a terrifying rate. A young doctor, Ignaz Semmelweis, found out why. "
        "His reward was mockery, the end of his career, and a death in an asylum - just before germ theory proved him right.\n\n"
        "{CHAPTERS}\n\n"
        "Key facts:\n"
        "- Vienna General Hospital, 1841-1846: about 9.9% of mothers died in the First Clinic (doctors and students) "
        "vs about 3.9% in the Second Clinic (midwives)\n"
        "- April 1847: 18.3% in the First Clinic. Chlorinated-lime handwashing began in mid-May 1847; "
        "June 2.2%, July 1.2%, August 1.9%; about 2% on average from June 1847 to February 1849\n"
        "- Jakob Kolletschka died in March 1847 after a scalpel cut during an autopsy\n"
        "- St. Rochus Hospital, Pest: deaths under 1% with handwashing\n"
        "- 1861: Semmelweis's book on childbed fever; harsh reviews\n"
        "- 1865: committed to an asylum near Vienna; died two weeks later, aged 47\n\n"
        "Sources: Semmelweis's own clinic figures (as reproduced in medical-history reviews), "
        "Epidemiology & Infection (2008, 'Semmelweis and the aetiology of puerperal sepsis 160 years on'), "
        "European Journal of Epidemiology (2022), Medical Journal of Australia (2018), Science History Institute.\n"
        "Some details of his last weeks come from later biographies and are still debated by historians.\n"
        "Illustrations are reconstructions, not photos. AI voice.\n\n"
        "Subscribe for more of the people science got wrong - and the ones who were right too early.\n\n"
        "#semmelweis #history #medicalhistory"
    ),
    "tags": ["semmelweis", "ignaz semmelweis", "wash your hands", "medical history", "history of medicine", "germ theory",
             "childbed fever", "puerperal fever", "semmelweis reflex", "science history", "history documentary",
             "the forgotten lab"],
    "pinned": "What's an idea people laugh at today that you think will turn out to be right? 👇",
}
