"""Free local AI voice (Kokoro, Apache-2.0) shared by the Shorts and long-video engines.

Model files live in shorts_src/engine/models/ (about 350 MB, not in git); download_models.py
fetches them. Kokoro gives no word timings, so each clause is voiced on its own and, inside a
clause, time is shared by how many sounds (phonemes) each word has. Good enough for captions.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np

MODELS = Path(__file__).resolve().parent / "models"
ONNX, VOICES = MODELS / "kokoro-v1.0.onnx", MODELS / "voices-v1.0.bin"
_kok = None


def available():
    return ONNX.exists() and VOICES.exists()


def _model():
    global _kok
    if _kok is None:
        from kokoro_onnx import Kokoro
        _kok = Kokoro(str(ONNX), str(VOICES))
    return _kok


def _tokens(text):
    return [w for w in text.split() if re.search(r"\w", w)]


def _trim(a, sr, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    return a[max(0, idx[0] - int(0.01 * sr)): min(len(a), idx[-1] + int(0.05 * sr))]


def line(text, voice, speed, sr, cache: Path):
    """(audio float32 mono at sr, words [{text,start,end}]) for one narration line, cached."""
    cache.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha1(f"kok2|{voice}|{speed}|{sr}|{text}".encode()).hexdigest()[:16]
    wav, js = cache / f"k_{h}.npy", cache / f"k_{h}.json"
    if wav.exists() and js.exists():
        return np.load(wav), json.loads(js.read_text())
    k = _model()
    parts = [p for p in re.findall(r"[^,;:.!?]+[,;:.!?]*", text) if re.search(r"\w", p)]
    out, words, t = [], [], 0.0
    for i, part in enumerate(parts):
        s, ksr = k.create(part.strip(), voice=voice, speed=speed, lang="en-us")
        s = np.asarray(s, np.float32)
        if ksr != sr:
            from scipy.signal import resample_poly
            s = resample_poly(s, sr, ksr).astype(np.float32)
        s = _trim(s, sr)
        toks = _tokens(part)
        wts = []
        for w in toks:
            clean = re.sub(r"[^\w'.%$-]", "", w) or w
            wts.append(len(k.tokenizer.phonemize(clean, "en-us").replace(" ", "")) + 1.5)
        dur, tot, x = len(s) / sr, sum(wts) or 1.0, t
        for w, wt in zip(toks, wts):
            d = dur * wt / tot
            words.append({"text": w, "start": x, "end": x + d})
            x += d
        out.append(s)
        t += dur
        if i < len(parts) - 1:
            end = part.rstrip()[-1:]
            gap = 0.26 if end in ".!?" else 0.12 if end in ",;:" else 0.04
            out.append(np.zeros(int(gap * sr), np.float32))
            t += gap
    a = np.concatenate(out) if out else np.zeros(1, np.float32)
    np.save(wav, a)
    js.write_text(json.dumps(words))
    return a, words
