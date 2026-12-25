"""Deep Field44 — Long-Form Episode 1: What If Earth Stopped Spinning? (Second by Second).

A 16:9 animated science documentary designed for high 30s retention, chapters, and
watch-hour compounding toward the 8,000-hour YPP target.
"""
import skia

import draw as D
from draw import BLUE, GOLD, GREEN, INK, MUTED, ORANGE, RED, WHITE

SLUG = "deep-field-001-what-if-earth-stopped-spinning"
TITLE = "What If Earth Stopped Spinning? (Second by Second)"
CHANNEL = "DEEP FIELD44"
VOICE, RATE, PITCH = "en-GB-RyanNeural", "+2%", "+0Hz"
BPM = 92
CONTAINS_SYNTHETIC_MEDIA = False

SCENES = [
    # ------------------------------------------------------------ cold open
    dict(
        kind="counter",
        dark=True,
        value=1670,
        suffix=" KM/H",
        label="HOW FAST YOU ARE MOVING RIGHT NOW",
        sub="at the equator — faster than a commercial airliner",
        col=GOLD,
        at=0.3,
        count=1.8,
        lines=[
            "Right now, even if you are sitting completely still, the ground beneath your feet is racing eastward at up to one thousand six hundred and seventy kilometers an hour.",
            "Now imagine someone hit a cosmic brake pedal and stopped Earth's spin in a single second.",
        ],
    ),
    dict(
        kind="statement",
        dark=True,
        heads=[
            dict(text="EARTH STOPS", at="stops", size=120),
            dict(text="EVERYTHING ELSE DOESN'T", at="everything", size=104, hl={"doesn't": RED}),
        ],
        lines=[
            "The rock stops. Everything not bolted to bedrock doesn't.",
            "Here is what happens to our planet — second by second, hour by hour, and year by year.",
        ],
    ),
    dict(
        kind="title",
        dark=True,
        kicker="DEEP FIELD44  ·  EPISODE 1",
        heads=["WHAT IF EARTH", "STOPPED SPINNING?"],
        hl={"stopped": RED},
        hold=0.8,
        lines=["What if Earth stopped spinning?"],
    ),

    # ------------------------------------------------------------ part 1
    dict(kind="chapter", dark=True, num=1, title="SECOND ONE: THE SUPERSONIC WIND", chapter_name="Second one: The supersonic wind", hold=0.5,
         lines=["Part one. Second one: the supersonic wind."]),
    dict(
        kind="hbars",
        dark=True,
        title="SPEED AT THE EQUATOR VS. A HURRICANE",
        rows=[
            dict(label="CATEGORY 5 HURRICANE", v=252, show="252 KM/H", col=BLUE, at="hurricane"),
            dict(label="EARTH'S SPIN AT EQUATOR", v=1670, show="1,670 KM/H", col=RED, at="equator"),
        ],
        note="OVER 6x FASTER THAN A CATEGORY 5 HURRICANE",
        note_at="six",
        lines=[
            "A Category five hurricane reaches two hundred and fifty-two kilometers an hour.",
            "At the equator, Earth's atmosphere is moving at one thousand six hundred and seventy kilometers an hour — more than six times faster.",
            "If the planet froze instantly, the air and oceans would keep moving eastward by inertia.",
        ],
    ),
    dict(
        kind="statement",
        dark=True,
        heads=[
            dict(text="SUPERSONIC SHOCKWAVES", at="supersonic", size=110, hl={"supersonic": RED}),
            dict(text="AROUND THE EQUATOR", at="equator", size=96),
        ],
        lines=[
            "Supersonic winds would sweep across equatorial cities in seconds, flattening buildings and kicking up colossal dust storms.",
            "Meanwhile, the closer you stand to the North or South Pole, the slower Earth's surface spins.",
        ],
    ),
    dict(
        kind="hbars",
        dark=True,
        title="HOW FAST YOU FLY BY LATITUDE",
        rows=[
            dict(label="EQUATOR (QUITO / NAIROBI)", v=1670, show="1,670 KM/H", col=RED, at="equator"),
            dict(label="MID-LATITUDE (NEW YORK / ROME)", v=1280, show="1,280 KM/H", col=ORANGE, at="mid"),
            dict(label="POLAR CIRCLE", v=660, show="660 KM/H", col=GOLD, at="polar"),
            dict(label="EXACT POLES", v=1, show="0 KM/H", col=GREEN, at="poles"),
        ],
        note="ONLY THE POLES AVOID THE INITIAL BLAST",
        note_at="poles",
        lines=[
            "At the equator, inertia flings everything at sixteen seventy kilometers an hour. In mid-latitudes like New York or Rome, it's still twelve eighty.",
            "Near the polar circle it drops to six sixty — and at the exact North and South Poles, rotational speed is zero.",
        ],
    ),

    # ------------------------------------------------------------ part 2
    dict(kind="chapter", dark=True, num=2, title="THE OCEANS REWRITE THE MAP", chapter_name="The oceans rewrite the map", hold=0.5,
         lines=["Part two. The oceans rewrite the map."]),
    dict(
        kind="counter",
        dark=True,
        value=21,
        suffix=" KM",
        label="EARTH'S EQUATORIAL BULGE",
        sub="centrifugal force pulls rock and water outward today",
        col=BLUE,
        at="twenty",
        count=1.6,
        lines=[
            "Earth isn't a perfect sphere. Spinning creates an outward bulge around the equator roughly twenty-one kilometers wider than at the poles.",
            "Right now, that spin holds billions of cubic kilometers of ocean water piled up around the middle of the planet.",
        ],
    ),
    dict(
        kind="compare",
        dark=True,
        title="EARTH'S NEW CONTINENTS",
        title_at=0.2,
        left=dict(title="NORTH & SOUTH POLES", sub="two giant polar oceans", at="poles", verdict="SUBMERGED", col=BLUE, verdict_at="submerged"),
        right=dict(title="THE EQUATOR", sub="one mega-continent ring", at="equator", verdict="DRY LAND", col=GOLD, verdict_at="mega"),
        mid="VS",
        mid_at="equator",
        lines=[
            "Without rotation, gravity pulls all that water toward the poles.",
            "Europe, Canada, Russia, and Antarctica are submerged beneath two enormous polar oceans.",
            "Around the equator, the seafloor rises out of the water, forming one unbroken mega-continent wrapping all the way around Earth.",
        ],
    ),

    # ------------------------------------------------------------ part 3
    dict(kind="chapter", dark=True, num=3, title="A DAY THAT LASTS ONE YEAR", chapter_name="A day that lasts one year", hold=0.5,
         lines=["Part three. A day that lasts one year."]),
    dict(
        kind="timeline",
        dark=True,
        title="ONE SINGLE DAY ON NON-SPINNING EARTH",
        points=[
            dict(label="SUNRISE", v="MONTH 1", at="sunrise", col=GOLD, up=True),
            dict(label="HIGH NOON", v="MONTH 3", at="three", col=RED, up=False),
            dict(label="SUNSET", v="MONTH 6", at="six", col=ORANGE, up=True),
            dict(label="FROZEN MIDNIGHT", v="MONTH 9", at="nine", col=BLUE, up=False),
        ],
        note="6 MONTHS OF SCORCHING DAY · 6 MONTHS OF FREEZING NIGHT",
        note_at="months",
        lines=[
            "Even if Earth stops spinning on its axis, it still orbits the Sun once every three hundred and sixty-five days.",
            "That means sunrise in month one, blazing noon in month three, sunset after six months, and deep frozen midnight by month nine.",
            "Every single place on Earth gets six straight months of scorching daylight followed by six straight months of freezing darkness.",
        ],
    ),
    dict(
        kind="compare",
        dark=True,
        title="THE TWO HALVES OF EARTH",
        title_at=0.2,
        left=dict(title="DAY SIDE", sub="six months of nonstop Sun", at="day", verdict="100°C DESERT", col=RED, verdict_at="desert"),
        right=dict(title="NIGHT SIDE", sub="six months of pitch dark", at="night", verdict="-100°C ICE", col=BLUE, verdict_at="ice"),
        mid="VS",
        mid_at="night",
        lines=[
            "The day side bakes into a relentless desert where lakes boil away and air rises violently.",
            "The night side plunges into deep ice — freezing rivers solid while fierce winds race from the hot side to the cold side.",
        ],
    ),

    # ------------------------------------------------------------ part 4
    dict(kind="chapter", dark=True, num=4, title="THE MAGNETIC SHIELD FADES", chapter_name="The magnetic shield fades", hold=0.5,
         lines=["Part four. The magnetic shield fades."]),
    dict(
        kind="statement",
        dark=True,
        heads=[
            dict(text="EARTH'S CORE IS A DYNAMO", at="core", size=104),
            dict(text="SPIN POWERS THE SHIELD", at="shield", size=104, hl={"shield": BLUE}),
        ],
        lines=[
            "Deep underground, Earth's liquid iron outer core churns partly because our planet spins.",
            "That churning dynamo generates Earth's magnetic field — the invisible shield that deflects deadly solar wind and cosmic radiation.",
            "Without rotation, that shield weakens dramatically, exposing the surface to intense radiation and slowly stripping away our upper atmosphere.",
        ],
    ),

    # ------------------------------------------------------------ part 5
    dict(kind="chapter", dark=True, num=5, title="COULD HUMANS SURVIVE?", chapter_name="Could humans survive?", hold=0.5,
         lines=["Part five. Could humans survive?"]),
    dict(
        kind="checklist",
        dark=True,
        title="HOW HUMANITY COULD HANG ON",
        items=[
            dict(text="LIVE IN THE TWILIGHT ZONE (MOVING RING)", at="twilight"),
            dict(text="MIGRATE EASTWARD EVERY FEW WEEKS", at="migrate"),
            dict(text="BUILD UNDERGROUND RADIATION SHELTERS", at="underground"),
        ],
        lines=[
            "Surprisingly, life might not go completely extinct.",
            "Between the scorching day side and the frozen night side sits a narrow twilight zone with survivable temperatures.",
            "To stay inside it, nomadic cities would have to migrate slowly eastward across the mega-continent all year long, sheltering underground from radiation.",
        ],
    ),
    dict(
        kind="statement",
        dark=True,
        heads=[
            dict(text="THE GOOD NEWS?", at="good", size=110, hl={"good": GREEN}),
            dict(text="EARTH WON'T STOP", at="nothing", size=120),
        ],
        lines=[
            "The good news is nothing in our solar system can suddenly stop Earth's spin.",
            "The Moon's gravity is slowing us down by only about two milliseconds every century — meaning it would take billions of years to even notice.",
        ],
    ),
    dict(
        kind="endcard",
        dark=True,
        heads=["SUBSCRIBE FOR MORE", "EXTREME WHAT-IFS"],
        hl={"extreme": GOLD},
        sub_at="Subscribe",
        hold=10.0,
        lines=[
            "Would you rather live on the scorching day side, the frozen night side, or keep moving in the twilight zone? Tell me in the comments.",
            "Subscribe to Deep Field44 for more extreme physics every week.",
        ],
    ),
]


