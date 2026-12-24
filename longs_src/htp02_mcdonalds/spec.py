"""How They Profit #2 - McDonald's Isn't a Burger Company (It's a Landlord).

Numbers: McDonald's fiscal year 2025 (calendar year, ended Dec 31, 2025; 10-K filed Feb 2026) unless the line says
otherwise. History: 1954-1961. Sources in UPLOAD below.

This episode adds its own icons (burger, fries, restaurant, land, lease, key, shake, lot) and one scene kind
("landlord", "reveal2") here in the spec: they are registered into draw.ICONS / TEMPLATES when the spec loads,
so the shared engine files stay untouched.
"""
import math

import skia

import draw as D
from draw import RED, BLUE, GREEN, GOLD, ORANGE, INK, MUTED, WHITE
from templates import TEMPLATES, fg, pop_scale

SLUG = "how-they-profit-002-mcdonalds"
TITLE = "How McDonald's Collects $10.4 Billion in Rent Every Year"
CHANNEL = "HOW DO THEY PROFIT"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+2%", "+0Hz"
BPM = 96

BUN, BUN_HI, PATTY, CHEESE, LETTUCE = "#E2A04E", "#F2C27E", "#6B3A22", "#F6C531", "#4CAF50"
GRASS, GRASS_DK = "#7CC36B", "#4E9A45"


# ================================================================== icons (100x100 box around 0,0)
def i_burger(c, col=None, **_kw):
    D._shadow_ellipse(c, 44, 96)
    D.rrect(c, -44, 22, 88, 18, 9, BUN)                                   # bottom bun
    D.rrect(c, -48, 8, 96, 16, 8, PATTY)                                  # patty
    p = skia.Path(); p.moveTo(-46, 6); p.lineTo(46, 6); p.lineTo(30, 16); p.lineTo(14, 8); p.lineTo(-4, 18)
    p.lineTo(-20, 8); p.lineTo(-36, 16); p.close()
    c.drawPath(p, D.paint(CHEESE))                                        # cheese
    p = skia.Path(); p.moveTo(-50, 2)
    for i in range(11):
        p.lineTo(-50 + i * 10, 8 if i % 2 else -2)
    p.lineTo(50, 2); p.lineTo(50, -2); p.lineTo(-50, -2); p.close()
    c.drawPath(p, D.paint(LETTUCE))                                       # lettuce
    p = skia.Path(); p.moveTo(-46, 0); p.quadTo(-46, -44, 0, -44); p.quadTo(46, -44, 46, 0); p.close()
    c.drawPath(p, D.paint(BUN))                                           # top bun
    c.drawOval(skia.Rect.MakeXYWH(-30, -38, 30, 12), D.paint(BUN_HI, 0.7))
    for x, y, r in ((-22, -26, 0), (-6, -34, 20), (10, -28, -15), (24, -18, 10), (-30, -12, 30), (2, -16, 0)):
        c.save(); c.translate(x, y); c.rotate(r)
        c.drawOval(skia.Rect.MakeXYWH(-3.5, -1.8, 7, 3.6), D.paint("#FFF3D6"))
        c.restore()


def i_fries(c, col=None, **_kw):
    col = col or RED
    D._shadow_ellipse(c, 46, 70)
    for i, (x, h, r) in enumerate(((-24, 40, -12), (-14, 50, -6), (-4, 56, 0), (6, 52, 5), (16, 46, 10), (24, 38, 14),
                                   (-19, 34, -8), (1, 44, 2), (11, 40, 8))):
        c.save(); c.translate(x, 0); c.rotate(r)
        D.rrect(c, -4, -h, 8, h + 10, 2, "#F6C531" if i % 2 else "#F3B723")
        c.restore()
    p = skia.Path(); p.moveTo(-34, -6); p.lineTo(34, -6); p.lineTo(26, 44); p.lineTo(-26, 44); p.close()
    c.drawPath(p, D.paint(col))
    p2 = skia.Path(); p2.moveTo(-34, -6); p2.quadTo(0, 14, 34, -6); p2.lineTo(34, -6); p2.close()
    c.drawPath(p2, D.paint("#B8231E", 0.6))
    D.rrect(c, -10, 14, 20, 16, 4, GOLD)


def i_restaurant(c, col=None, **_kw):
    col = col or RED
    D._shadow_ellipse(c, 44, 112)
    D.rrect(c, -50, -12, 100, 56, 3, "#F4EEE2")                          # walls
    D.rrect(c, -50, -12, 100, 56, 3, INK, 1, 2.5)
    p = skia.Path(); p.moveTo(-56, -10); p.lineTo(-46, -30); p.lineTo(46, -30); p.lineTo(56, -10); p.close()
    c.drawPath(p, D.paint(col)); c.drawPath(p, D.paint(INK, 1, 2.5))      # roof
    for x in range(-40, 44, 16):
        D.rrect(c, x, -12, 8, 6, 0, WHITE, 0.55)                          # awning stripes
    D.rrect(c, -42, 2, 30, 24, 2, "#BFD8F2"); D.rrect(c, -42, 2, 30, 24, 2, INK, 1, 2)
    D.rrect(c, 12, 2, 30, 24, 2, "#BFD8F2"); D.rrect(c, 12, 2, 30, 24, 2, INK, 1, 2)
    D.rrect(c, -8, 10, 16, 34, 2, "#8A5A3A"); D.rrect(c, -8, 10, 16, 34, 2, INK, 1, 2)
    D.rrect(c, -30, -48, 60, 16, 4, GOLD); D.rrect(c, -30, -48, 60, 16, 4, INK, 1, 2)
    D.text(c, "BURGERS", 0, -40, "black", 9, INK, track=1)
    D.line(c, 0, -32, 0, -30, INK, 3)


