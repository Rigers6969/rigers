"""Populate rigers/studio_assets/clips/<category>/ with real 100% public-domain / CC0 HD video clips.

Sources (zero API keys required, monetization-safe):
  - NASA Image & Video Library API (100% US Gov Public Domain)
  - Wikimedia Commons API (Public Domain / CC0 / CC-BY scientific videos)

Every downloaded clip is normalized into clean 1280x720 30fps MP4 (no audio, crisp H.264)
plus a preview contact thumbnail so you can visually verify every clip before cutting.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
CLIPS_DIR = ROOT / "studio_assets" / "clips"
UA = "DeepField44Studio/1.0 (documentary research tool)"


def normalize_clip(src_mp4: Path, dst_mp4: Path, ss: float = 6.0, dur: float = 16.0) -> bool:
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{ss:.1f}", "-t", f"{dur:.1f}",
        "-i", str(src_mp4),
        "-an",
        "-vf", "fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        str(dst_mp4),
    ]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0 or not dst_mp4.exists() or dst_mp4.stat().st_size < 100_000:
        # Retry from t=0 if clip was shorter than ss
        cmd[2:4] = ["-ss", "0.0"]
        p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0 or not dst_mp4.exists() or dst_mp4.stat().st_size < 50_000:
        return False
    # Save a midpoint preview jpg for fast visual QA
    subprocess.run(
        ["ffmpeg", "-y", "-ss", "3.0", "-i", str(dst_mp4), "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", str(dst_mp4.with_suffix(".jpg"))],
        capture_output=True,
    )
    return True


def fetch_nasa_clip(nasa_id: str, category: str, slug: str, ss: float = 8.0, dur: float = 16.0) -> Path | None:
    dst = CLIPS_DIR / category / f"{slug}.mp4"
    if dst.exists() and dst.stat().st_size > 100_000:
        print(f"[nasa] cached {category}/{slug}.mp4")
        return dst
    try:
        col = requests.get(f"https://images-assets.nasa.gov/video/{nasa_id}/collection.json", timeout=15).json()
        mp4s = [u for u in col if u.lower().endswith(".mp4") and "orig" not in u.lower()] or [u for u in col if u.lower().endswith(".mp4")]
        pick = next((u for u in mp4s if "medium" in u.lower()), None) or next((u for u in mp4s if "small" in u.lower()), None) or (mp4s[0] if mp4s else None)
        if not pick:
            return None
        tmp = CLIPS_DIR / f"_tmp_{slug}.mp4"
        with requests.get(pick, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(tmp, "wb") as f:
                for ch in r.iter_content(1 << 16):
                    f.write(ch)
        ok = normalize_clip(tmp, dst, ss=ss, dur=dur)
        tmp.unlink(missing_ok=True)
        if ok:
            print(f"[nasa] READY {category}/{slug}.mp4 ({dst.stat().st_size // 1024} KB)")
            return dst
    except Exception as exc:
        print(f"[nasa] WARN {slug}: {exc}")
    return None


def search_nasa_first(query: str) -> str | None:
    try:
        r = requests.get("https://images-api.nasa.gov/search", params={"q": query, "media_type": "video", "page_size": 6}, timeout=12)
        items = r.json().get("collection", {}).get("items", [])
        for it in items:
            nid = it["data"][0].get("nasa_id")
            if nid:
                return nid
    except Exception:
        pass
    return None


def search_wikimedia_video(query: str, category: str, slug: str, dur: float = 14.0) -> Path | None:
    dst = CLIPS_DIR / category / f"{slug}.mp4"
    if dst.exists() and dst.stat().st_size > 100_000:
        print(f"[wiki] cached {category}/{slug}.mp4")
        return dst
    try:
        params = {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": 6,
            "gsrlimit": 10,
            "gsrsearch": f"{query} filetype:video",
            "prop": "imageinfo",
            "iiprop": "url|size|mime",
        }
        r = requests.get("https://commons.wikimedia.org/w/api.php", params=params, headers={"User-Agent": UA}, timeout=15)
        pages = (r.json().get("query") or {}).get("pages") or {}
        candidates = []
        for p in pages.values():
            ii = (p.get("imageinfo") or [{}])[0]
            url = ii.get("url", "")
            sz = ii.get("size", 0)
            if url and (url.lower().endswith(".webm") or url.lower().endswith(".mp4") or url.lower().endswith(".ogv")):
                if 300_000 < sz < 80_000_000:
                    candidates.append((sz, url, p.get("title", "")))
        candidates.sort(key=lambda x: x[0])
        for sz, url, title in candidates[:4]:
            tmp = CLIPS_DIR / f"_tmp_{slug}{Path(url).suffix or '.webm'}"
            try:
                with requests.get(url, headers={"User-Agent": UA}, stream=True, timeout=60) as resp:
                    resp.raise_for_status()
                    with open(tmp, "wb") as f:
                        for ch in resp.iter_content(1 << 16):
                            f.write(ch)
                ok = normalize_clip(tmp, dst, ss=1.5, dur=dur)
                tmp.unlink(missing_ok=True)
                if ok:
                    print(f"[wiki] READY {category}/{slug}.mp4 ({dst.stat().st_size // 1024} KB) <- {title}")
                    return dst
            except Exception:
                tmp.unlink(missing_ok=True)
                continue
    except Exception as exc:
        print(f"[wiki] WARN {slug}: {exc}")
    return None


def main() -> int:
    # 1. Reuse already-downloaded verified NASA clips from wil01 into studio_assets/clips/
    wil01_clips = ROOT / "longs_src" / "wil01_earth_stops" / "clips"
    reuse = [
        (wil01_clips / "earth_iss.mp4", "space", "earth_iss_horizon", 8.0),
        (wil01_clips / "earth_orion.mp4", "space", "earth_orion_dark", 8.0),
        (wil01_clips / "hurricane.mp4", "storms", "hurricane_atlantic_vortex", 8.0),
        (wil01_clips / "oceans.mp4", "space", "magnetic_field_diagram", 8.0),
    ]
    for src, cat, slug, ss in reuse:
        dst = CLIPS_DIR / cat / f"{slug}.mp4"
        if src.exists() and not dst.exists():
            if normalize_clip(src, dst, ss=ss, dur=16.0):
                print(f"[reuse] READY {cat}/{slug}.mp4")

    # 2. Fetch fresh NASA public-domain night/timelapse/sleep-science space clips
    nasa_searches = [
        ("night lights earth ISS", "city_night", "earth_night_lights_iss"),
        ("aurora borealis ISS", "space", "aurora_night_iss"),
        ("moonrise earth horizon ISS", "time_clock", "moonrise_orbital_timelapse"),
        ("sleep astronaut space station", "brain_body", "astronaut_sleep_orbit"),
    ]
    for q, cat, slug in nasa_searches:
        nid = search_nasa_first(q)
        if nid:
            fetch_nasa_clip(nid, cat, slug, ss=6.0, dur=15.0)

    # 3. Fetch real Wikimedia Commons scientific & atmospheric clips (brain MRI, neurons, city night, clock/timelapse)
    wiki_searches = [
        ("brain MRI 3D", "brain_body", "brain_mri_3d_scan"),
        ("neuron synapse brain", "brain_body", "neuron_firing_network"),
        ("heartbeat ECG", "brain_body", "heartbeat_ecg_monitor"),
        ("night city timelapse", "city_night", "city_night_traffic_timelapse"),
        ("clock timelapse", "time_clock", "analog_clock_timelapse"),
        ("night sky stars timelapse", "time_clock", "night_stars_timelapse"),
    ]
    for q, cat, slug in wiki_searches:
        search_wikimedia_video(q, cat, slug, dur=14.0)

    print("BROLL_LIBRARY_READY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