def thumbnail(c):
    """1280x720: dramatic space backdrop, Earth half-fire / half-ice, giant 'IF EARTH STOPPED' headline."""
    w, h = 1280, 720
    c.clear(D.C("#060A16"))
    g1 = skia.GradientShader.MakeRadial(skia.Point(940, 360), 420, [D.C("#FF5A2B", 0.75), D.C("#060A16", 0.0)])
    c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Shader=g1))
    D.circle(c, 960, 360, 235, "#2055B5")
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(725, 125, 470, 470), -90, 180)
    p.close()
    c.drawPath(p, D.paint("#E84E26", 0.92))
    D.circle(c, 960, 360, 235, WHITE, 0.25, 6)
    D.text(c, "IF EARTH", 60, 175, "anton", 145, WHITE, align="l", shadow=12)
    D.text(c, "STOPPED", 60, 330, "anton", 160, RED, align="l", shadow=12)
    D.text(c, "SPINNING", 60, 485, "anton", 145, GOLD, align="l", shadow=12)
    D.pill(c, 60, 610, "SECOND BY SECOND", "black", 34, WHITE, INK, pad=28, track=3, align="l")


UPLOAD = {
    "title": "What If Earth Stopped Spinning? (Second by Second)",
    "description": (
        "Right now Earth is racing eastward at 1,670 km/h at the equator. What would happen second by second "
        "if our planet suddenly stopped rotating? From supersonic winds and two giant polar oceans to 6-month "
        "days and a fading magnetic shield — here is the full physics breakdown.\n\n"
        "{CHAPTERS}\n\n"
        "Sources: NASA Earth Observatory, USGS Equatorial Bulge & Ocean Topography models, ESRI Geodesy.\n"
        "Thought experiment simplified for visual storytelling.\n\n"
        "#whatif #earth #science #physics #space #deepfield44"
    ),
    "tags": [
        "what if earth stopped spinning",
        "earth stops rotating",
        "what if",
        "space science",
        "physics documentary",
        "deep field44",
    ],
    "pinned": "Day side, night side, or constantly migrating in the twilight zone — where would you try to survive? 🌍👇",
}