def i_land(c, col=None, label=None, flag=True, **_kw):
    col = col or GRASS
    D._shadow_ellipse(c, 40, 110, 0.12)
    p = skia.Path(); p.moveTo(-50, 14); p.lineTo(-20, -14); p.lineTo(50, -14); p.lineTo(20, 14); p.close()
    side = skia.Path(); side.moveTo(-50, 14); side.lineTo(20, 14); side.lineTo(20, 26); side.lineTo(-50, 26); side.close()
    side2 = skia.Path(); side2.moveTo(20, 14); side2.lineTo(50, -14); side2.lineTo(50, -2); side2.lineTo(20, 26); side2.close()
    c.drawPath(side, D.paint("#8C6A3E")); c.drawPath(side2, D.paint("#6E5230"))
    c.drawPath(p, D.paint(col))
    pp = D.paint(WHITE, 0.9, 2.2); pp.setPathEffect(skia.DashPathEffect.Make([6, 5], 0))
    c.drawPath(p, pp)
    if flag:
        D.line(c, 14, -2, 14, -44, INK, 3)                                # stake
        f = skia.Path(); f.moveTo(14, -44); f.lineTo(40, -36); f.lineTo(14, -28); f.close()
        c.drawPath(f, D.paint(RED))
        D.text(c, label or "$", 24, -36, "black", 10, WHITE)


def i_lease(c, col=None, **_kw):
    D._shadow_ellipse(c, 48, 80)
    c.save(); c.rotate(-5)
    D.rrect(c, -36, -46, 72, 92, 4, WHITE); D.rrect(c, -36, -46, 72, 92, 4, INK, 1, 2.5)
    D.text(c, "LEASE", 0, -32, "black", 13, INK, track=2)
    D.line(c, -24, -22, 24, -22, RED, 2.5)
    for i, y in enumerate(range(-12, 22, 8)):
        D.line(c, -26, y, 26 - (i * 9) % 20, y, "#9AA3B5", 2)
    p = skia.Path(); p.moveTo(-24, 34); p.cubicTo(-16, 24, -10, 42, -2, 32); p.cubicTo(4, 26, 8, 38, 14, 32)
    c.drawPath(p, D.paint(BLUE, 1, 2))
    D.circle(c, 22, 32, 9, RED); D.circle(c, 22, 32, 5, "#9E1F18")
    c.restore()


def i_key(c, col=None, **_kw):
    col = col or GOLD
    D._shadow_ellipse(c, 40, 80)
    c.save(); c.rotate(-30)
    D.circle(c, -26, 0, 20, col); D.circle(c, -26, 0, 20, "#9B6A0E", 1, 2.5); D.circle(c, -26, 0, 8, D.PAPER)
    D.rrect(c, -8, -5, 56, 10, 3, col); D.rrect(c, -8, -5, 56, 10, 3, "#9B6A0E", 1, 2)
    D.rrect(c, 32, 4, 7, 12, 1, col); D.rrect(c, 42, 4, 7, 16, 1, col)
    c.restore()


def i_shake(c, col=None, **_kw):
    col = col or "#F48FB1"
    D._shadow_ellipse(c, 46, 60)
    D.line(c, 6, -30, 18, -52, RED, 5)                                    # straw
    p = skia.Path(); p.moveTo(-24, -22); p.lineTo(24, -22); p.lineTo(16, 44); p.lineTo(-16, 44); p.close()
    c.drawPath(p, D.paint(WHITE)); c.drawPath(p, D.paint(INK, 1, 2.5))
    D.rrect(c, -20, 2, 40, 12, 0, col, 0.9)
    c.drawOval(skia.Rect.MakeXYWH(-26, -36, 52, 22), D.paint(col))
    D.circle(c, 0, -38, 6, RED)


def i_hq(c, col=None, **_kw):
    col = col or BLUE
    D._shadow_ellipse(c, 46, 90)
    D.rrect(c, -30, -46, 60, 90, 3, "#E9E5DC"); D.rrect(c, -30, -46, 60, 90, 3, INK, 1, 2.5)
    for r in range(6):
        for q in range(3):
            D.rrect(c, -22 + q * 16, -38 + r * 12, 10, 7, 1, col, 0.8)
    D.rrect(c, -8, 30, 16, 14, 1, INK)


def i_lot(c, col=None, sold=False, **_kw):
    """A restaurant standing on its plot of land."""
    c.save(); c.translate(0, 18); c.scale(1.0, 1.0)
    i_land(c, flag=False)
    c.restore()
    c.save(); c.translate(-6, -8); c.scale(0.58, 0.58)
    i_restaurant(c)
    c.restore()


D.ICONS.update({"burger": i_burger, "fries": i_fries, "restaurant": i_restaurant, "land": i_land, "lease": i_lease,
                "key": i_key, "shake": i_shake, "hq": i_hq, "lot": i_lot})


