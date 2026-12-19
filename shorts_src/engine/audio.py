"""What If Lab Shorts engine - music and sound effects (48 kHz stereo, numpy). Instruments + a general score."""
from __future__ import annotations

import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
RNG = np.random.default_rng(11)


def n_(sec):
    return int(round(sec * SR))


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.3):
    e = np.ones(n) * s
    na, nd, nr = n_(a), n_(d), n_(r)
    na = min(na, n); e[:na] = np.linspace(0, 1, na, endpoint=False)
    nd = min(nd, max(0, n - na)); e[na:na + nd] = np.linspace(1, s, nd, endpoint=False)
    nr = min(nr, n); e[n - nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), "low", output="sos"), x, axis=0)


def highpass(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), "high", output="sos"), x, axis=0)


def bandpass(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x, axis=0)


def reverb_ir(sec=2.6, damp=3.2):
    n = n_(sec)
    t = np.arange(n) / SR
    ir = RNG.standard_normal((n, 2)) * np.exp(-t * damp)[:, None]
    ir = lowpass(ir, 6000)
    ir[: n_(0.012)] = 0
    return ir / np.sqrt((ir ** 2).sum(axis=0))


IR = reverb_ir()


def verb(x, wet=0.35):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    w = np.stack([fftconvolve(x[:, c], IR[:, c])[: len(x)] for c in range(2)], 1)
    return x * (1 - wet) + w * wet * 2.2


def pan(x, p):  # p in -1..1
    l, r = np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1)


def place(buf, at, sig, gain=1.0):
    s = n_(at)
    if s >= len(buf):
        return
    if s < 0:
        sig = sig[-s:]; s = 0
    e = min(len(buf), s + len(sig))
    if sig.ndim == 1:
        sig = np.stack([sig, sig], 1)
    buf[s:e] += gain * sig[: e - s]


def tone(f, sec, harm=(1.0,), detune=0.0):
    t = np.arange(n_(sec)) / SR
    out = np.zeros(len(t))
    for k, a in enumerate(harm, 1):
        out += a * np.sin(2 * np.pi * f * k * (1 + detune) * t + RNG.uniform(0, 6.28))
    return out


def note(name_or_hz):
    if isinstance(name_or_hz, (int, float)):
        return float(name_or_hz)
    names = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1, "A": 0, "A#": 1, "B": 2}
    n, o = name_or_hz[:-1], int(name_or_hz[-1])
    return 440.0 * 2 ** ((names[n] + (o - 4) * 12) / 12)


# ------------------------------------------------------------------ instruments

def pad_chord(notes, sec, bright=0.5):
    """Soft detuned pad (two slightly detuned voices per note, stereo)."""
    L = np.zeros(n_(sec)); R = np.zeros(n_(sec))
    harm = (1.0, 0.45 * bright, 0.25 * bright, 0.12 * bright)
    for nm in notes:
        f = note(nm)
        L += tone(f, sec, harm, -0.0025); R += tone(f, sec, harm, 0.0025)
    e = env_adsr(len(L), a=min(1.0, sec * .35), d=0.3, s=0.85, r=min(1.2, sec * .4))
    x = np.stack([L * e, R * e], 1) / max(1, len(notes))
    return lowpass(x, 900 + 2200 * bright)


def pluck(f, sec=1.1):
    t = np.arange(n_(sec)) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)) * np.exp(-t * 4.5)
    x[: n_(0.004)] *= np.linspace(0, 1, n_(0.004))
    return x


def tick(hi=True):
    sec = 0.03
    x = RNG.standard_normal(n_(sec)) * np.exp(-np.arange(n_(sec)) / SR * 220)
    return bandpass(x, 2500 if hi else 1400, 7000 if hi else 3500) * 0.9


def boom(sec=2.2, f0=58, depth=1.0):
    t = np.arange(n_(sec)) / SR
    f = f0 + 70 * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * depth
    nz = lowpass(RNG.standard_normal(len(t)) * np.exp(-t * 7), 900) * 0.5
    return np.tanh((x + nz) * 1.6) * 0.8


