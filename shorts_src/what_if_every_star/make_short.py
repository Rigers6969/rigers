"""Build the What If Lab Short 'What if every star disappeared for 5 seconds?' end to end.

    python make_short.py               # real voice (Microsoft en-US-GuyNeural, like the app)
    python make_short.py --fake-voice  # pipeline test with a placeholder voice
"""
from __future__ import annotations

import asyncio
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
APP = HERE.parents[1]
sys.path.insert(0, str(APP))
sys.path.insert(0, str(HERE))

import synth  # noqa: E402
from render import FPS, H, W, Renderer  # noqa: E402

SR = synth.SR
VOICE, RATE, PITCH = "en-US-GuyNeural", "+6%", "-2Hz"
SLUG = "what-if-lab-what-if-every-star-disappeared-for-5-seconds"

LINES = [
    (1, ["What if every star disappeared for five seconds?"]),
    (2, ["You look up. Nothing. Every star is still there."]),
    (3, ["Starlight is old. It takes years to reach you."]),
    (4, ["Alpha Centauri would blink out in about four years."]),
    (5, ["Polaris, the North Star? Hundreds of years."]),
    (6, ["The farthest ones? Thousands of years. The sky keeps blinking, star by star."]),
    (7, ["But we forgot the closest star of all."]),
    (8, ["Eight minutes and twenty seconds later...", "the Sun."]),
    (9, ["At noon, the sky goes black.", "No warning. Nothing is faster than light."]),
    (10, ["Five seconds later, it's back."]),
    (11, ["So the Sun you see right now? It's already eight minutes old."]),
    (12, ["Now look up, and ask yourself..."]),
]
CAPS = {"five": "5", "four": "4", "eight": "8", "twenty": "20"}
LEAD = 0.06        # silence before the first word
IN_LINE = 0.32     # pause between the chunks of one line
GAP = 0.1          # between lines
CUT_EARLY = 0.08   # cut to the next picture just before its line starts
TAIL = 0.45


def say(m):
    print(m, flush=True)


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


