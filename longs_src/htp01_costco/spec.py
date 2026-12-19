"""How They Profit #1 - The Real Reason Costco Makes Billions (Hint: It's the Card).

Numbers: Costco fiscal year 2026 (ended Aug 30, 2026) unless the line says otherwise. Sources in UPLOAD below.
"""
import math

import draw as D
from draw import RED, BLUE, GREEN, GOLD, ORANGE, INK, MUTED, WHITE

SLUG = "how-they-profit-001-costco"
TITLE = "The Real Reason Costco Makes Billions (Hint: It's the Card)"
CHANNEL = "HOW THEY PROFIT"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+2%", "+0Hz"
BPM = 96

SCENES = [
    # ------------------------------------------------------------ hook
    dict(kind="tag", dark=True, item="hotdog", price="$1.50", at="fifty", stamp="SINCE 1985", stamp_at="1985",
         lines=["A hot dog and a drink at Costco cost a dollar fifty.", "The exact same price as in 1985."]),
    dict(kind="tag", dark=True, item="chicken", price="$4.99", at="ninety-nine", stamp="SINCE 2009", stamp_at="2009",
         lines=["A whole rotisserie chicken? Four ninety-nine.", "That price hasn't moved since 2009."]),
    dict(kind="badges", dark=True, title="MAXIMUM MARKUP", title_at="markups",
         items=[dict(v="14%", label="BIG BRANDS", col=BLUE, at="fourteen"),
                dict(v="15%", label="COSTCO'S OWN BRAND", col=RED, at="Fifteen")],
         lines=["And on almost everything else, Costco has long kept a cap on its markups.",
                "About fourteen percent on big brands. Fifteen on its own brand."]),
    dict(kind="counter", dark=True, value=9.2, dec=1, prefix="$", suffix=" BILLION", label="PROFIT IN ONE YEAR",
         sub="net income, fiscal year 2026", col=GREEN, at="nine",
         lines=["Most stores would call that a terrible business plan.",
                "And yet, in its last fiscal year, Costco made over nine billion dollars in profit."]),
    dict(kind="reveal", dark=True, line1="WHERE DOES THE MONEY COME FROM?", line1_at=0.1, at="plastic",
         line2="THE REAL BUSINESS", line2_at="wallet", tier="GOLD STAR",
         lines=["So where does that money really come from?", "Not the hot dog. Not the chicken.",
                "It comes from a piece of plastic that millions of people carry in their wallet."]),
    dict(kind="title", kicker="HOW THEY PROFIT  ·  EPISODE 1", heads=["HOW COSTCO", "REALLY MAKES MONEY"],
         hl={"money": RED}, icon="card", tier="GOLD STAR", hold=0.9,
         lines=["This is how Costco really makes money."]),

    # ------------------------------------------------------------ part 1
    dict(kind="chapter", num=1, title="THE IMPOSSIBLE MATH", chapter_name="The impossible math", hold=0.5,
         lines=["Part one. The impossible math."]),
    dict(kind="counter", value=303, prefix="$", suffix=" BILLION", label="TOTAL REVENUE", sub="fiscal year 2026",
         icon="cart", col=BLUE, at="three",
         lines=["Let's start with the numbers.",
                "In its last fiscal year, Costco brought in about three hundred and three billion dollars."]),
    dict(kind="hbars", title="WHAT COSTCO KEPT", rows=[
        dict(label="REVENUE", v=303, show="$303B", col=BLUE, at=0.2),
        dict(label="NET PROFIT", v=9.2, show="$9.2B", col=GREEN, at="nine")],
         note="ABOUT 3 CENTS PER $1", note_at="cents",
         lines=["Out of all that, it kept about nine point two billion as profit.",
                "That's around three cents for every dollar you spend."]),
    dict(kind="vbars", title="LEFT FROM EACH $1 AFTER PAYING FOR THE PRODUCT", max=30, rows=[
        dict(label="COSTCO", v=11, show="$0.11", col=RED, at="eleven", sub="gross margin ~11%, FY2026"),
        dict(label="WALMART", v=24, show="$0.24", col=BLUE, at="twenty-four", sub="gross margin ~24%, FY2026")],
         lines=["Here's why. After paying for the products themselves, Costco keeps only about eleven cents of every dollar of sales.",
                "Walmart keeps about twenty-four."]),
    dict(kind="icons_row", title="PAID OUT OF THOSE 11 CENTS", items=[
        dict(icon="warehouse", label="WAREHOUSES", sub="900+ around the world", at="warehouses"),
        dict(icon="truck", label="TRUCKS", sub="moving the goods", at="trucks"),
        dict(icon="person", label="355,000+ STAFF", sub="employees", at="employees", kw=dict(col=BLUE))],
         lines=["And out of those eleven cents, Costco still has to pay for its warehouses, its trucks, "
                "and more than three hundred and fifty thousand employees."]),
    dict(kind="counter", value=2, suffix=" CENTS", label="STORE PROFIT PER $1 OF SALES",
         sub="operating profit without the membership fees, before taxes", col=RED, at="two", count=0.9,
         lines=["Take the membership fees out, and the stores themselves earn only about two cents on every dollar, before taxes.",
                "Basically nothing."]),
    dict(kind="statement", icon="bubble", kw=dict(word="???"), icon_at=0.1,
         lines=["So the real money has to be coming from somewhere else."],
         heads=[dict(text="SO WHERE IS THE MONEY?", at="real", hl={"money": RED})]),

    # ------------------------------------------------------------ part 2
    dict(kind="chapter", num=2, title="THE $65 CARD", chapter_name="The $65 card", hold=0.5,
         lines=["Part two. The sixty-five dollar card."]),
    dict(kind="cards2", title="YOU PAY JUST TO GET IN", items=[
        dict(name="GOLD STAR", tier="GOLD STAR", col="#D59A1E", price="$65 / YEAR", at="Gold", price_at="sixty-five"),
        dict(name="EXECUTIVE", tier="EXECUTIVE", col=INK, price="$130 / YEAR", at="Executive", price_at="thirty")],
         lines=["To shop at Costco, you need a membership.",
                "In the US, the basic Gold Star card costs sixty-five dollars a year.",
                "The Executive card costs a hundred and thirty."]),
    dict(kind="counter", value=5.9, dec=1, prefix="$", suffix=" BILLION", label="MEMBERSHIP FEES IN ONE YEAR",
         sub="fiscal year 2026", icon="card", col=BLUE, at="five",
         lines=["Last fiscal year, all those fees added up to five point nine billion dollars."]),
    dict(kind="share", rows=[
        dict(title="REVENUE", total="$303B", at="revenue", segs=[
            dict(label="SELLING PRODUCTS", frac=0.98, col=BLUE, show="98%"),
            dict(label="MEMBERSHIP FEES", frac=0.02, col=RED, show="2%", at="two")]),
        dict(title="OPERATING PROFIT", total="$11.7B", at="operating", segs=[
            dict(label="EQUAL TO THE FEES", frac=0.505, col=RED, show="$5.9B"),
            dict(label="EVERYTHING ELSE", frac=0.495, col=GREEN, show="$5.8B", at="half")])],
         note="2% OF REVENUE = HALF THE PROFIT", note_at="profit", note_hl={"half": RED},
         lines=["Now here's the trick.", "Those fees were only about two percent of Costco's revenue.",
                "But they were equal to about half of its operating profit."]),
    dict(kind="flow", nodes=[
        dict(icon="card", label="YOUR FEE", at=0.3, kw=dict(tier="GOLD STAR")),
        dict(text="NO PRODUCT", at="product", col=MUTED),
        dict(icon="dollar", label="PROFIT", at="bottom", col=GREEN)],
         edges=[dict(a=0, b=1, at="nothing", col=INK, pad=200), dict(a=1, b=2, at="bottom", col=GREEN, pad=200, dots=True)],
         footer="ALMOST PURE PROFIT", footer_at="line", footer_hl={"profit": GREEN},
         lines=["And that money is almost pure profit.",
                "A membership card costs almost nothing to make. There's no product to buy, and no shelf to stock.",
                "Each renewal goes almost straight to the bottom line."]),
    dict(kind="statement", icon="card", icon_at=0.1, kw=dict(tier="GOLD STAR"),
         heads=[dict(text="THE PROFIT ARRIVES", at="real", hl={"profit": GREEN}),
                dict(text="THE DAY YOU PAY", at="paid", hl={"pay": RED})],
         lines=["Think about what that means.",
                "Costco can sell products at almost no profit, because the real profit already arrived the day you paid for your card."]),

    # ------------------------------------------------------------ part 3
    dict(kind="chapter", num=3, title="WHY NOBODY CANCELS", chapter_name="Why nobody cancels", hold=0.5,
         lines=["Part three. Why nobody cancels."]),
    dict(kind="people", col=GREEN, states=[
        dict(at="ninety-two", pct=92.3, label="RENEW  ·  US & CANADA", sub="fiscal year 2026"),
        dict(at="ninety", pct=89.8, label="RENEW  ·  WORLDWIDE", sub="fiscal year 2026", big="9 OUT OF 10 PAY AGAIN")],
         lines=["A yearly fee should scare people away.",
                "But Costco's renewal rate in the US and Canada is about ninety-two percent.",
                "Worldwide, it's almost ninety."]),
    dict(kind="math", title="THE MEMBER'S BET", rows=[
        dict(left="THE CARD", right="-$65", col=RED, at="costs"),
        dict(left="WHAT YOU SAVE IN A YEAR", right="+ ???", col=GREEN, at="save")],
         result=dict(text="SAVE MORE THAN $65 = YOU WIN", at="ahead"),
         lines=["Why? Because the math feels easy.",
                "The card costs sixty-five dollars. If you save more than that over a whole year, you come out ahead."]),
    dict(kind="cycle", nodes=[dict(label="YOU PAID $65", at="paid", col=RED),
                              dict(label="WANT YOUR MONEY'S WORTH", at="worth", col=BLUE),
                              dict(label="SHOP MORE", at="shop", col=GREEN)],
         close_at="more", spin_at="more", center="THE LOOP", center_icon="card", center_at=0.2,
         lines=["And once you've paid, you want to get your money's worth.", "So you shop at Costco even more."]),
    dict(kind="math", title="THE EXECUTIVE UPGRADE", rows=[
        dict(left="EXTRA COST PER YEAR", right="$65", col=RED, at="more"),
        dict(left="CASH BACK ON MOST PURCHASES", right="2%", col=GREEN, at="percent"),
        dict(left="BIGGEST REWARD PER YEAR", right="$1,250", col=GREEN, at="twelve")],
         result=dict(text="PAYS FOR ITSELF ABOVE $3,250 A YEAR", at="thousand"),
         lines=["Then there's the Executive card.",
                "It costs sixty-five dollars more, but gives back two percent on most purchases, up to twelve hundred and fifty dollars a year.",
                "Spend more than about three thousand two hundred and fifty dollars a year, and the upgrade pays for itself."]),
    dict(kind="statement", heads=[
        dict(text="BIGGEST SHOPPERS", at="people", size=110),
        dict(text="PAY THE BIGGEST FEES", at=("pay", 0), size=110, hl={"fees": RED}),
        dict(text="NEARLY HALF ARE EXECUTIVE", at="half", size=80, col=MUTED, hl={"executive": BLUE})],
         lines=["So the people who shop the most get pushed to pay the most in fees.",
                "And they love it. Executive members are now close to half of all paid members, and they do most of the spending."]),

    # ------------------------------------------------------------ part 4
    dict(kind="chapter", num=4, title="THE HOT DOG TRAP", chapter_name="The hot dog trap", hold=0.5,
         lines=["Part four. The hot dog trap."]),
    dict(kind="tag", item="hotdog", price="$1.50", at="fifty", stamp="40 YEARS", stamp_at="years",
         top="NOT THERE TO MAKE MONEY", top_at="Because",
         lines=["So why keep the hot dog at a dollar fifty for forty years?",
                "Because it's not there to make money. It's there to make a point."]),
    dict(kind="counter", value=245, suffix=" MILLION", label="HOT DOG COMBOS SOLD", sub="fiscal year 2025, at $1.50 each",
         icon="hotdog", col=RED, at="two",
         lines=["And people notice. Costco sold about two hundred and forty-five million of those combos in fiscal 2025."]),
    dict(kind="statement", icon="bubble", kw=dict(word="CHEAP!"), icon_at="brain",
         heads=[dict(text="COSTCO = CHEAP", at="cheap", hl={"cheap": RED}),
                dict(text="EVEN WHEN IT ISN'T", at="Even", size=90, col=MUTED)],
         lines=["Every time you see that price, your brain files Costco under one word: cheap.",
                "Even if the TV you bought on the same trip wasn't the best deal in town."]),
    dict(kind="quote", dark=True, text="If you raise the effing hot dog, I will kill you. Figure it out.",
         who="JIM SINEGAL, COSTCO CO-FOUNDER", who_sub="as told by former CEO Craig Jelinek", at="answer", who_at="Figure",
         lines=["Costco takes this very seriously.",
                "Former CEO Craig Jelinek has told the story of asking co-founder Jim Sinegal to raise the hot dog price.",
                "Sinegal's answer: If you raise the effing hot dog, I will kill you. Figure it out."]),
    dict(kind="counter", value=157, suffix=" MILLION", label="ROTISSERIE CHICKENS SOLD", sub="fiscal year 2025, at $4.99 each",
         icon="chicken", col=ORANGE, at="hundred",
         lines=["The rotisserie chicken works the same way.",
                "Costco sold about a hundred and fifty-seven million of them in fiscal 2025, at four ninety-nine each.",
                "That's more than four hundred thousand chickens a day."]),
    dict(kind="store", items=[dict(icon="tv", label="TV"), dict(icon="shirt", label="CLOTHES"), dict(icon="snack", label="SNACKS")],
         walk_at="walk", walk_end="cart",
         lines=["And in many warehouses, the chickens sit near the back.",
                "To get there, you walk past the TVs, the clothes, the snacks...",
                "And a few extra things end up in your cart."]),
    dict(kind="statement", heads=[dict(text="CHEAP STUFF = BAIT", at="bait", hl={"bait": RED}),
                                  dict(text="THE CARD = THE BUSINESS", at=("business", 1), hl={"card": BLUE})],
         lines=["The cheap stuff isn't the business. It's the bait.",
                "The real business is making sure you never want to give up that card."]),

    # ------------------------------------------------------------ part 5
    dict(kind="chapter", num=5, title="BUILT TO BE CHEAP", chapter_name="Built to be cheap", hold=0.5,
         lines=["Part five. A store built to be cheap."]),
    dict(kind="vsgrid", left=dict(title="TYPICAL SUPERMARKET", n=600, cols=30, show="30,000+ ITEMS", at="supermarket", col=MUTED),
         right=dict(title="COSTCO WAREHOUSE", n=80, cols=10, show="ABOUT 4,000", at="warehouse", col=RED),
         note="1 square = 50 different products", note_at="warehouse",
         lines=["To keep prices that low, Costco cuts costs everywhere. Start with the shelves.",
                "A typical supermarket carries tens of thousands of different products.",
                "A Costco warehouse carries only about four thousand."]),
    dict(kind="flow", nodes=[dict(icon="warehouse", label="COSTCO", at=0.2, x=520, y=560),
                             dict(icon="factory", label="SUPPLIER", at="suppliers", x=1400, y=560)],
         edges=[dict(a=0, b=1, label="MILLIONS OF UNITS", at="enormous", col=BLUE, curve=0.18, pad=200),
                dict(a=1, b=0, label="LOWEST PRICE", at="lowest", col=GREEN, curve=0.18, pad=200, ly=0)],
         lines=["Fewer products means Costco buys each one in enormous amounts.",
                "And when you're ordering millions of units, suppliers compete to give you their lowest price."]),
    dict(kind="counter", value=100, prefix="$", suffix=" BILLION", label="KIRKLAND SIGNATURE SALES",
         sub="Costco's own brand, fiscal year 2026 (per Costco)", icon="boxes", col=RED, at="hundred",
         lines=["That's also the secret behind Kirkland Signature, Costco's own brand.",
                "Costco says it passed one hundred billion dollars in sales last fiscal year.",
                "On its own, that would be one of the biggest consumer brands in the world."]),
    dict(kind="checklist", icon="warehouse", title="BUILT FOR LOW COSTS", items=[
        dict(text="CONCRETE FLOORS", at="Concrete"), dict(text="METAL RACKS", at="Metal"),
        dict(text="GOODS ON SHIPPING PALLETS", at="pallets"), dict(text="NO FANCY DISPLAYS", at="fancy"),
        dict(text="ALMOST NO TV ADS", at="ads")],
         lines=["Then look at the building itself.", "Concrete floors. Metal racks. Products still on their shipping pallets.",
                "No fancy displays. And almost no TV ads."]),
    dict(kind="flow", nodes=[dict(icon="truck", label="TRUCK", at=0.2), dict(icon="boxes", label="PALLET", at="pallet"),
                             dict(icon="warehouse", label="SALES FLOOR", at="floor")],
         edges=[dict(a=0, b=1, at="pallet"), dict(a=1, b=2, at="floor")],
         footer="SAVED COSTS = LOWER PRICES", footer_at="lower", footer_hl={"lower": GREEN},
         lines=["Every pallet that goes straight from the truck to the floor saves hours of work.",
                "And every dollar saved can go back into lower prices."]),
    dict(kind="timeline", title="THE SPEED TRICK", points=[
        dict(label="GOODS ARRIVE", v="DAY 1", at="sells", col=MUTED, up=True),
        dict(label="YOU PAY COSTCO", v="SOLD!", at="shoppers", col=GREEN, up=False),
        dict(label="COSTCO PAYS SUPPLIER", v="LATER", at="suppliers", col=RED, up=True)],
         note="YOUR MONEY HELPS STOCK THE SHELVES", note_at="shelves", note_hl={"money": GREEN},
         lines=["And here's a quieter trick: speed.",
                "Costco sells its products so fast that it often gets paid by shoppers before it has to pay its suppliers.",
                "In a way, your money helps stock the shelves."]),
    dict(kind="carousel", title="THE TREASURE HUNT", title_at="treasure", items=[
        dict(icon="boxes", label="KAYAK"), dict(icon="tv", label="BIG TV"), dict(icon="boxes", label="PIZZA OVEN"),
        dict(icon="shirt", label="JACKET"), dict(icon="boxes", label="PATIO SET"), dict(icon="snack", label="SNACK BOX")],
         note="BUY IT NOW OR IT'S GONE", note_at="gone", note_hl={"now": RED},
         lines=["There's one more piece: the treasure hunt.",
                "Part of the store keeps changing. A kayak one week. A pizza oven the next.",
                "If you see something you like, you grab it now, because next time it might be gone."]),
    dict(kind="statement", heads=[dict(text="MORE VISITS", at="coming"),
                                  dict(text="CARD FEELS WORTH IT", at="visit", hl={"worth": GREEN})],
         lines=["That feeling of 'better grab it now' keeps members coming back just to see what's new.",
                "And every visit makes the card feel worth it."]),

    # ------------------------------------------------------------ part 6
    dict(kind="chapter", num=6, title="THE HIDDEN EXTRAS", chapter_name="The hidden extras", hold=0.5,
         lines=["Part six. The hidden extras."]),
    dict(kind="flow", nodes=[dict(icon="gas", label="CHEAP GAS", at="gas", col=RED),
                             dict(icon="card", label="MEMBERS ONLY", at="members", kw=dict(tier="GOLD STAR")),
                             dict(text="RENEW", at="keep", col=GREEN)],
         edges=[dict(a=0, b=1, at="members"), dict(a=1, b=2, at="keep", col=GREEN)],
         lines=["Costco also sells gas, often for less than the station down the road.",
                "But only members can fill up there.",
                "So cheap gas becomes one more reason to keep paying for the card."]),
    dict(kind="math", title="ONE CARD NETWORK", rows=[
        dict(left="CREDIT CARDS (US STORES)", right="VISA ONLY", col=BLUE, at="Visa"),
        dict(left="SALES IN ONE YEAR", right="$297B", col=INK, at="almost"),
        dict(left="CARD FEES CUT BY", right="0.1%", col=GREEN, at="tenth", op="x")],
         result=dict(text="ABOUT $300 MILLION A YEAR", at=("million", 0)),
         lines=["In its US warehouses, Costco takes only one kind of credit card: Visa.",
                "Giving one card network all that business helps Costco push for lower card fees.",
                "And on almost three hundred billion dollars of sales, every tenth of a percent saved is worth about three hundred million dollars."]),
    dict(kind="people", col=BLUE, states=[
        dict(at="ninety", pct=90, show="90%+", label="EMPLOYEES WHO STAY", sub="Costco, fiscal 2026 annual report",
             big="LESS HIRING, BETTER SERVICE", big_at="hiring")],
         lines=["And Costco pays its workers more than most retailers.", "That sounds expensive. But people stay.",
                "Costco says its employee retention is above ninety percent, so it spends less on hiring and training."]),

    # ------------------------------------------------------------ part 7
    dict(kind="chapter", num=7, title="THE COSTCO MACHINE", chapter_name="The Costco machine", hold=0.5,
         lines=["Part seven. The Costco machine."]),
    dict(kind="cycle", nodes=[dict(label="LOW PRICES", at="Low", col=GREEN), dict(label="MORE MEMBERS", at="members", col=BLUE),
                              dict(label="MORE FEES", at="fees", col=RED), dict(label="BUYING POWER", at="buying", col=ORANGE)],
         close_at="keep", spin_at="spins", center="THE COSTCO MACHINE", center_icon="card", center_at=0.2,
         lines=["Put it all together, and you get a loop.", "Low prices bring in more members.",
                "More members bring in more fees.", "And more fees, plus all that buying power, keep prices low.",
                "Then the loop spins again."]),
    dict(kind="counter", value=930, suffix="+", label="COSTCO WAREHOUSES", sub="end of fiscal 2026 - about 25 more than a year before",
         icon="warehouse", col=BLUE, at="nine",
         lines=["And more members means more warehouses.",
                "Costco now has more than nine hundred and thirty of them, and it added about twenty-five in its last fiscal year alone."]),
    dict(kind="timeline", title="GOLD STAR FEE IN THE US", points=[
        dict(label="2006", v="$50", at=0.6, col=MUTED, up=True), dict(label="2011", v="$55", at=1.1, col=MUTED, up=True),
        dict(label="2017", v="$60", at=1.6, col=MUTED, up=True), dict(label="SEPT 2024", v="$65", at="September", col=RED, up=True)],
         note="ONE RAISE EVERY 5 TO 7 YEARS", note_at="sixty-five",
         lines=["Costco only raises its membership fee about every five to seven years.",
                "The last time was in September 2024, from sixty to sixty-five dollars."]),
    dict(kind="math", title="WHY A $5 RAISE MATTERS", rows=[
        dict(left="PAID MEMBERSHIPS", right="80M+", col=BLUE, at="eighty"),
        dict(left="GOLD STAR RAISE", right="+$5", col=RED, at="five", op="x")],
         result=dict(text="HUNDREDS OF MILLIONS A YEAR", at="hundreds"),
         lines=["With more than eighty million paid memberships, even a five-dollar raise is worth hundreds of millions of dollars a year."]),
    dict(kind="statement", heads=[dict(text="A SUBSCRIPTION BUSINESS", at="subscription", hl={"subscription": BLUE}),
                                  dict(text="IN A WAREHOUSE COSTUME", at="costume")],
         lines=["That's why investors love Costco.", "It's basically a subscription business... wearing a warehouse costume."]),

    # ------------------------------------------------------------ ending
    dict(kind="reveal", dark=True, line1="NOT THE HOT DOG. NOT THE CHICKEN.", line1_at=0.3, at="card",
         line2="THE CARD IS THE BUSINESS", line2_at="sells", tier="GOLD STAR",
         lines=["So the real reason Costco makes billions isn't the hot dog, the chicken, or the giant TVs.",
                "It's that sixty-five dollar card.",
                "Costco sells you the right to shop there. Then it does everything it can to make sure you think it's worth it, every single year."]),
    dict(kind="endcard", heads=["McDONALD'S ISN'T A", "BURGER COMPANY"], hl={"burger": RED}, sub_at="Subscribe", hold=17.0,
         lines=["Next week: McDonald's. Most people think it's a burger company.",
                "The money says otherwise. Subscribe so you don't miss it."]),
]