# ================================================================== extra scene kinds
def landlord(c, S):
    """A restaurant on its land; labels point at the building and at the ground under it."""
    p = S.p
    x, y, s = 700, 560, 720
    ki = S.k(0.0, 0.55, D.back, "pop")
    if S.dark:
        g = skia.GradientShader.MakeRadial(skia.Point(x, y), 520, [D.C("#2350A8", 0.55 * ki), D.C("#0B1020", 0.0)])
        c.drawRect(skia.Rect.MakeWH(D.W, D.H), skia.Paint(Shader=g))
    c.save(); pop_scale(c, x, y, ki)
    D.icon(c, "lot", x, y, s, a=D.clamp(ki * 2))
    c.restore()
    for key, (ax, ay), ty in (("top", (x - 40, y - 90), 330), ("bottom", (x - 60, y + 230), 770)):
        d = p.get(key)
        if not d:
            continue
        t0 = S.at(d["at"])
        k = S.k(t0, 0.5, D.ease_out, "swipe")
        if k <= 0:
            continue
        D.arrow(c, 1150, ty, ax + 200, ay, k, d.get("col", WHITE if S.dark else INK), 7, head=26, curve=0.15)
        a = D.clamp((S.t - t0 - 0.2) / 0.3)
        D.text(c, d["title"], 1180, ty - 50, "black", 40, fg(S), a, "l", track=3)
        kp = S.k(S.at(d.get("pill_at", d["at"])) + 0.3, 0.45, D.back, "ding")
        if kp > 0:
            c.save(); pop_scale(c, 1180, ty + 30, kp)
            D.pill(c, 1180, ty + 30, d["pill"], "anton", 54, d.get("col", RED), WHITE, D.clamp(kp * 2), pad=30, track=1, align="l")
            c.restore()
    if p.get("top_line"):
        kk = S.k(S.at(p.get("top_line_at", 0.0)), 0.45, D.ease_out, "whoosh")
        D.text(c, p["top_line"], D.W / 2, 140, "anton", 70, fg(S), kk, track=2)


def reveal2(c, S):
    """Like 'reveal' (episode 1), with any icon rising out of the dark."""
    p = S.p
    t = S.t
    t0 = S.at(p.get("at", 0.0))
    k = S.k(t0, 1.0, D.ease_out, "riser")
    if k > 0:
        g = skia.GradientShader.MakeRadial(skia.Point(D.W / 2, 560), 540, [skia.Color4f(0.12, 0.37, 0.75, 0.55 * k),
                                                                           skia.Color4f(0, 0, 0, 0)])
        c.drawRect(skia.Rect.MakeWH(D.W, D.H), skia.Paint(Shader=g))
        c.save(); c.translate(D.W / 2, D.mix(900, 560, k)); c.rotate(math.sin(t * 1.3) * 1.5)
        D.icon(c, p.get("icon", "lot"), 0, 0, p.get("size", 640), a=k)
        c.restore()
        for i in range(14):
            ang = i / 14 * math.tau + t * 0.3
            r = 400 + 30 * math.sin(t * 2 + i)
            D.circle(c, D.W / 2 + math.cos(ang) * r, 560 + math.sin(ang) * r * 0.55, 3 + 2 * math.sin(i), GOLD, 0.5 * k)
    for key, y in (("line1", 150), ("line2", 950)):
        if p.get(key):
            kk = S.k(S.at(p.get(key + "_at", 0.0)), 0.45, D.ease_out, "whoosh")
            D.highlight_text(c, p[key], D.W / 2, y, "anton", 76, WHITE, p.get(key + "_hl", {}), a=kk, track=3)


TEMPLATES.update({"landlord": landlord, "reveal2": reveal2})