async def _tts(text, path):
    import os
    import edge_tts
    import edge_tts.network as net
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if proxy and os.path.exists("/root/.ccr/ca-bundle.crt"):  # this cloud machine's proxy (verification stays on)
        net.SSL_CTX.load_verify_locations("/root/.ccr/ca-bundle.crt")
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary", proxy=proxy)
    words = []
    with open(path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def tokens(text):
    return [w for w in text.split() if re.search(r"\w", w)]


def voice_chunk(text, tmp: Path, k: int, fake=False):
    """(audio, words) for one chunk; word times relative to the trimmed audio start."""
    toks = tokens(text)
    if fake:
        dur = sum(len(re.sub(r"\W", "", w)) + 2 for w in toks) * 0.058
        a = (np.sin(2 * np.pi * 140 * np.arange(int(dur * SR)) / SR) * 0.2).astype(np.float32)
        words, t = [], 0.0
        for w in toks:
            d = dur * (len(re.sub(r"\W", "", w)) + 2) / sum(len(re.sub(r"\W", "", x)) + 2 for x in toks)
            words.append({"text": w, "start": t, "end": t + d}); t += d
        return a, words
    p = tmp / f"c{k}.mp3"
    for attempt in range(3):
        try:
            wb = asyncio.run(_tts(text, p))
            break
        except Exception as exc:
            if attempt == 2:
                raise
            say(f"  voice retry ({exc})")
    a = decode(p)
    idx = np.where(np.abs(a) > 0.012)[0]
    s0 = max(0, idx[0] - int(0.01 * SR)); s1 = min(len(a), idx[-1] + int(0.06 * SR))
    a = a[s0:s1]
    off = s0 / SR
    # map Microsoft's word boundaries onto our tokens (keeps punctuation for captions)
    words = []
    if len(wb) == len(toks):
        for w, b in zip(toks, wb):
            words.append({"text": w, "start": max(0.0, b["start"] - off), "end": max(0.0, b["end"] - off)})
    else:
        say(f"  ({len(wb)} boundaries for {len(toks)} words - spreading by length)")
        dur = len(a) / SR
        tot = sum(len(re.sub(r"\W", "", w)) + 2 for w in toks)
        t = 0.0
        for w in toks:
            d = dur * (len(re.sub(r"\W", "", w)) + 2) / tot
            words.append({"text": w, "start": t, "end": t + d}); t += d
    return a, words


def render_video(plan, starts, total, path):
    r = Renderer()
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                            "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    nfr = int(round(total * FPS))
    si = 0
    for f in range(nfr):
        T = f / FPS
        while si + 1 < len(starts) and T >= starts[si + 1] - 1e-6:
            si += 1
        sc = plan["scenes"][si]
        enc.stdin.write(r.frame(sc["id"], T - sc["start"], sc["dur"], T, sc["P"]).tobytes())
        if f % 150 == 0:
            say(f"     frame {f}/{nfr}")
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("the video encoder failed")


def build(fake=False):
    out = APP / "content" / SLUG
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        say("1/5  Recording the voice...")
        voice_parts, words, line_spans = [], [], []
        t = LEAD
        k = 0
        for sid, chunks in LINES:
            a0 = t
            for j, text in enumerate(chunks):
                a, ws = voice_chunk(text, tmp, k, fake); k += 1
                voice_parts.append((t, a))
                for w in ws:
                    words.append({"scene": sid, "text": w["text"], "start": t + w["start"], "end": t + w["end"]})
                t += len(a) / SR
                if j < len(chunks) - 1:
                    t += IN_LINE
            line_spans.append((sid, a0, t))
            t += GAP
            say(f"     line {sid}: {line_spans[-1][2] - a0:.2f}s")
        total = line_spans[-1][2] + TAIL
        vo = np.zeros(int(total * SR) + SR)
        for at, a in voice_parts:
            s = int(at * SR); vo[s:s + len(a)] += a
        vo = vo[: int(total * SR)]
        vo = vo / (np.abs(vo).max() + 1e-9) * 0.9

        # scenes: each runs from just before its line to just before the next line
        starts = [0.0] + [max(0.0, a0 - CUT_EARLY) for _, a0, _ in line_spans[1:]]
        ends = starts[1:] + [total]
        # snap cuts to whole frames
        starts = [round(s * FPS) / FPS for s in starts]
        ends = starts[1:] + [round(total * FPS) / FPS]
        total = ends[-1]

        def wt(sid, word, which="start", nth=0):
            hits = [w for w in words if w["scene"] == sid and re.sub(r"\W", "", w["text"]).lower() == word]
            return hits[nth][which]

        sc_start = {LINES[i][0]: starts[i] for i in range(len(LINES))}
        P = {
            1: [wt(1, "disappeared") - sc_start[1], 0.75],
            2: [wt(2, "nothing") - sc_start[2] + 0.1],
            4: [wt(4, "years") - sc_start[4], 30],
            5: [wt(5, "years") - sc_start[5], 30],
            8: [wt(8, "sun") - sc_start[8] - 0.04],
            9: [wt(9, "black") - sc_start[9]],
            10: [wt(10, "back") - sc_start[10]],
        }
        ev = {
            "vanish": wt(1, "disappeared"),
            "blinks": [wt(4, "years"), wt(5, "years")],
            "drop": sc_start[7],
            "sun_out": wt(8, "sun") - 0.04,
            "black": wt(9, "black"),
            "back": wt(10, "back"),
        }
        n_count = P[10][0]
        ev["count"] = [sc_start[10] + n_count * i / 5 for i in range(5)]
        plan = {"total": total, "scenes": [{"id": LINES[i][0], "start": starts[i], "dur": ends[i] - starts[i],
                                            "P": P.get(LINES[i][0], [])} for i in range(len(LINES))],
                "events": ev, "words": words}
        (out / "plan.json").write_text(json.dumps(plan, indent=1))
        say(f"     total {total:.2f}s")

        n_all = int(round(total * SR))
        vo = np.pad(vo, (0, max(0, n_all - len(vo))))[:n_all]
        say("2/5  Rendering the space scenes...")
        silent = HERE / "cache_silent.mp4"
        key = json.dumps(plan["scenes"]) + (HERE / "shader.glsl").read_text() + (HERE / "render.py").read_text()
        keyf = HERE / "cache_silent.key"
        if silent.exists() and keyf.exists() and keyf.read_text() == key:
            say("     (pictures unchanged - reusing the last render)")
        else:
            render_video(plan, starts, total, silent)
            keyf.write_text(key)

        say("3/5  Music and sound effects...")
        mus = synth.score(total, starts, ev)
        n = n_all
        vo_st = np.stack([vo[:n], vo[:n]], 1)
        # duck the music under the voice
        envv = np.convolve(np.abs(vo[:n]), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
        duck = 1 - 0.55 * np.clip(envv / (envv.max() * .25 + 1e-9), 0, 1)
        mus = mus[:n] * duck[:, None]
        mix = vo_st + mus * 0.42
        mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
        wav = tmp / "mix.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((mix * 32767).astype(np.int16).tobytes())
        vwav = tmp / "vo.wav"
        with wave.open(str(vwav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((vo * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vwav), str(out / "voiceover.mp3")], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "256k", "-shortest", str(out / "final.mp4")], check=True)

    say("4/5  Captions, zoom punches, loudness (the app's own finishing pass)...")
    from video_editor import apply_edits
    cap_words = []
    for w in words:
        txt = w["text"]
        core = re.sub(r"\W", "", txt).lower()
        if core in CAPS:
            txt = re.sub(r"(?i)" + core, CAPS[core], txt)
        cap_words.append({"word": txt, "text": txt, "start": round(w["start"], 3), "end": round(w["end"], 3)})
    apply_edits(out, add_captions=True, caption_style="hormozi", caption_size="l", zooms=True, graphics=False,
                grade="none", known_words=cap_words, progress=lambda m: say(f"     {m}"))
    edited = out / "final_edited.mp4"

    say("5/5  Thumbnail and upload text...")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.4", "-i", str(edited), "-frames:v", "1", "-q:v", "2",
                    str(out / "thumb_1.jpg")], check=True)
    up = upload_text()
    (out / "metadata.json").write_text(json.dumps({"youtube": up}, indent=2), encoding="utf-8")
    (out / "notes.txt").write_text(f"What If Lab - {up['title']}\n", encoding="utf-8")
    (out / "UPLOAD.txt").write_text(
        f"TITLE\n{up['title']}\n\nDESCRIPTION\n{up['description']}\n\nTAGS\n{', '.join(up['tags'])}\n\n"
        f"PINNED COMMENT\n{up['pinned']}\n\nWHEN YOU UPLOAD\n- Altered or synthetic content: YES (AI voice).\n"
        "- Made for kids: No.\n- Pictures: drawn by the app (Earth photo layers: NASA imagery via the three.js project).\n",
        encoding="utf-8")
    say(f"\nDONE: {edited}")
    return edited