def thumbnail(c):
    """1280x720: dark, '$65 CARD' huge, the card glowing, a red arrow, the yearly fee money in green."""
    w, h = 1280, 720
    c.clear(D.C("#0B1020"))
    import skia
    g = skia.GradientShader.MakeRadial(skia.Point(900, 380), 560, [D.C("#2350A8", 0.9), D.C("#0B1020", 0.0)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=g))
    c.save(); c.translate(905, 360); c.rotate(-10)
    D.icon(c, "card", 0, 0, 560, tier="GOLD STAR")
    c.restore()
    D.text(c, "$65", 60, 250, "anton", 300, GOLD, align="l", shadow=10)
    D.text(c, "CARD", 70, 500, "anton", 230, WHITE, align="l", shadow=10)
    D.arrow(c, 520, 560, 700, 470, 1.0, RED, 22, head=60, curve=-0.25)
    D.rrect(c, 760, 560, 400, 110, 22, GREEN)
    D.text(c, "$5.9B A YEAR", 960, 615, "anton", 72, WHITE)
    c.save(); c.translate(1130, 110); c.rotate(12)
    D.icon(c, "hotdog", 0, 0, 170)
    D.line(c, -80, -60, 80, 60, RED, 16); D.line(c, 80, -60, -80, 60, RED, 16)
    c.restore()


