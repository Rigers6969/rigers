"""How Big Really #2 - how deep the ocean is. Checked: sunlight zone ends about 200 m; deepest scuba dive 332 m (2014); Titanic about 3,800 m;
Challenger Deep about 10,935 m; Everest 8,849 m, so its top would sit about 2,090 m under water."""
SLUG = "how-big-really-002-ocean-deep"
NUM = 2
TITLE = ("HOW DEEP IS", "THE OCEAN REALLY")
TITLE_SIZE = 120
HUD = HUD_LABEL = "HOW BIG REALLY"
MOOD = "mystery"
LOOP_TITLE = True
LINES = [
    dict(text="Drop Mount Everest into the deepest part of the ocean, and it disappears.", shots=[1]),
    dict(text="At 200 meters, the sunlight is almost gone.", shots=[2]),
    dict(text="At 332, the deepest scuba dive ever.", shots=[3]),
    dict(text="At 3800, the Titanic.", shots=[4]),
    dict(text="And at almost 11 kilometers, the bottom. Everest would still be 2 kilometers under water.", shots=[5]),
    dict(text="Would you go down there?", shots=[6]),
]
KEYS = ["everest", "deepest", "disappears", "200", "sunlight", "332", "scuba", "3800", "titanic", "11", "kilometers", "bottom", "2", "under"]
PUNCH = ["disappears", "titanic", "bottom", "still"]
GRN, CYA, RED, WHITE = (198, 255, 61), (110, 225, 255), (255, 84, 60), (255, 255, 255)
DEPTH = {2: (0, 200, "SUNLIGHT ENDS"), 3: (200, 332, "SCUBA RECORD"), 4: (332, 3800, "THE TITANIC"), 5: (3800, 10935, "THE DEEPEST POINT"), 6: (10935, 10935, "CHALLENGER DEEP")}


def go(shot, t):
    u = min(max(t / (shot.dur * (.42 if shot.id == 5 else .62)), 0), 1)
    return u * u * (3 - 2 * u)


def params(k, shot, ctx):
    word = {1: "disappears", 5: "still"}.get(shot.id)
    a, b, _ = DEPTH.get(shot.id, (0, 0, ""))
    return [ctx.w(word) - shot.start if word else 0, a, b], []


def hud(k, shot, t, T, ctx):
    if shot.id not in DEPTH:
        return None
    a, b, s = DEPTH[shot.id]
    v = a + (b - a) * go(shot, t)
    return dict(label="DEPTH", value=f"{v:,.0f} M", sub=s, bar=v / 10935, color=GRN if v < 210 else CYA if v < 5000 else RED, vcolor=WHITE)


def fx(ctx):
    return {"shake": [(ctx.w("disappears"), .8), (ctx.w("bottom"), .8)], "flash": []}


def sound(ctx):
    sh = {s.id: s for s in ctx.shots}
    return [("whoosh", 0.05), ("splat", 0.35), ("subdrop", ctx.w("disappears")), ("gulp", ctx.w("sunlight")), ("breath", sh[3].start), ("whoosh", sh[4].start),
            ("boom", ctx.w("titanic"), .8, 44), ("riser", ctx.w("bottom"), max(ctx.w("bottom") - sh[5].start, .4)), ("boom", ctx.w("bottom"), 1.0, 38), ("subdrop", ctx.w("still")),
            ("shimmer", sh[6].start)]


UPLOAD = {
    "title": "How Deep Is the Ocean REALLY? 🌊😨",
    "description": ("Drop Mount Everest into the deepest part of the ocean and it disappears. Come down to the bottom, almost 11,000 meters.\n\n"
                    "Sunlight fades around 200 m. The scuba record is 332 m. The Titanic lies at about 3,800 m. The Challenger Deep is about 10,935 m.\n\n"
                    "Simulated pictures; not every object is drawn to scale.\n\n"
                    "#ocean #deepsea #everest #titanic #shorts"),
    "tags": ["how deep is the ocean", "ocean depth", "mariana trench", "challenger deep", "mount everest", "titanic", "deep sea", "size comparison", "how big really"],
    "pinned": "Would you go down there, yes or no? 👇",
}