def whoosh(sec=0.45, up=True):
    t = np.arange(n_(sec)) / SR
    x = RNG.standard_normal(len(t))
    shape = np.sin(np.pi * np.clip(t / sec, 0, 1)) ** (1.6 if up else 2.5)
    lo = bandpass(x, 300, 1500)
    hi = bandpass(x, 1500, 7000)
    mixk = t / sec if up else 1 - t / sec
    return (lo * (1 - mixk) + hi * mixk) * shape * 0.6


def riser(sec):
    t = np.arange(n_(sec)) / SR
    k = t / sec
    x = RNG.standard_normal(len(t))
    nz = sum(bandpass(x, 200 + 4000 * a, 400 + 6000 * a) * ((k >= a) & (k < a + .25)) for a in np.arange(0, 1, .25))
    f = 90 * 2 ** (3.2 * k)
    sweep = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    return (nz * 0.5 + sweep) * (k ** 2.2)


def power_down(sec=0.9):
    t = np.arange(n_(sec)) / SR
    f = 380 * np.exp(-t * 4.2) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = np.tanh(x * 2.5) * np.exp(-t * 2.5)
    return lowpass(x, 2500) * 0.7


def heartbeat():
    t = np.arange(n_(0.18)) / SR
    th = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 26)
    out = np.zeros(n_(0.5))
    out[: len(th)] += th
    out[n_(0.2): n_(0.2) + len(th)] += th * 0.7
    return out


def beep(f=1046.5, sec=0.11):
    t = np.arange(n_(sec)) / SR
    return np.sin(2 * np.pi * f * t) * env_adsr(len(t), .004, .02, .8, .05) * 0.5


def glitch(sec=0.35):
    t = np.arange(n_(sec)) / SR
    x = RNG.standard_normal(len(t))
    gate = (np.sin(2 * np.pi * 37 * t) > 0.2).astype(float)
    crush = np.round(x * 3) / 3
    return bandpass(crush * gate, 900, 6000) * np.exp(-t * 6) * 0.5


def shimmer(sec=1.6, root="A5"):
    out = np.zeros(n_(sec))
    for i, k in enumerate((0, 3, 7, 12, 15)):
        f = note(root) * 2 ** (k / 12)
        p = pluck(f, sec - i * .06)
        out[n_(i * .06): n_(i * .06) + len(p)] += p * (0.9 ** i)
    return out * 0.5


def sub_drop(sec=1.4):
    t = np.arange(n_(sec)) / SR
    f = 90 * np.exp(-t * 3) + 32
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2) * np.exp(-t * 2.4) * 0.8


def gulp():
    t = np.arange(n_(0.28)) / SR
    f = 180 + 520 * np.exp(-t * 14)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) * 0.8


def splat():
    t = np.arange(n_(0.4)) / SR
    x = lowpass(RNG.standard_normal(len(t)), 1400) * np.exp(-t * 14)
    return np.tanh(x * 3) * 0.6


def breath_in(sec=0.9):
    t = np.arange(n_(sec)) / SR
    x = bandpass(RNG.standard_normal(len(t)), 600, 3500)
    return x * np.sin(np.pi * t / sec) ** 2 * 0.35


MOODS = {
    # chord progression (pads), arp notes, drone root (Hz), tempo (bpm)
    "dark":    ([("A2", "E3", "C4", "E4"), ("F2", "C3", "A3", "C4"), ("C3", "G3", "E4", "G4"), ("G2", "D3", "B3", "D4")],
                ("A4", "C5", "E5", "A5", "E5", "C5"), 55.0, 120),
    "mystery": ([("D2", "A2", "F3", "A3"), ("A#1", "F2", "D3", "F3"), ("F2", "C3", "A3", "C4"), ("C2", "G2", "E3", "G3")],
                ("D5", "F5", "A5", "D6", "A5", "F5"), 73.4, 112),
    "wonder":  ([("C3", "G3", "E4", "G4"), ("G2", "D3", "B3", "D4"), ("A2", "E3", "C4", "E4"), ("F2", "C3", "A3", "C4")],
                ("C5", "E5", "G5", "C6", "G5", "E5"), 65.4, 124),
    "tense":   ([("E2", "B2", "G3", "B3"), ("C2", "G2", "E3", "G3"), ("D2", "A2", "F#3", "A3"), ("B1", "F#2", "D3", "F#3")],
                ("E5", "G5", "B5", "E6", "B5", "G5"), 41.2, 128),
}


