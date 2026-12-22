"""Fiverr gig media: portfolio video (16:9, under 75 s) and 3 gig images (1280x769), from our own finished Shorts."""
import subprocess, sys, glob
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = Path(__file__).resolve().parents[1]; OUT = R / "content" / "fiverr"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(R / "longs_src" / "engine"))
import explainer as E
import kokoro_voice as K
F = lambda s, n="fonts/Anton-Regular.ttf": ImageFont.truetype(str(R / n), s)
SUB = "clip-factory/fonts/Montserrat-ExtraBold.ttf"
GREEN, WHITE, GREY = (43, 212, 125), (255, 255, 255), (170, 182, 205)
def clip(slug): return glob.glob(str(R / "content" / (slug + "*") / "final.mp4"))[0]
SEG = [
 ("FACELESS SHORTS,", "DONE FOR YOU", "Want to post Shorts, but hate filming and editing? I make them for you.",
  [("what-if-lab-007", 1), ("what-if-lab-011", 3), ("what-if-lab-015", 3)]),
 ("SCIENCE. BUSINESS.", "HISTORY. YOUR NICHE.", "Science, business, history, or your own niche. Each one starts with a strong hook.",
  [("what-if-lab-009", 3), ("how-they-profit-short-001", 5), ("the-forgotten-lab-short-003", 1)]),
 ("SCRIPT. VOICE.", "CAPTIONS. MUSIC.", "You get the script, the voiceover, word by word captions, animation and music.",
  [("how-they-profit-short-006", 4), ("what-if-lab-008", 6), ("the-forgotten-lab-short-002", 9)]),
 ("YOU SEND A TOPIC.", "YOU GET READY SHORTS.", "Just send me your topic. You get a vertical video, with a title, description and tags, ready to post.",
  [("the-forgotten-lab-short-005", 9), ("what-if-lab-012", 3), ("how-they-profit-short-003", 2)]),
 ("SEND ME", "YOUR FIRST TOPIC", "Message me your topic, and let's make your first Short.",
  [("what-if-lab-015", 14), ("what-if-lab-007", 9), ("what-if-lab-013", 3)]),
]
def bg(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((x - w * .72) / (w * .5)) ** 2 + ((y - h * .45) / (h * .7)) ** 2))[..., None]
    return Image.fromarray(np.clip(np.array([9, 13, 24]) + g * np.array([18, 48, 62]), 0, 255).astype(np.uint8))
def rounded(im, r=26):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); return m
def fit(d, s, size, maxw, font="fonts/Anton-Regular.ttf"):
    while d.textlength(s, font=F(size, font)) > maxw: size -= 2
    return F(size, font)
def frame_at(slug, t, w):
    c = cv2.VideoCapture(clip(slug)); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = c.read(); c.release()
    return Image.fromarray(cv2.cvtColor(cv2.resize(f, (w, w * 16 // 9), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))

def images():
    specs = [("1", "FACELESS SHORTS", "DONE FOR YOU", ["Script + hook", "Voiceover", "Captions + music", "Ready to post"],
              [("what-if-lab-015", 4), ("how-they-profit-short-006", 25), ("the-forgotten-lab-short-003", 9)]),
             ("2", "ANY NICHE", "YOU CHOOSE", ["Science", "Business + money", "History", "Your own topic"],
              [("what-if-lab-011", 4), ("how-they-profit-short-001", 5), ("the-forgotten-lab-short-005", 14)]),
             ("3", "SEND A TOPIC", "GET A SHORT", ["1. Send your topic", "2. I make the video", "3. You ask for changes", "4. You post it"],
              [("what-if-lab-009", 4), ("what-if-lab-007", 3), ("how-they-profit-short-003", 9)])]
    for n, a, b, items, cl in specs:
        im = bg(1280, 769); d = ImageDraw.Draw(im)
        d.text((56, 150), a, font=fit(d, a, 92, 440), fill=WHITE); d.text((56, 262), b, font=fit(d, b, 92, 440), fill=GREEN)
        for i, s in enumerate(items):
            y = 420 + i * 54
            d.ellipse((58, y + 9, 74, y + 25), fill=GREEN); d.text((92, y), s, font=fit(d, s, 30, 400, SUB), fill=WHITE)
        for i, (s, t) in enumerate(cl):
            p = frame_at(s, t, 236); im.paste(p, (522 + i * 250, 174), rounded(p, 20))
        im.save(OUT / f"Gig image {n}.png")

def video():
    SR = E.SR; auds, segs, t = [], [], 0.0
    for a, b, line, cl in SEG:
        au, _ = K.line(line, "am_michael", 1.05, SR, OUT / "cache")
        dur = 0.35 + len(au) / SR + 0.55; auds.append((t + 0.35, au)); segs.append((t, dur, a, b, cl)); t += dur
    total = t; mix = np.asarray(E.music(total, 0.0, 104), np.float32)
    n = int(total * SR); mix = mix if mix.ndim == 2 else np.stack([mix, mix], 1)
    if mix.shape[0] < mix.shape[1]: mix = mix.T
    mix = mix[:n].copy(); mix *= 0.10 / (np.sqrt((mix ** 2).mean()) + 1e-6) * 0.45
    for at, au in auds:
        i = int(at * SR); au = au / (np.abs(au).max() + 1e-6) * 0.8; mix[i:i + len(au)] += au[: len(mix) - i, None]
    mix[-int(SR * .5):] *= np.linspace(1, 0, int(SR * .5))[:, None]
    E.write_wav(OUT / "mix_raw.wav", mix); E.loudnorm(OUT / "mix_raw.wav", OUT / "mix.wav")
    W, H, back = 1920, 1080, bg(1920, 1080); pw, ph = 372, 661
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
        "-i", str(OUT / "mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", str(OUT / "Gig video.mp4")], stdin=subprocess.PIPE)
    mask = rounded(Image.new("RGB", (pw, ph)))
    done = 0
    for st, dur, a, b, cl in segs:
        base = back.copy(); d = ImageDraw.Draw(base)
        d.text((80, 390), a, font=fit(d, a, 118, 600), fill=WHITE); d.text((80, 530), b, font=fit(d, b, 118, 600), fill=GREEN)
        nf = int(round((st + dur) * 30)) - done
        pipes = [subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(t0), "-i", clip(s), "-vf", f"fps=30,scale={pw}:{ph}", "-frames:v", str(nf),
                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE) for s, t0 in cl]
        last = [None] * 3
        for k in range(nf):
            im = base.copy()
            for i, p in enumerate(pipes):
                raw = p.stdout.read(pw * ph * 3)
                if len(raw) == pw * ph * 3: last[i] = Image.frombytes("RGB", (pw, ph), raw)
                e = min(1, max(0, (k / 30 - i * .08) / .4)); e = 1 - (1 - e) ** 3
                im.paste(last[i], (730 + i * 390, int(210 + (1 - e) * 900)), mask)
            pr.stdin.write(im.tobytes())
        for p in pipes: p.stdout.close(); p.terminate()
        done += nf
    pr.stdin.close(); pr.wait(); print("video", round(total, 1), "s")
images(); video()