def upload_text():
    return {
        "title": "What If Every Star Disappeared for 5 Seconds?",
        "description": (
            "Every star in the universe vanishes for 5 seconds. You look up... and nothing happens. "
            "Starlight is old: the night sky would keep blinking for thousands of years. "
            "But we forgot the closest star of all.\n\n"
            "A thought experiment - stars can't really vanish. Distances are averages.\n\n"
            "Sources:\n"
            "Sunlight takes about 8 min 20 s to reach Earth - Sky at Night Magazine / UCAR Center for Science Education\n"
            "Alpha Centauri, about 4.37 light-years - NASA / space.com\n"
            "Polaris, about 320-450 light-years (estimates differ: Hipparcos, Gaia, a 2012 study) - Space.com / Wikipedia\n"
            "Deneb, among the farthest naked-eye stars (about 1,500-2,600 light-years) - EarthSky\n\n"
            "#whatif #space #science #shorts"
        ),
        "tags": ["what if", "what if every star disappeared", "stars disappeared for 5 seconds", "what if the sun disappeared",
                 "space facts", "speed of light", "alpha centauri", "north star", "science shorts", "astronomy", "what if lab"],
        "pinned": "Which star would you watch blink out first? 👇",
    }


if __name__ == "__main__":
    build(fake="--fake-voice" in sys.argv)