# ================================================================== the story
SCENES = [
    # ------------------------------------------------------------ hook
    dict(kind="counter", dark=True, value=10.4, dec=1, prefix="$", suffix=" BILLION", label="COLLECTED IN RENT",
         sub="from franchisees, McDonald's fiscal year 2025", icon="lease", col=GREEN, at=0.3, count=2.2,
         lines=["In 2025, McDonald's collected about ten point four billion dollars.",
                "Not from selling burgers. From rent."]),
    dict(kind="vbars", dark=True, title="McDONALD'S, 2025", max=11, rows=[
        dict(label="RENT", v=10.4, show="$10.4B", col=GREEN, at="rent", sub="paid by franchisees"),
        dict(label="FOOD SALES", v=9.7, show="$9.7B", col=RED, at="nine",
             sub="in restaurants McDonald's runs itself")],
         lines=["That rent is more than every burger, fry and shake sold in all of McDonald's own restaurants put together.",
                "Those sold about nine point seven billion."]),
    dict(kind="landlord", dark=True,
         top=dict(title="THE RESTAURANT", pill="RUN BY A FRANCHISEE", at="independent", col=BLUE),
         bottom=dict(title="THE LAND & BUILDING", pill="OFTEN OWNED BY McDONALD'S", at="land", col=RED),
         lines=["Here's the secret. Almost every McDonald's is run by an independent owner, called a franchisee.",
                "But very often, the land and the building belong to McDonald's.",
                "And every month, the franchisee pays the rent."]),
    dict(kind="reveal2", dark=True, icon="lot", line1="NOT A BURGER COMPANY", line1_at=0.2, at="company",
         line2="A LANDLORD", line2_at="landlord", line2_hl={"landlord": RED},
         lines=["So McDonald's isn't really a burger company.",
                "It's a landlord. And the burger is how the rent gets paid.",
                "One man worked this out in the 1950s, and it turned a struggling company into a giant."]),
    dict(kind="title", kicker="HOW THEY PROFIT  ·  EPISODE 2", heads=["HOW McDONALD'S", "REALLY MAKES MONEY"],
         hl={"money": RED}, icon="burger", hold=0.9,
         lines=["This is how McDonald's really makes money."]),

    # ------------------------------------------------------------ part 1
    dict(kind="chapter", num=1, title="THE BURGER ILLUSION", chapter_name="The burger illusion", hold=0.5,
         lines=["Part one. The burger illusion."]),
    dict(kind="counter", value=45356, label="McDONALD'S RESTAURANTS", sub="worldwide, end of 2025",
         icon="restaurant", col=RED, at=0.5, count=2.0,
         lines=["At the end of 2025, there were more than forty-five thousand McDonald's restaurants around the world."]),
    dict(kind="people", col=RED, states=[
        dict(at="ninety-five", pct=95, show="95%", label="FRANCHISED", sub="run by independent owners, end of 2025",
             big="McDONALD'S RUNS ~2,000", big_at="thousand")],
         lines=["And about ninety-five percent of them are franchised.",
                "McDonald's itself runs only about two thousand."]),
    dict(kind="counter", value=139, prefix="$", suffix=" BILLION", label="SPENT AT McDONALD'S RESTAURANTS",
         sub="global systemwide sales, 2025", icon="cart", col=BLUE, at=0.5, count=2.0,
         lines=["In 2025, customers spent more than one hundred and thirty-nine billion dollars at McDonald's restaurants."]),
    dict(kind="hbars", title="WHERE THAT MONEY GOES", rows=[
        dict(label="SPENT AT THE RESTAURANTS", v=139, show="$139B", col=BLUE, at=0.2),
        dict(label="McDONALD'S OWN REVENUE", v=26.9, show="$26.9B", col=GREEN, at="twenty-six")],
         note="LESS THAN 20 CENTS OF EVERY $1", note_at="Less",
         lines=["But most of that money stays with the franchisees.",
                "McDonald's own revenue was about twenty-six point nine billion.",
                "Less than twenty cents of every dollar."]),
    dict(kind="share", title="McDONALD'S REVENUE  ·  2025", rows=[
        dict(title="TOTAL REVENUE", total="$26.9B", at="Now", segs=[
            dict(label="FOOD SOLD IN ITS OWN RESTAURANTS", frac=0.36, col=BLUE, show="$9.7B", at="third"),
            dict(label="PAID BY FRANCHISEES", frac=0.615, col=GREEN, show="$16.5B", at="sixty"),
            dict(label="OTHER", frac=0.025, col=MUTED, show="2%", at="sixty")])],
         note="OVER 60% COMES FROM FRANCHISEES", note_at=("franchisees", 0, 0.3), note_hl={"franchisees": GREEN},
         lines=["Now look at where McDonald's revenue comes from.",
                "A bit more than a third is food sold in its own restaurants.",
                "But more than sixty percent, about sixteen and a half billion dollars, is money paid by franchisees."]),
    dict(kind="hbars", title="RESTAURANT MARGINS  ·  2025", rows=[
        dict(label="ITS OWN RESTAURANTS", v=1.4, show="$1.4B", col=BLUE, at="one"),
        dict(label="FRANCHISED RESTAURANTS", v=13.9, show="$13.9B", col=GREEN, at="fourteen")],
         note="ABOUT 90% FROM FRANCHISEES", note_at=("fourteen", 0, 1.0),
         lines=["And when you look at the profit from the restaurants, the gap gets huge.",
                "Its own restaurants made about one point four billion in margins.",
                "The franchised ones made almost fourteen billion."]),
    dict(kind="statement", icon="bubble", kw=dict(word="???"), icon_at=0.1,
         heads=[dict(text="SO WHAT ARE", at="what"),
                dict(text="FRANCHISEES PAYING FOR?", at="paying", hl={"paying": RED})],
         lines=["So what exactly are franchisees paying for?", "To understand that, we have to go back to 1954."]),

    # ------------------------------------------------------------ part 2
    dict(kind="chapter", num=2, title="KROC'S 1.4% PROBLEM", chapter_name="Kroc's 1.4% problem", hold=0.5,
         lines=["Part two. Ray Kroc's one point four percent problem."]),
    dict(kind="flow", nodes=[
        dict(icon="shake", label="RAY KROC", sub="milkshake-mixer salesman", at=0.3, x=560, y=520),
        dict(icon="restaurant", label="DICK & MAC McDONALD", sub="San Bernardino, California", at="brothers", x=1360, y=520)],
         edges=[dict(a=0, b=1, label="1954", at="visited", col=RED, pad=190)],
         footer="WHY DID ONE STAND NEED 8 MIXERS?", footer_at="eight", footer_hl={"8": RED},
         lines=["In 1954, a milkshake-mixer salesman named Ray Kroc visited a busy burger stand in San Bernardino, California.",
                "It was run by two brothers, Dick and Mac McDonald.",
                "He wanted to know why one small restaurant had bought eight of his mixers."]),
    dict(kind="tag", item="burger", price="15¢", at="fifteen", stamp="DES PLAINES · 1955", stamp_at="1955",
         top="BUILT FOR SPEED", top_at="speed",
         lines=["Their kitchen was built for speed, and a hamburger cost fifteen cents.",
                "Kroc saw something huge. He became their franchising agent, and opened his first McDonald's in Des Plaines, Illinois, in 1955."]),
    dict(kind="math", title="KROC'S DEAL", rows=[
        dict(left="ONE-TIME FEE PER RESTAURANT", right="$950", col=INK, at="fee"),
        dict(left="CUT OF EACH RESTAURANT'S SALES", right="1.9%", col=GREEN, at="one"),
        dict(left="PASSED ON TO THE BROTHERS", right="0.5%", col=RED, at="half", op="-")],
         result=dict(text="KROC KEPT JUST 1.4% OF SALES", at="left", col=RED),
         lines=["But the deal was tiny. Each new franchise paid a one-time fee of nine hundred and fifty dollars.",
                "Then it paid one point nine percent of its sales.",
                "And half a percent of that went to the McDonald brothers.",
                "That left Kroc with just one point four percent."]),
    dict(kind="statement", heads=[dict(text="1.4% HAD TO COVER THE COSTS", at=0.3, size=100, hl={"14%": RED}),
                                  dict(text="MORE RESTAURANTS", at="growing"),
                                  dict(text="ALMOST NO PROFIT", at="barely", hl={"profit": RED})],
         lines=["Out of that, Kroc's company had to pay for its staff, its travel and its support for the restaurants.",
                "So McDonald's kept growing, but Kroc's company was barely making money."]),

    # ------------------------------------------------------------ part 3
    dict(kind="chapter", num=3, title="THE REAL ESTATE IDEA", chapter_name="The real estate idea", hold=0.5,
         lines=["Part three. The real estate idea."]),
    dict(kind="statement", icon="person", icon_at=0.1, kw=dict(col=BLUE),
         heads=[dict(text="HARRY SONNEBORN", at="Harry"),
                dict(text="A DIFFERENT IDEA", at="different", hl={"different": RED})],
         lines=["Then Kroc met a finance man named Harry Sonneborn.", "And Sonneborn had a very different idea."]),
    dict(kind="flow", nodes=[
        dict(icon="land", label="THE LAND", at="land"),
        dict(icon="hq", label="McDONALD'S", at=0.2),
        dict(icon="person", label="THE FRANCHISEE", at="franchisee", kw=dict(col=BLUE))],
         edges=[dict(a=0, b=1, label="BUY OR LEASE", at="buy", col=INK, pad=170),
                dict(a=1, b=2, label="RENT IT OUT", at="rent", col=GREEN, pad=170, dots=True)],
         footer="CHARGE MORE THAN YOU PAY", footer_at="more", footer_hl={"more": GREEN},
         lines=["McDonald's would buy or lease the land where a new restaurant would stand.",
                "Then it would rent that site to the franchisee, for more than it paid."]),
    dict(kind="statement", icon="lease", icon_at=0.1,
         heads=[dict(text="FRANCHISE REALTY", at="Franchise"),
                dict(text="CORPORATION  ·  1956", at="Corporation", hl={"1956": RED})],
         lines=["In 1956, this became its own company: the Franchise Realty Corporation."]),
    dict(kind="checklist", icon="lot", title="WHY IT WORKED", items=[
        dict(text="STEADY RENT CHECKS", at="steady"),
        dict(text="MORE CONTROL", at="control"),
        dict(text="LAND THAT GAINS VALUE", at="value")],
         lines=["Suddenly, McDonald's had steady rent checks coming in.",
                "It had more control, because it was now both the brand and the landlord.",
                "And it was slowly piling up land that could grow in value."]),
    dict(kind="quote", dark=True, size=66,
         text="We are not technically in the food business. We are in the real estate business.",
         who="HARRY SONNEBORN", who_sub="McDonald's first president  ·  as he is commonly quoted", at="technically", who_at="estate",
         lines=["Sonneborn is quoted as saying:",
                "We are not technically in the food business. We are in the real estate business."]),
    dict(kind="quote", dark=True, size=62,
         text="The only reason we sell fifteen-cent hamburgers is because they are the greatest producer of revenue "
              "from which our tenants can pay us our rent.",
         who="HARRY SONNEBORN", who_sub="as he is commonly quoted", at=0.2, who_at="tenants",
         lines=["The only reason we sell fifteen-cent hamburgers is because they are the greatest producer of revenue from which our tenants can pay us our rent."]),
    dict(kind="timeline", title="FROM STRUGGLE TO TAKEOVER", points=[
        dict(label="KROC VISITS", v="1954", at=0.3, col=MUTED, up=True),
        dict(label="DES PLAINES", v="1955", at=0.8, col=MUTED, up=False),
        dict(label="FRANCHISE REALTY", v="1956", at="fast", col=BLUE, up=True),
        dict(label="BROTHERS BOUGHT OUT", v="1961", at="1961", col=RED, up=False)],
         note="$2.7 MILLION BUYOUT", note_at="seven",
         lines=["The rent money helped the company grow fast.",
                "By 1961, Kroc could buy out the McDonald brothers completely, for two point seven million dollars."]),

    # ------------------------------------------------------------ part 4
    dict(kind="chapter", num=4, title="THE RENT MACHINE", chapter_name="The rent machine", hold=0.5,
         lines=["Part four. The rent machine."]),
    dict(kind="badges", title="OWNED BY McDONALD'S", title_at=0.2,
         items=[dict(v="56%", label="OF THE LAND", sub="restaurants in its main markets", col=GREEN, at="fifty-six"),
                dict(v="80%", label="OF THE BUILDINGS", sub="end of 2025 (10-K)", col=BLUE, at="eighty")],
         lines=["That model is still running today.",
                "At the end of 2025, McDonald's owned about fifty-six percent of the land, and about eighty percent of the buildings, under the restaurants in its main markets.",
                "For many of the rest, it signs long-term leases, and then rents them out."]),
    dict(kind="icons_row", title="WHAT A FRANCHISEE PAYS McDONALD'S", items=[
        dict(icon="land", label="RENT", sub="% of sales, with a minimum", at="Rent"),
        dict(icon="dollar", label="ROYALTY", sub="% of sales", at="royalty"),
        dict(icon="key", label="INITIAL FEE", sub="when a restaurant opens", at="initial")],
         lines=["So what does a franchisee actually pay?",
                "Rent, usually a percentage of sales, with a minimum.",
                "A royalty, also a percentage of sales.",
                "And an initial fee when a restaurant opens."]),
    dict(kind="math", title="AN EXAMPLE US RESTAURANT", rows=[
        dict(left="SALES IN A YEAR (EXAMPLE)", right="$4,000,000", col=INK, at="four"),
        dict(left="ROYALTY  ·  5%", right="$200,000", col=BLUE, at="royalty", op="x"),
        dict(left="RENT  ·  IF ABOUT 10%", right="$400,000", col=GREEN, at="Rent", op="+")],
         result=dict(text="ABOUT $600,000 A YEAR TO McDONALD'S", at="six"),
         lines=["Let's make it simple. Imagine a US restaurant with four million dollars in sales a year.",
                "New US restaurants pay a five percent royalty. That's two hundred thousand dollars.",
                "Rent depends on the location, but if it's around ten percent, that's another four hundred thousand.",
                "So about six hundred thousand dollars a year goes to McDonald's, before the franchisee pays for food, staff, or anything else."]),
    dict(kind="share", title="WHAT FRANCHISEES PAID McDONALD'S  ·  2025", rows=[
        dict(title="FRANCHISED REVENUE", total="$16.5B", at="franchisees", segs=[
            dict(label="RENT", frac=0.631, col=GREEN, show="$10.4B", at="ten"),
            dict(label="ROYALTIES", frac=0.364, col=BLUE, show="$6.0B", at="six"),
            dict(label="INITIAL FEES", frac=0.005, col=MUTED, show="$88M", at="eighty-eight")])],
         note="RENT IS THE BIGGEST SLICE", note_at=("fees", 0, 0.6), note_hl={"rent": GREEN},
         lines=["Add that up across the whole system, and here's what McDonald's got from franchisees in 2025.",
                "About ten point four billion dollars in rent.",
                "About six billion in royalties.",
                "And only eighty-eight million in initial fees."]),
    dict(kind="statement", heads=[dict(text="THE BIGGEST CHECK", at="biggest"),
                                  dict(text="IS THE RENT CHECK", at=("rent", 0), hl={"rent": GREEN})],
         lines=["So the biggest check a franchisee sends to McDonald's isn't for the brand, or the recipes.",
                "It's the rent check."]),

    # ------------------------------------------------------------ part 5
    dict(kind="chapter", num=5, title="THE HIDDEN EMPIRE", chapter_name="The hidden empire", hold=0.5,
         lines=["Part five. The hidden empire."]),
    dict(kind="counter", value=28.2, dec=1, prefix="$", suffix=" BILLION", label="PROPERTY & EQUIPMENT",
         sub="net, on McDonald's books, end of 2025", icon="hq", col=BLUE, at=1.0, count=2.5,
         lines=["All of this sits on McDonald's balance sheet.",
                "At the end of 2025, its property and equipment was valued at about twenty-eight point two billion dollars, after depreciation."]),
    dict(kind="hbars", title="PROPERTY USED BY FRANCHISEES  ·  END OF 2025", rows=[
        dict(label="BUILDINGS, EQUIPMENT & MORE", v=15.7, show="$15.7B", col=BLUE, at="twenty-two"),
        dict(label="LAND", v=7.1, show="$7.1B", col=GREEN, at="seven")],
         note="$22.8B IN TOTAL (NET)", note_at=("land", 0, 0.8), note_col=INK,
         lines=["About twenty-two point eight billion of that is property used by franchise restaurants.",
                "Including about seven point one billion dollars of land."]),
    dict(kind="statement", icon="land", icon_at=0.1,
         heads=[dict(text="LAND STAYS ON THE BOOKS", at="land"),
                dict(text="AT WHAT IT COST", at="paid", hl={"cost": RED}),
                dict(text="SOMETIMES DECADES AGO", at="decades", size=80, col=MUTED)],
         lines=["But here's the thing. In accounting, land stays on the books at what the company paid for it.",
                "It's never depreciated, even if it was bought decades ago.",
                "So what all those street corners could sell for today may be far more than the books show."]),
    dict(kind="cycle", nodes=[dict(label="MORE RESTAURANTS", at="restaurants", col=RED),
                              dict(label="MORE RENT", at="rent", col=GREEN),
                              dict(label="MORE LOCATIONS", at="locations", col=BLUE)],
         close_at="again", spin_at="again", center="THE RENT LOOP", center_icon="land", center_at=0.2,
         lines=["And it feeds itself.", "More restaurants bring in more rent.",
                "More rent helps pay for more locations.", "And more locations mean more restaurants. Then it starts again."]),

    # ------------------------------------------------------------ part 6
    dict(kind="chapter", num=6, title="WHY IT'S SO STABLE", chapter_name="Why it's so stable", hold=0.5,
         lines=["Part six. Why it's so stable."]),
    dict(kind="vbars", title="KEPT FROM EACH $1  ·  RESTAURANT MARGINS 2025", max=100, rows=[
        dict(label="FRANCHISING", v=84, show="$0.84", col=GREEN, at="eighty-four", sub="rent, royalties & fees"),
        dict(label="SELLING FOOD", v=15, show="$0.15", col=BLUE, at="fifteen", sub="its own restaurants")],
         lines=["First, the margins.",
                "From every dollar of franchise money, McDonald's kept about eighty-four cents as restaurant margin in 2025.",
                "From every dollar of food sold in its own restaurants, it kept about fifteen cents."]),
    dict(kind="checklist", icon="restaurant", title="PAID BY THE FRANCHISEE", items=[
        dict(text="THE FOOD", at="food"), dict(text="THE STAFF", at="staff"),
        dict(text="THE ENERGY BILLS", at="energy"), dict(text="MUCH OF THE EQUIPMENT", at="equipment")],
         lines=["Second, the costs.",
                "In a franchised restaurant, the franchisee pays for the food, the staff, the energy bills, and much of the equipment.",
                "McDonald's mostly collects."]),
    dict(kind="flow", nodes=[dict(text="PRICES UP", at="prices", col=RED, x=330),
                             dict(text="SALES UP", at=("sales", 0, 0.3), col=BLUE, x=930),
                             dict(icon="dollar", label="RENT & ROYALTY UP", at="royalties", col=GREEN, x=1540)],
         edges=[dict(a=0, b=1, at=("sales", 0, 0.3)), dict(a=1, b=2, at="royalties", col=GREEN)],
         footer="IT GROWS WITH THE MENU PRICES", footer_at="automatically", footer_hl={"grows": GREEN},
         lines=["Third, rising prices can work in its favor.",
                "When menu prices go up, restaurant sales go up.",
                "And because rent and royalties are a percentage of sales, McDonald's share goes up automatically."]),
    dict(kind="math", title="FOURTH: A SAFETY NET", rows=[
        dict(left="MINIMUM RENT PAYMENTS", right="BUILT IN", col=GREEN, at="minimum"),
        dict(left="TYPICAL FRANCHISE TERM", right="20 YEARS", col=BLUE, at="twenty")],
         result=dict(text="MONEY EVEN IN BAD YEARS", at="bad"),
         lines=["Fourth, a safety net.",
                "Leases come with minimum rent payments, and a franchise usually runs for twenty years.",
                "So money keeps coming in, even in bad years."]),
    dict(kind="hbars", title="McDONALD'S IN 2025", rows=[
        dict(label="REVENUE", v=26.9, show="$26.9B", col=BLUE, at="twenty-six"),
        dict(label="OPERATING PROFIT", v=12.4, show="$12.4B", col=GREEN, at="twelve")],
         note="ABOUT 46 CENTS PER $1", note_at="forty-six",
         lines=["Put it all together, and in 2025 McDonald's turned twenty-six point nine billion dollars of revenue into twelve point four billion of operating profit.",
                "That's about forty-six cents of every dollar."]),
    dict(kind="statement", heads=[dict(text="NOT A NORMAL RESTAURANT", at=0.2, size=80, col=MUTED),
                                  dict(text="A REAL ESTATE COMPANY", at="real", hl={"real": GREEN, "estate": GREEN}),
                                  dict(text="WITH A KITCHEN", at="kitchen")],
         lines=["That's not what a normal restaurant business looks like.",
                "It's what a real estate company with a kitchen looks like."]),

    # ------------------------------------------------------------ part 7
    dict(kind="chapter", num=7, title="THE CATCH", chapter_name="The catch", hold=0.5,
         lines=["Part seven. The catch."]),
    dict(kind="statement", heads=[dict(text="McDONALD'S GETS PAID ON SALES", at="catch", size=100, hl={"sales": GREEN}),
                                  dict(text="FRANCHISEES LIVE ON PROFIT", at="keep", size=100, hl={"profit": RED})],
         lines=["Of course, there's a catch, and it lands on the franchisees.",
                "McDonald's gets paid on sales. Franchisees only keep what's left after all their costs."]),
    dict(kind="math", title="WHAT IT TAKES TO GET IN (US)", rows=[
        dict(left="INITIAL FRANCHISE FEE", right="$45,000", col=INK, at="forty-five"),
        dict(left="OWN MONEY, NOT BORROWED", right="$500K+", col=RED, at="five")],
         result=dict(text="THE RISK SITS WITH THE OWNER", at="risk", col=RED),
         lines=["And getting in isn't cheap.",
                "In the US, the initial franchise fee is forty-five thousand dollars, and McDonald's typically asks new owners to have at least five hundred thousand dollars of their own money, not borrowed.",
                "If the restaurant struggles, most of that risk sits with the owner."]),
    dict(kind="timeline", title="US ROYALTY FOR NEW RESTAURANTS", points=[
        dict(label="BEFORE 2024", v="4%", at="four", col=MUTED, up=True, x=620),
        dict(label="FROM JANUARY 2024", v="5%", at="five", col=RED, up=True, x=1300)],
         note="FIRST RAISE IN NEARLY 30 YEARS", note_at="thirty",
         lines=["And sometimes the rules change.",
                "In 2024, McDonald's raised the royalty for new US restaurants from four to five percent, its first increase in nearly thirty years.",
                "A group of franchise owners said it would cut their returns."]),
    dict(kind="compare", title="WHO WOULD YOU RATHER BE?", title_at=0.1,
         left=dict(icon="restaurant", title="THE FRANCHISEE", sub="runs it, staffs it, takes the risk", at="franchisee",
                   verdict="TAKES THE RISK", col=RED, verdict_at="risk"),
         right=dict(icon="land", title="THE LANDLORD", sub="owns the corner", at="landlord",
                    verdict="GETS PAID MONTHLY", col=GREEN, verdict_at="month"),
         mid="VS", mid_at="landlord",
         lines=["So think about the two sides.",
                "The franchisee runs the restaurant, hires the staff, and takes the risk.",
                "The landlord owns the corner, and gets paid every single month."]),

    # ------------------------------------------------------------ ending
    dict(kind="reveal2", dark=True, icon="lot", line1="NOT THE BURGERS. NOT THE FRIES.", line1_at=0.3, at=0.6,
         line2="THE LAND IS THE BUSINESS", line2_at="land", line2_hl={"land": RED},
         lines=["So McDonald's isn't really a burger company.",
                "The burgers, the fries and the drive-thru are how the money comes in.",
                "But the real business is the land under your feet, and the rent that comes with it."]),
    dict(kind="statement", dark=True, icon="lot", icon_at=0.1, icon_size=300,
         heads=[dict(text="OWN THE RESTAURANT?", at="restaurant", hl={"restaurant": BLUE}),
                dict(text="OR THE LAND UNDER IT?", at="land", hl={"land": RED})],
         lines=["So here's my question for you.",
                "If you could, would you rather own a McDonald's restaurant, or the land under it? Tell me in the comments."]),
    dict(kind="endcard", heads=["HOW RYANAIR SELLS", "€10 FLIGHTS"], hl={"10": RED}, sub_at="Subscribe", hold=17.0,
         lines=["Next week: Ryanair. How can an airline sell a seat for ten euros, and still make money?",
                "Subscribe so you don't miss it."]),
]


