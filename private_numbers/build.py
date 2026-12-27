"""Turn the unlocked private numbers + fresh public counts into the dashboard's files: python private_numbers/build.py numbers.json"""
import base64
import datetime as dt
import io
import json
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content/dash"
SAY = json.loads((Path(sys.argv[2])).read_text()) if len(sys.argv) > 2 else {}
NOW = dt.datetime.now(dt.timezone.utc)
LOGO = {"inside-you-lab": "content/brand_inside_you_lab/Inside You Lab - logo.png", "maps-gone-wrong": "content/brand_maps_gone_wrong/Maps Gone Wrong - logo.png",
        "how-big-really": "content/brand_how_big_really/How Big Really - logo.png"}


def get(path, **q):
    with urllib.request.urlopen("https://youtube.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q), timeout=30) as r:
        return json.load(r)


def thumb(vid):
    f = OUT / "t" / f"{vid}.jpg"
    if f.exists():
        return
    for k in ("oar2", "oardefault", "maxresdefault", "hqdefault"):
        try:
            b = urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/{k}.jpg", timeout=20).read()
            im = Image.open(io.BytesIO(b)).convert("RGB")
            w, h = im.size
            t = 9 / 16
            if w / h > t:
                im = im.crop((int((w - h * t) / 2), 0, int((w + h * t) / 2), h))
            im.resize((324, 576), Image.LANCZOS).save(f, quality=78, optimize=True)
            return
        except Exception:
            continue


for d in ("t", "pics", "data", "logo"):
    (OUT / d).mkdir(parents=True, exist_ok=True)
D = json.loads(Path(sys.argv[1]).read_text())
for slug, r in D.items():
    up = {u["id"]: u for u in r["uploads"]}
    ids = [i for i, u in up.items() if u["privacy"] == "public"]
    pub = [v for n in range(0, len(ids), 50) for v in get("videos", part="statistics", id=",".join(ids[n:n + 50]))["items"]]
    A = {v[0]: v[1:] for v in r.get("videos", {}).get("rows", [])}
    vids = []
    for v in pub:
        u, s, a = up[v["id"]], v["statistics"], A.get(v["id"])
        h = max((NOW - dt.datetime.fromisoformat(u["published_at"].replace("Z", "+00:00"))).total_seconds() / 3600, 1)
        x = dict(id=v["id"], title=u["title"], at=u["published_at"], kind=u["kind"], len=u["duration_sec"], views=int(s.get("viewCount", 0)), likes=int(s.get("likeCount", 0)),
                 comments=int(s.get("commentCount", 0)), hours=round(h, 1))
        if a and a[0] >= 20:
            x.update(watched=round(a[4], 1), secs=a[3], stayed=round(100 * a[1] / a[0], 1), subs=a[5], curve=[round(100 * c[1], 1) for c in r.get("curve:" + v["id"], {}).get("rows", [])])
        vids.append(x)
    vids.sort(key=lambda x: x["at"], reverse=True)
    days = [[d[0], d[1], d[2]] for d in r.get("daily", {}).get("rows", [])]
    while days and not days[-1][1]:
        days.pop()
    while days and days[0][1] < 5:
        days.pop(0)
    longs = {i for i, u in up.items() if u["kind"] == "LONG"}
    shorts90 = sum(v["views"] for v in vids if v["kind"] == "SHORT" and v["hours"] < 90 * 24)
    out = dict(slug=slug, name=r["title"], at=NOW.isoformat(timespec="minutes"), subs=int(r["stats"]["subscriberCount"]), videos=vids, days=days, shorts90=shorts90,
               longHours=round(sum(v[2] for i, v in A.items() if i in longs) / 60, 1), traffic=[t[:2] for t in r.get("traffic", {}).get("rows", []) if t[1]],
               countries=[c[:2] for c in r.get("countries", {}).get("rows", [])][:8], devices=r.get("devices", {}).get("rows", []),
               next=sorted([dict(id=u["id"], title=u["title"], at=u["publish_at"], kind=u["kind"]) for u in up.values() if u.get("publish_at") and u["privacy"] == "private" and u["publish_at"] > NOW.isoformat()], key=lambda x: x["at"]),
               **SAY.get(slug, {}))
    out["views"] = sum(v["views"] for v in vids)
    (OUT / "data" / f"{slug}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    top = sorted(vids, key=lambda v: -v["views"])[:12] + vids[:12]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(thumb, {v["id"] for v in vids}))
    pics = {v["id"]: "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() for v in vids if (f := OUT / "t" / f"{v['id']}.jpg").exists()}
    (OUT / "pics" / f"{slug}.json").write_text(json.dumps(pics))
    lg = LOGO.get(slug) or f"plans/analytics/dashboard/{slug}/logo.jpg"
    Image.open(ROOT / lg).convert("RGB").resize((160, 160), Image.LANCZOS).save(OUT / "logo" / f"{slug}.jpg", quality=88)
    print(slug, out["subs"], "subs", out["views"], "views", len(vids), "videos", len(days), "days", shorts90, out["longHours"], [n["at"] for n in out["next"]])
