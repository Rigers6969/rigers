"""Download the free Kokoro voice model (about 350 MB) into shorts_src/engine/models/."""
import urllib.request
from pathlib import Path

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
DIR = Path(__file__).resolve().parent / "models"
DIR.mkdir(exist_ok=True)
for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
    p = DIR / name
    if p.exists() and p.stat().st_size > 1_000_000:
        print("have", name)
        continue
    print("downloading", name, "...")
    urllib.request.urlretrieve(BASE + name, p.with_suffix(".part"))
    p.with_suffix(".part").rename(p)
print("voice model ready")