def thumbnail(c):
    """1280x720: dark, 'IT'S A LANDLORD' huge, a restaurant on a glowing plot, burger crossed out, $10.4B rent pill."""
    w, h = 1280, 720
    c.clear(D.C("#0B1020"))
    g = skia.GradientShader.MakeRadial(skia.Point(930, 400), 560, [D.C("#2350A8", 0.9), D.C("#0B1020", 0.0)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=g))
    D.icon(c, "lot", 1020, 410, 470)
    D.text(c, "NOT A BURGER", 60, 130, "anton", 120, WHITE, align="l", shadow=10)
    D.text(c, "COMPANY", 60, 255, "anton", 120, WHITE, align="l", shadow=10)
    D.text(c, "IT'S A", 64, 400, "anton", 100, GOLD, align="l", shadow=10)
    D.text(c, "LANDLORD", 60, 540, "anton", 190, GOLD, align="l", shadow=10)
    D.rrect(c, 760, 600, 470, 96, 22, GREEN)
    D.text(c, "$10.4B RENT A YEAR", 995, 648, "anton", 62, WHITE)
    c.save(); c.translate(1150, 110); c.rotate(10)
    D.icon(c, "burger", 0, 0, 170)
    D.line(c, -80, -60, 80, 60, RED, 16); D.line(c, 80, -60, -80, 60, RED, 16)
    c.restore()