def score(total, cuts, ev, mood="dark"):
    """General What If Lab score.
    ev: list of tuples - ("boom", t[, gain, f0]), ("riser", t_end, length), ("ticks", a, b, rate0, rate1[, gain]),
        ("beep", t[, hz, gain]), ("heart", a, b[, every]), ("silence", a, b), ("powerdown", t), ("glitch", t),
        ("shimmer", t), ("subdrop", t), ("whoosh", t), ("gulp", t), ("splat", t), ("breath", t), ("noarp", a, b)
    """
    prog, arp, root, bpm = MOODS[mood]
    N = n_(total) + n_(3)
    music = np.zeros((N, 2)); fx = np.zeros((N, 2))
    tt = np.arange(N) / SR
    dr = (np.sin(2 * np.pi * root * tt) * .5 + np.sin(2 * np.pi * root * 1.5 * tt) * .25 + np.sin(2 * np.pi * root * 2 * tt) * .15)
    dr *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * tt)
    bed = pan(dr * 0.28, 0)
    cl = 60 / bpm * 4          # one chord per bar
    k, x = 0, 0.0
    while x < total + 1:
        place(music, x, pad_chord(prog[k % 4], cl + 1.0, bright=0.4 + 0.1 * (k % 2)), 0.5)
        x += cl; k += 1
    # arpeggio pulse (8th notes) - the "keeps moving" energy of viral Shorts
    arp_mask = np.ones(N)
    for e in ev:
        if e[0] == "noarp":
            arp_mask[n_(e[1]):n_(e[2])] = 0
    step = 60 / bpm / 2
    x, i = cuts[1] if len(cuts) > 1 else 1.0, 0
    while x < total:
        f = note(arp[i % len(arp)])
        if arp_mask[min(n_(x), N - 1)] > 0:
            place(music, x, pan(pluck(f, .5), .35 * np.sin(i * 1.7)), 0.06 if i % 2 else 0.085)
        x += step; i += 1
    silence = np.ones(N)
    for e in ev:
        kind = e[0]
        if kind == "boom":
            place(fx, e[1], boom(2.0, e[3] if len(e) > 3 else 52), e[2] if len(e) > 2 else 0.8)
        elif kind == "riser":
            place(fx, e[1] - e[2], riser(e[2]), 0.3)
        elif kind == "ticks":
            a, b, r0, r1 = e[1:5]; g = e[5] if len(e) > 5 else 0.1
            x = a
            while x < b:
                kk = (x - a) / max(b - a, 1e-6)
                place(fx, x, tick(int(x * 10) % 2 == 0), g)
                x += 1 / (r0 + (r1 - r0) * kk ** 1.5)
        elif kind == "beep":
            place(fx, e[1], beep(e[2] if len(e) > 2 else 1046.5), e[3] if len(e) > 3 else 0.3)
        elif kind == "heart":
            every = e[3] if len(e) > 3 else 0.85
            x = e[1]
            while x < e[2]:
                place(fx, x, heartbeat(), 0.55); x += every
        elif kind == "silence":
            silence[n_(e[1]):n_(e[2])] = 0
        elif kind == "powerdown":
            place(fx, e[1], power_down(), 0.55)
        elif kind == "glitch":
            place(fx, e[1], glitch(), 0.45)
        elif kind == "shimmer":
            place(music, e[1], pan(shimmer(), 0), 0.22)
        elif kind == "subdrop":
            place(fx, e[1], sub_drop(), 0.8)
        elif kind == "whoosh":
            place(fx, e[1] - 0.25, whoosh(0.5, True), 0.4)
        elif kind == "gulp":
            place(fx, e[1], gulp(), 0.5)
        elif kind == "splat":
            place(fx, e[1], splat(), 0.5)
        elif kind == "breath":
            place(fx, e[1], breath_in(), 0.6)
    # a soft whoosh into every cut
    for c in cuts[1:]:
        place(fx, c - 0.2, whoosh(0.4), 0.2)
    silence = np.convolve(silence, np.ones(n_(0.1)) / n_(0.1), "same")
    music *= silence[:, None]
    bed *= (0.4 + 0.6 * silence)[:, None]
    music = verb(music, 0.35)
    fx = verb(fx, 0.16)
    out = music * 0.42 + fx + bed * 0.7
    return out[: n_(total)]
