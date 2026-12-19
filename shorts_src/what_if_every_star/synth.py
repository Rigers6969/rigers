"""Music + sound effects for the star Short, timed to the story (48 kHz stereo, numpy)."""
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


# ------------------------------------------------------------------ the score

def score(total, cuts, ev):
    """total: seconds. cuts: scene start times. ev: dict of event times (global seconds)."""
    N = n_(total) + n_(3)
    music = np.zeros((N, 2))
    fx = np.zeros((N, 2))
    drop, sun_out, black, back = ev["drop"], ev["sun_out"], ev["black"], ev["back"]

    # 1. drone (A + E), gone in the blackout, back after
    t = np.arange(N) / SR
    dr = (np.sin(2 * np.pi * 55 * t) * .5 + np.sin(2 * np.pi * 82.41 * t) * .3 + np.sin(2 * np.pi * 110 * t) * .18)
    dr *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * t)
    gate = np.ones(N)
    gate[n_(drop):n_(sun_out)] = 0.8
    gate[n_(sun_out):n_(black)] = 0.45
    gate[n_(black):n_(back)] = 0.3
    gate = np.convolve(gate, np.ones(n_(0.05)) / n_(0.05), "same")
    bed = pan(dr * gate * 0.3, 0)

    # 2. pads: A minor progression until the drop, a bright lift after "it's back"
    prog = [("A2", "E3", "C4", "E4"), ("F2", "C3", "A3", "C4"), ("C3", "G3", "E4", "G4"), ("G2", "D3", "B3", "D4")]
    cl = 2.4
    k = 0
    tt = 0.0
    while tt < drop - 0.2:
        sec = min(cl + 1.0, drop - tt + 0.6)
        place(music, tt, pad_chord(prog[k % 4], sec, bright=0.35 + 0.08 * (k % 4)), 0.55)
        tt += cl; k += 1
    lift = [("F2", "C3", "A3", "C4", "E4"), ("C3", "G3", "C4", "E4", "G4"), ("G2", "D3", "B3", "D4", "G4"), ("A2", "E3", "C4", "E4", "A4")]
    tt, k = back, 0
    while tt < total + 1.5:
        place(music, tt, pad_chord(lift[k % 4], cl + 1.2, bright=0.75), 0.7)
        tt += cl; k += 1

    # 3. star twinkles (A minor pentatonic), dense in the starry scenes
    scale = [note(x) for x in ("A5", "C6", "D6", "E6", "G6", "A6", "C7")]
    def twinkles(a, b, rate):
        x = a
        while x < b:
            f = scale[RNG.integers(len(scale))]
            place(music, x, pan(pluck(f), RNG.uniform(-.8, .8)), 0.075 * RNG.uniform(.6, 1))
            x += RNG.exponential(1 / rate)
    twinkles(0.0, ev["vanish"], 5)
    twinkles(cuts[1], cuts[3], 3.5)
    twinkles(cuts[5], drop, 6)
    twinkles(back + 0.3, total + 1, 3)
    # the stars vanishing: a falling cascade
    for i in range(14):
        f = scale[-1] * 2 ** (-i / 6)
        place(music, ev["vanish"] + i * 0.045, pan(pluck(f, .6), np.sin(i) * .7), 0.15)

    # 4. clock ticks: years passing (faster and faster), then the 8:20 timer
    def ticks(a, b, r0, r1, gain):
        x = a
        while x < b:
            k = (x - a) / max(b - a, 1e-6)
            place(fx, x, tick(int(x * 10) % 2 == 0), gain)
            x += 1 / (r0 + (r1 - r0) * k ** 1.5)
    ticks(cuts[2], cuts[5], 2, 4, 0.1)
    ticks(cuts[5], drop, 5, 14, 0.08)
    ticks(cuts[7], sun_out, 3, 18, 0.12)

    # 5. riser into the Sun reveal
    place(fx, drop, riser(sun_out - drop), 0.32)

    # 6. impacts
    place(fx, 0.0, boom(2.0, 52), 0.75)
    place(fx, ev["vanish"], boom(1.6, 70, .6), 0.35)
    for b in ev.get("blinks", []):
        place(fx, b, boom(0.9, 90, .5), 0.25)
        place(fx, b, beep(523.25, .18), 0.18)
    place(fx, sun_out, boom(3.0, 40), 1.0)
    place(fx, black - 0.05, power_down(), 0.55)
    place(fx, black, boom(2.4, 45), 0.8)
    x = black + 0.6
    while x < back - 0.3:
        place(fx, x, heartbeat(), 0.55)
        x += 0.85
    for i, at in enumerate(ev.get("count", [])):
        place(fx, at, beep(880 if i < 4 else 1318.5), 0.35)
    place(fx, back - 0.45, whoosh(0.5, True), 0.5)
    place(fx, back, boom(1.8, 60, .7), 0.5)

    # 7. a soft whoosh on every cut
    skip = {round(ev["vanish"], 2), round(black, 2), round(back, 2), round(sun_out, 2)}
    for c in cuts[1:]:
        if all(abs(c - s) > .3 for s in skip):
            place(fx, c - 0.22, whoosh(0.42), 0.22)

    # music silent between the drop and the Sun's return, except the riser and drone
    mg = np.ones(N)
    mg[n_(drop):n_(back)] = 0.0
    mg = np.convolve(mg, np.ones(n_(0.12)) / n_(0.12), "same")
    music *= mg[:, None]
    music = verb(music, 0.38)
    fx = verb(fx, 0.18)
    out = music * 0.42 + fx + bed * 0.8
    return out[: n_(total)]
