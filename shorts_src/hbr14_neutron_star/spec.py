"""How Big Really #14 - neutron star. Checked: about 20 to 24 km wide, about 1.4 times the Sun's mass; one teaspoon (5 ml) weighs about 2 billion tonnes or more, all people together about 0.4 billion tonnes; fastest known spin 716 turns a second (PSR J1748-2446ad); nearest known about 400 light-years (RX J1856.5-3754)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kit"))
from plain import CYA, GRN, ORA, RED, YEL, build

SLUG = "how-big-really-014-neutron-star"
NUM = 14
OPENING_TEMPLATE = "star-over-city"
TITLE = ('HOW BIG IS A', 'NEUTRON STAR REALLY?')
TITLE_SIZE = 108
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "tense"
LOOP_TITLE = True
LINES = [
    dict(text='A neutron star is so small, it would only cover one city!', shots=[1]),
    dict(text="But it's heavier than our whole Sun.", shots=[2]),
    dict(text='One teaspoon of it weighs more than every human on Earth.', shots=[3]),
    dict(text='And the fastest one spins 716 times every second!', shots=[4]),
    dict(text='The nearest one? 400 light years away. Thank goodness.', shots=[5]),
]
KEYS = ['neutron', 'star', 'small', 'cover', 'one', 'city', 'heavier', 'whole', 'sun', 'teaspoon', 'weighs', 'more', 'every', 'human', 'earth', 'fastest', 'spins', '716', 'times', 'second', 'nearest', '400', 'light', 'years', 'goodness']
PUNCH = ['city', 'sun', 'human', 'spins', 'goodness']
TAIL = 0.9
INFO = {1: ("NEUTRON STAR", "22 KM WIDE", "SMALLER THAN A BIG CITY", CYA, "city"), 2: ("THE SUN, CRUSHED", "1.4 SUNS", "INSIDE ONE TINY BALL", ORA, "whole"), 3: ("ONE TEASPOON", "2 BILLION TONS", "ALL HUMANS: 0.4 BILLION", YEL, "weighs"),
        4: ("FASTEST SPIN", "716 A SECOND", "FASTER THAN A BLENDER", RED, "spins"), 5: ("THE NEAREST ONE", "400 LIGHT YEARS", "SUBSCRIBE FOR MORE", GRN, "nearest")}
globals().update(build(INFO, {1: 'city', 2: 'whole', 3: 'weighs', 4: 'spins', 5: 'nearest'}, ['city', 'whole', 'weighs', 'spins'], lambda ctx: [("subdrop", ctx.w("whole")), ("riser", ctx.w("spins"), .9), ("shimmer", ctx.w("nearest"))]))

UPLOAD = {
    "title": 'How Big Is a Neutron Star REALLY? 🌟😨',
    "description": "It's only about 22 km wide, small enough to sit on one city, but heavier than the whole Sun. One teaspoon weighs more than every human on Earth, and the fastest one spins 716 times a second.\n\nSimulated pictures.\n\n#space #neutronstar #astronomy #size #shorts",
    "tags": ['how big', 'size comparison', 'neutron star', 'neutron star teaspoon', 'fastest spinning star', 'pulsar', 'space facts', 'astronomy', 'how big really'],
    "pinned": 'Neutron star or black hole: which one would you visit? 👇',
}
