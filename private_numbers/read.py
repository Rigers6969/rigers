"""Read-only: the private YouTube numbers of all 6 channels, printed locked (encrypted for private_numbers/key.pub),
because this repository's logs are public. It changes nothing on YouTube."""
import base64
import datetime as dt
import json
import os
import sys
import zlib
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "autopost"))
from analytics_sync import _build_clients, _fetch_uploads, _load_login_info

CHANNELS = {"inside-you-lab": "UC_WChbrNSn36HDcUqn3Ndpw", "maps-gone-wrong": "UCmIfhST62h_zfAqZfdo9vWA", "how-big-really": "UCLpAgOk3LpfScAMwhVuxJmA",
            "what-if-lab": "UCBL9FpFfYCo_foO8ohgUKUQ", "how-they-profit": "UCVpRIQY8NPxzhnu3FbtvNbA", "forgotten-lab": "UCpcONHy4pAkJWkAyeDa4hYg"}


def main():
    info, today, out = _load_login_info(), dt.date.today(), {}
    start = str(today - dt.timedelta(days=90))
    for slug, cid in CHANNELS.items():
        r = out[slug] = {"errors": {}}
        try:
            yt, ya = _build_clients(cid, info)
            ch = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()["items"][0]
            assert ch["id"] == cid, "the login opened another channel"
            r["title"], r["stats"] = ch["snippet"]["title"], ch["statistics"]
            r["uploads"] = _fetch_uploads(yt, ch["contentDetails"]["relatedPlaylists"]["uploads"])
        except Exception as exc:
            r["errors"]["channel"] = f"{type(exc).__name__}: {str(exc)[:200]}"
            continue

        def ask(name, metrics, **kw):
            try:
                x = ya.reports().query(ids="channel==MINE", startDate=start, endDate=str(today), metrics=metrics, **kw).execute()
                r[name] = {"cols": [c["name"] for c in x["columnHeaders"]], "rows": x.get("rows") or []}
            except Exception as exc:
                r["errors"][name] = f"{type(exc).__name__}: {str(exc)[:200]}"

        ask("daily", "views,estimatedMinutesWatched,averageViewPercentage,subscribersGained,subscribersLost,likes", dimensions="day", sort="day")
        ask("videos", "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares",
            dimensions="video", sort="-views", maxResults=100)
        ask("traffic", "views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views")
        ask("countries", "views,averageViewPercentage", dimensions="country", sort="-views", maxResults=12)
        ask("devices", "views", dimensions="deviceType", sort="-views")
        for v in (r.get("videos") or {}).get("rows", [])[:12]:
            ask("curve:" + v[0], "audienceWatchRatio", dimensions="elapsedVideoTimeRatio", filters="video==" + v[0])
    key = Fernet.generate_key()
    pub = serialization.load_pem_public_key((Path(__file__).parent / "key.pub").read_bytes())
    wrapped = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    body = Fernet(key).encrypt(zlib.compress(json.dumps(out).encode(), 9)).decode()
    text = base64.b64encode(wrapped).decode() + "." + body
    for i in range(0, len(text), 4000):
        print("LOCKED:" + text[i:i + 4000])


if __name__ == "__main__":
    assert os.environ.get("YOUTUBE_LOGIN"), "run it in GitHub Actions"
    main()