UPLOAD = {
    "title": "The Real Reason Costco Makes Billions (Hint: It's the Card)",
    "description": (
        "Costco sells a $1.50 hot dog, a $4.99 chicken and keeps its markups tiny... yet it made over $9 billion last year. "
        "The secret is the $65 card in your wallet.\n\n"
        "{CHAPTERS}\n\n"
        "Numbers are from Costco's fiscal year 2026 (ended August 30, 2026) unless noted:\n"
        "- Total revenue about $303 billion; membership fees $5.9 billion; operating income about $11.7 billion; net income $9.2 billion\n"
        "- Renewal rate 92.3% in the US & Canada, 89.8% worldwide\n"
        "- Gold Star $65 / Executive $130 a year in the US since September 2024; Executive reward 2%, up to $1,250 a year\n"
        "- Kirkland Signature passed $100 billion in sales in fiscal 2026 (Costco)\n"
        "- About 157 million rotisserie chickens sold in fiscal 2025\n"
        "- Gross margin: Costco about 11%, Walmart about 24% (fiscal 2026)\n"
        "- The 14% / 15% markup cap is a long-standing rule credited to co-founder Jim Sinegal (Fortune and others)\n\n"
        "Sources: Costco fiscal 2026 results and 10-K (investor.costco.com), Walmart fiscal 2026 results, Fortune, Business Insider.\n"
        "Not financial advice. Visuals are illustrations; Costco is not involved with this video.\n\n"
        "#costco #business #howtheymakemoney #money"
    ),
    "tags": ["costco", "how costco makes money", "costco business model", "costco membership", "costco membership fee",
             "kirkland signature", "costco hot dog", "how they profit", "business explained", "retail business model"],
    "pinned": "Is your Costco card worth it? How much do you think you save in a year? 👇",
}