UPLOAD = {
    "title": "How McDonald's Collects $10.4 Billion in Rent Every Year",
    "description": (
        "McDonald's collected about $10.4 billion in rent from its franchisees in 2025 - more than all the food sold in "
        "its own restaurants. Here's how a 1950s real estate idea turned a burger chain into a landlord "
        "with more than 43,000 franchised restaurants paying it every month.\n\n"
        "{CHAPTERS}\n\n"
        "Numbers are from McDonald's fiscal year 2025 (ended December 31, 2025; 10-K filed February 2026) unless noted:\n"
        "- 45,356 McDonald's restaurants at year-end 2025, about 95% franchised (2,039 company-operated)\n"
        "- Total revenues $26.9 billion; sales by company-operated restaurants $9.7 billion; revenues from franchised "
        "restaurants $16.5 billion = rents $10.44 billion + royalties $6.02 billion + initial fees $88 million\n"
        "- Global systemwide sales over $139 billion\n"
        "- Restaurant margins: franchised $13.9 billion, company-operated $1.4 billion (franchised about 90%)\n"
        "- Operating income $12.4 billion; net income $8.6 billion\n"
        "- McDonald's owned about 56% of the land and 80% of the buildings for restaurants in its consolidated markets (Dec 31, 2025)\n"
        "- Net property and equipment $28.2 billion; property under franchise arrangements $22.8 billion net, including $7.1 billion of land\n"
        "- US royalty for new restaurants raised from 4% to 5% from January 1, 2024 (first raise in nearly 30 years)\n"
        "- The $4 million restaurant and ~10% rent are an illustration, not a McDonald's figure; real rent varies by site\n"
        "- History: Ray Kroc visited the McDonald brothers in 1954, opened in Des Plaines, Illinois in 1955 "
        "($950 fee + 1.9% of sales, 0.5% to the brothers); Harry Sonneborn's Franchise Realty Corporation, 1956; "
        "Kroc bought out the brothers for $2.7 million in 1961\n"
        "- The Sonneborn quote is given as it is commonly cited; no recording of it is known\n"
        "- US franchise facts: $45,000 initial fee and about $500,000 of non-borrowed personal resources (McDonald's "
        "franchising info as reported by Entrepreneur and Fox Business); franchise term usually 20 years\n\n"
        "Sources: McDonald's 2025 Form 10-K and Q4/full-year 2025 results (corporate.mcdonalds.com, sec.gov), "
        "McDonald's company history, CNBC / Nation's Restaurant News (2024 royalty change), Encyclopedia of Chicago, "
        "Entrepreneur, Fox Business.\n"
        "Not financial advice. Visuals are illustrations; McDonald's is not involved with this video.\n\n"
        "#mcdonalds #business #realestate #howtheymakemoney #money"
    ),
    "tags": ["mcdonalds", "how mcdonalds makes money", "mcdonalds real estate", "mcdonalds business model",
             "mcdonalds franchise", "ray kroc", "harry sonneborn", "franchise realty", "how they profit",
             "business explained", "real estate business", "franchise business model"],
    "pinned": "Would you rather own a McDonald's restaurant, or the land under it? 👇",
}
