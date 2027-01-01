"""Building blocks of the sound generator: signals, instruments and materials.

Every sound is computed from sine waves and noise, except for the punches in recordings/.
Signals are numpy arrays at SAMPLE_RATE, times are seconds, frequencies Hz, levels linear unless they say dB.
The letters mean the same everywhere: d length, f frequency, a attack, r release, tau decay, g level, t time.
"""

import os

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SAMPLE_RATE = 44100
RECORDINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recordings")
NOTES = {name: step for step, name in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
SOUNDS = {}
HEAL_MELODY = (("D5", 0), ("A5", 0.2), ("Gb5", 0.4), ("B5", 0.6), ("A5", 0.8), ("D6", 1.05))

rng = np.random.default_rng(1)  # reseeded for every file, so each sound is the same in every run
take = 0  # number of the variant being rendered, from 0


def sound(sound_id, description, seeds):
    """Registers a recipe. One seed per variant: a new seed gives a new take of the same sound."""

    def register(recipe):
        if sound_id in SOUNDS:
            raise ValueError(f"{sound_id} is defined twice")
        SOUNDS[sound_id] = (recipe, description, seeds)
        return recipe

    return register


def render(sound_id):
    """Yields every variant of a sound as a stereo array."""
    global rng, take
    recipe, _, seeds = SOUNDS[sound_id]
    for take, seed in enumerate(seeds):
        rng = np.random.default_rng(seed)
        yield recipe()


def times(d):
    """Time axis of a sound that lasts d seconds."""
    return np.arange(int(SAMPLE_RATE * d)) / SAMPLE_RATE


def filtered(x, kind, f, o=2):
    """Butterworth filter: kind is low, high or band, f the cutoff in Hz."""
    return sosfilt(butter(o, np.array(f) / (SAMPLE_RATE / 2), kind, output="sos"), x)


def white_noise(d):
    """White noise."""
    return rng.standard_normal(int(SAMPLE_RATE * d))


def envelope(d, a, tau):
    """Linear attack a, exponential decay with time constant tau."""
    t = times(d)
    return np.minimum(t / max(a, 0.0001), 1) * np.exp(-np.maximum(t - a, 0) / tau)


def bump(d, peak, w1, w2):
    """Rises and falls around the peak, with a width for either side."""
    t = times(d)
    return np.where(t < peak, np.exp(-(((t - peak) / w1) ** 2)), np.exp(-(((t - peak) / w2) ** 2)))


def mix(*parts):
    """Mixes parts given as (signal, start in seconds, level)."""
    n = max((int(s * SAMPLE_RATE) + len(x) for x, s, g in parts))
    o = np.zeros(n)
    for x, s, g in parts:
        i = int(s * SAMPLE_RATE)
        o[i : i + len(x)] += x * g
    return o


def swept_noise(d, fc, q=1.2):
    """Noise through a moving band-pass (state variable filter); fc is an array in Hz."""
    x = white_noise(d)
    lo = bd = 0.0
    y = np.empty(len(x))
    f = 2 * np.sin(np.pi * np.minimum(fc, 7000) / SAMPLE_RATE)
    for i in range(len(x)):
        lo += f[i] * bd
        hi = x[i] - lo - bd / q
        bd += f[i] * hi
        y[i] = bd
    return y / np.max(np.abs(y))


def modal(d, freqs, taus, amps, att=0.0005):
    """Sum of decaying partials: the sound of a struck body."""
    t = times(d)
    y = sum((a * np.exp(-t / ta) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) for f, ta, a in zip(freqs, taus, amps)))
    y *= np.minimum(t / att, 1)
    return y / np.max(np.abs(y))


def metal(d, base, n=16, bright=1.0, tau=0.3):
    """Struck metal: inharmonic partials in slightly detuned pairs, so they beat."""
    k = np.arange(1, n + 1)
    f = base * k**1.32 * (1 + rng.uniform(-0.04, 0.04, n))
    m = f < 16000
    f = f[m]
    k = k[m]
    fr = np.r_[f, f * 1.004]
    ta = tau / (1 + 0.18 * k)
    am = rng.uniform(0.5, 1, len(k)) * k ** (-0.7 / bright)
    return modal(d, fr, np.r_[ta, ta * 0.8], np.r_[am, am * 0.6])


def thump(d, f0, f1, tau, drop=0.03):
    """Low thump whose pitch drops from f0 to f1."""
    t = times(d)
    f = f1 + (f0 - f1) * np.exp(-t / drop)
    return np.sin(2 * np.pi * np.cumsum(f) / SAMPLE_RATE) * np.exp(-t / tau) * np.minimum(t / 0.001, 1)


def harp(f, d=1.4, br=1.0):
    """Plucked harp string."""
    t = times(d)
    y = sum(
        (
            np.exp(-t * (1.8 + 1.5 * k) / br) * np.sin(2 * np.pi * f * k * (1 + 0.0003 * k * k) * t) / k**1.5
            for k in range(1, 9)
            if f * k < 18000
        )
    )
    return y * np.minimum(t / 0.002, 1) * 0.6


def chime(f, d=1.6, tau=0.5):
    """Small bell."""
    return modal(d, [f, f * 2.0, f * 2.76, f * 5.4], [tau, tau * 0.6, tau * 0.35, tau * 0.12], [1, 0.35, 0.3, 0.18], 0.001)


def brass(f, d, a=0.05, r=0.25, bright=1.0):
    """Soft brass section."""
    t = times(d)
    e = np.minimum(t / a, 1) * np.minimum((d - t) / r, 1).clip(0)
    y = 0
    for det in (-0.0025, 0, 0.0028):
        ph = 2 * np.pi * f * (1 + det) * t + 0.004 * f / 50 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t / 0.4, 1)
        for k in range(1, 16):
            if f * k > 12000:
                break
            y = y + np.sin(k * ph + det * 900 * k) * e ** (1 + k * 0.22 / bright) / k**1.05
    return filtered(y, "low", min(9000, f * 9 * bright)) / 4.5


def strings(f, d, a=0.15, r=0.4):
    """String section of seven detuned saws."""
    t = times(d)
    e = np.minimum(t / a, 1) * np.minimum((d - t) / r, 1).clip(0)
    y = 0
    for i in range(7):
        ff = f * (1 + rng.uniform(-0.004, 0.004))
        p = rng.uniform(0, 1)
        vib = 0.0006 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + p * 6)
        y = y + 2 * ((ff * (t + vib / 5) + p) % 1) - 1
    return filtered(y * e, "low", min(5500, f * 7)) / 7


def timpani(f, d=1.4):
    """Timpani."""
    return (
        modal(d, [f, f * 1.5, f * 1.99, f * 2.44], [0.45, 0.3, 0.2, 0.12], [1, 0.55, 0.35, 0.2], 0.002)
        + 0.25
        * np.r_[
            filtered(white_noise(0.05), "low", 900) * envelope(0.05, 0.001, 0.012), np.zeros(int(SAMPLE_RATE * d) - int(SAMPLE_RATE * 0.05))
        ]
    )


def cymbal(d, a, tau):
    """Cymbal."""
    return (
        filtered(white_noise(d), "high", 4500) * envelope(d, a, tau) * 0.3
        + metal(d, 900, 24, 3, tau * 1.5) * np.minimum(times(d) / a, 1) * 0.2
    )


def crackle(d, rate, tau=0.004):
    """Random crackles, rate per second."""
    y = np.zeros(int(SAMPLE_RATE * d))
    for p in rng.integers(0, len(y) - 900, int(rate * d)):
        n = int(rng.uniform(100, 800))
        y[p : p + n] += rng.uniform(-1, 1) ** 3 * rng.standard_normal(n) * np.exp(-np.arange(n) / (tau * SAMPLE_RATE * rng.uniform(0.2, 1)))
    return filtered(y, "high", 900)


def pitch(s):
    """Frequency of a note such as Gb4."""
    return 440 * 2 ** ((NOTES[s[:-1]] - 9 + 12 * (int(s[-1]) - 4)) / 12)


def finish(x, peak=-3.0, reverb=0.0, reverb_time=0.6, width=0.25, drive=0.0, low=0.6):
    """Filters, saturates and adds reverb, trims the silence at the end and sets the peak in dB.

    low is the level below 160 Hz (1 = unchanged): less of it lets small speakers carry the sound."""
    x = np.asarray(x, float)
    x = filtered(x, "high", 35)
    x = x - (1 - low) * filtered(x, "low", 160, 1)
    if drive:
        x = np.tanh(x / np.max(np.abs(x)) * (1 + drive))
    if reverb:
        n = int(SAMPLE_RATE * reverb_time * 1.1)
        t = np.arange(n) / SAMPLE_RATE
        w = []
        for c in range(2):
            ir = rng.standard_normal(n) * np.exp(-6.9 * t / reverb_time) * np.minimum(t / 0.012, 1)
            ir = filtered(filtered(ir, "low", 6500, 1), "high", 180, 1)
            ir /= np.sqrt(np.sum(ir**2))
            w.append(fftconvolve(x, ir))
        dry = np.r_[x, np.zeros(n - 1)]
        L, R = (dry + reverb * w[0], dry + reverb * w[1])
    else:
        L = R = x
    s = np.stack([L, R], 1)
    s /= np.max(np.abs(s))
    idx = np.where(np.max(np.abs(s), 1) > 0.0012)[0]
    s = s[: idx[-1] + 1]
    k = min(int(0.012 * SAMPLE_RATE), len(s) // 4)
    s[-k:] *= np.linspace(1, 0, k)[:, None]
    return s * 10 ** (peak / 20)


def impact_core(f=1):
    """Core of the first impacts: body, thump, noise and click."""
    return mix(
        (modal(0.16, [330 * f, 515 * f, 790 * f, 1210 * f], [0.035, 0.026, 0.018, 0.01], [1, 0.8, 0.6, 0.4]), 0, 0.75),
        (thump(0.28, 210 * f, 58 * f, 0.07, 0.02), 0, 1),
        (filtered(white_noise(0.1), "band", [350, 2800]) * envelope(0.1, 0.001, 0.022), 0, 1.1),
        (filtered(white_noise(0.015), "high", 2500) * envelope(0.015, 0.0003, 0.004), 0, 0.4),
    )


def whoosh(d, pk, lo, hi, q=1.2, w=(0.05, 0.08)):
    """Swing through the air, loudest at pk."""
    t = times(d)
    return swept_noise(d, lo + (hi - lo) * np.exp(-(((t - pk) / w[1]) ** 2)), q) * bump(d, pk, *w)


def wood(f, d=0.12, tau=0.014):
    """Struck wood."""
    return modal(d, [f, f * 1.9, f * 2.8, f * 4.1], [tau, tau * 0.6, tau * 0.4, tau * 0.25], [1, 0.55, 0.3, 0.15])


def choir(f, d, a=0.5, r=0.6):
    """Choir: strings through the formants of an open vowel."""
    x = strings(f, d, a, r)
    return filtered(x, "band", [450, 900]) * 1.6 + filtered(x, "band", [1000, 1500]) * 0.7 + x * 0.3


def rise_curve(d, p=2.0):
    """Curve that rises to the end and stops short."""
    t = times(d)
    return (t / d) ** p * np.minimum((d - t) / 0.015, 1)


def noise_burst(d, lo, hi, a, tau, o=2):
    """Burst of band-limited noise."""
    return filtered(white_noise(d), "band", [lo, hi], o) * envelope(d, a, tau)


def normalize(x):
    """Scales the peak to 1."""
    return x / np.max(np.abs(x))


def flicker(d, f, depth=1.0):
    """Random, slow change of level around 1."""
    return (1 + depth * normalize(filtered(white_noise(d + 0.3), "low", f))[-int(SAMPLE_RATE * d) :]).clip(0)


def grains(d, n, grain, density):
    """Scatters n grains over d seconds; density maps 0..1 to the moment within the sound."""
    return mix((np.zeros(int(SAMPLE_RATE * d)), 0, 1), *[(grain(), density(rng.random()) * d, rng.uniform(0.25, 1)) for _ in range(n)])


def trumpet(f, d, bright=1.0, sec=3, rel=0.09, fm=1.0):
    """Trumpet section: every player enters a little late and out of tune, brightness follows loudness."""
    n = int(SAMPLE_RATE * (d + rel))
    t = np.arange(n) / SAMPLE_RATE
    out = np.zeros(n)
    for j in range(sec):
        dl = rng.uniform(0, 0.012)
        tt = np.maximum(t - dl, 0)
        det = 1 + rng.uniform(-0.0022, 0.0022)
        e = np.minimum(tt / 0.022, 1) * (0.78 + 0.22 * np.exp(-tt / 0.09)) * np.clip((d + rel - t) / rel, 0, 1)
        vib = 0.0035 * np.sin(2 * np.pi * (5.3 + 0.3 * j) * tt + j) * np.clip((tt - 0.25) / 0.3, 0, 1)
        scoop = -0.018 * np.exp(-tt / 0.013)
        ph = 2 * np.pi * np.cumsum(f * det * (1 + vib + scoop)) / SAMPLE_RATE
        for k in range(1, 26):
            fk = f * k
            if fk > 13000:
                break
            form = 1 / (1 + (fk / (3000 * fm)) ** 2) + 0.7 * np.exp(-(((fk - 1500 * fm) / (800 * fm)) ** 2))
            out += form * np.sin(k * ph + k * j) * e ** (1 + 0.16 * k / bright)
        out += 0.05 * filtered(rng.standard_normal(n), "band", [1500, 5000]) * np.exp(-tt / 0.02) * (tt > 0)
    return out / (sec * 2.2)


def trombone(f, d, bright=0.7):
    """Trombones: the trumpet with a lower bell."""
    return filtered(trumpet(f, d, bright, 3, 0.14, 0.32), "low", 2200)


def glint(f=1.0):
    """Bright flash of steel."""
    return mix(
        (metal(1.0, 3100 * f, 8, 3.2, 0.28), 0, 0.6),
        (chime(pitch("B6") * f, 1.0, 0.28), 0, 0.7),
        (chime(pitch("E7") * f, 1.0, 0.24), 0.025, 0.5),
        (noise_burst(0.02, 5000, 14000, 0.0002, 0.004), 0, 0.5),
    )


def swell_curve(d, p=1.3, r=0.12):
    """Curve that swells and is released at the end."""
    t = times(d)
    return (t / d) ** p * np.minimum((d - t) / r, 1)


def decay(d, tau, a=0.003):
    """Envelope with the decay first."""
    return envelope(d, a, tau)


def bubble(lo=350, hi=1700):
    """Single rising bubble."""
    f = np.exp(rng.uniform(np.log(lo), np.log(hi)))
    d = min(0.12, 30 / f + 0.02)
    t = times(d)
    return (
        np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * t / d * rng.uniform(0.1, 0.5))) / SAMPLE_RATE)
        * np.exp(-t / (d * 0.28))
        * np.minimum(t / 0.002, 1)
    )


def ice_chip(lo=1800, hi=6500):
    """Single chip of ice."""
    f = rng.uniform(lo, hi)
    return modal(0.16, [f, f * 1.47, f * 2.09, f * 2.9], [0.035, 0.022, 0.014, 0.008], [1, 0.7, 0.5, 0.3])


def electric_arc(d, rate=100):
    """Buzzing electric arc."""
    n = int(SAMPLE_RATE * d)
    ph = np.cumsum(rate * (1 + 0.25 * normalize(filtered(white_noise(d), "low", 30)))) / SAMPLE_RATE
    saw = (ph % 1) ** 6
    return normalize(filtered(saw * white_noise(d) + 0.5 * np.sign(np.sin(2 * np.pi * ph)) * (saw > 0.2), "high", 500)) * (
        flicker(d, 22, 1.6) > 0.75
    )


def flame_noise(d, cut=700):
    """Body of a flame, flickering."""
    return normalize(
        normalize(filtered(white_noise(d), "low", cut, 1)) * flicker(d, 16, 0.9)
        + 0.35 * normalize(filtered(white_noise(d), "band", [700, 3500], 1)) * flicker(d, 28, 1.2)
    )


def muffling_noise(d, fc, o=2):
    """Noise through a closing low-pass: broadband, without a pitch of its own."""
    x = white_noise(d)
    for _ in range(o):
        a = 1 - np.exp(-2 * np.pi * np.minimum(fc, 15000) / SAMPLE_RATE)
        y = np.empty(len(x))
        l = 0.0
        for i in range(len(x)):
            l += a[i] * (x[i] - l)
            y[i] = l
        x = y
    return normalize(x)


def textured_noise(d, lo, hi, f, depth):
    """Even noise with a random texture."""
    return normalize(filtered(white_noise(d), "band", [lo, hi], 1)) * flicker(d, f, depth)


def earth_step(f, f0, f1, tau, g, gt):
    """Footstep on earth."""
    n = filtered(white_noise(0.25), "band", [500 * f, 3200 * f]) * envelope(0.25, 0.006, gt)
    return mix((thump(0.3, f0 * f, f1 * f, tau), 0, 0.9), (n, 0.004, g), (filtered(n, "low", 900), 0.05, g * 0.9))


def creak(d, r0, r1, modes, jit=0.35):
    """Stick-slip pulses through the resonances of wood."""
    n = int(SAMPLE_RATE * d)
    ex = np.zeros(n + 400)
    pos = SAMPLE_RATE * 0.01
    g = 1.0
    while pos < n:
        u = pos / n
        g = 0.6 * g + 0.4 * rng.uniform(0.2, 1.4)
        k = 60
        ex[int(pos) : int(pos) + k] += rng.standard_normal(k) * np.exp(-np.arange(k) / 12) * g
        pos += SAMPLE_RATE / (r0 + (r1 - r0) * u) * rng.uniform(1 - jit, 1 + jit)
    ir = modal(0.08, modes, [0.011, 0.009, 0.007, 0.005, 0.004][: len(modes)], [1, 0.9, 0.7, 0.5, 0.35][: len(modes)])
    return normalize(fftconvolve(ex, ir)[:n])


def arrow_flight(d, pk, f0, f1, flut, q=2.6, w=(0.03, 0.09)):
    """Arrow flying past, feathers fluttering."""
    t = times(d)
    fc = f1 + (f0 - f1) / (1 + np.exp((t - pk) / 0.03))
    return normalize(swept_noise(d, fc, q) * bump(d, pk, *w) * (1 + 0.45 * np.sin(2 * np.pi * flut * t)))


def bow_release():
    """String let go, without a tone."""
    return filtered(white_noise(0.03), "band", [300, 2500], 1) * envelope(0.03, 0.0008, 0.006)


def thwack(d, hi, lo, sp, tau, a=0.0015):
    """Broadband blow whose treble collapses within milliseconds."""
    return normalize(muffling_noise(d, lo + (hi - lo) * np.exp(-times(d) / sp), 2) * envelope(d, a, tau))


def pebble():
    """Single small stone."""
    f = rng.uniform(1900, 5200)
    return mix(
        (modal(0.03, [f, f * 1.37, f * 1.83, f * 2.6], [0.0028, 0.0022, 0.0018, 0.0012], [1, 0.9, 0.8, 0.5]), 0, 0.5),
        (noise_burst(0.02, 1500, 8000, 0.0002, 0.0022), 0, 0.8),
    )


def grind(d, lo, hi, f=32):
    """Stone grinding on stone."""
    return textured_noise(d, lo, hi, f, 1.0) * flicker(d, 7, 0.6)


def rumble(d, f=7):
    """Deep rumble."""
    return normalize(filtered(white_noise(d), "low", 110, 2)) * flicker(d, f, 0.7)


def debris(d, n, p):
    """Falling rubble."""
    return normalize(grains(d, n, pebble, lambda u: 0.04 + 0.85 * u**p))


def foliage(d, rate=5, hi=9000):
    """Rustling leaves in waves."""
    sw = flicker(d, rate, 0.9) ** 1.5
    fine = flicker(d, 55, 0.45)
    return normalize(
        filtered(white_noise(d), "band", [2300, hi], 1) * sw * fine
        + 0.5 * filtered(white_noise(d), "band", [1100, 3200], 1) * flicker(d, rate * 1.4, 0.9) * flicker(d, 40, 0.5)
    )


def vine(d, f0, f1):
    """Vine that stretches: a soft, rubbery glide."""
    u = times(d) / d
    return normalize(
        swept_noise(d, (f0 + (f1 - f0) * u**1.3) * (1 + 0.12 * normalize(filtered(white_noise(d), "low", 7))), 4.5) * flicker(d, 18, 0.7)
    )


def whip(f=1.0):
    """Crack of a whip."""
    return normalize(whoosh(0.24, 0.13, 500 * f, 4200 * f, 2.0, (0.05, 0.018)))


def hiss_cut(d, f0, f1, sp, a, tau, q=1.1):
    """Hissing cut that falls from bright to dark."""
    t = times(d)
    x = filtered(swept_noise(d, f1 + (f0 - f1) * np.exp(-t / sp), q), "high", 900) + 0.3 * normalize(
        filtered(white_noise(d), "band", [4500, 8500], 1)
    )
    return normalize(filtered(x, "low", 8500, 3) * envelope(d, a, tau))


def steel(f, d, tau, ratios=(1, 1.34, 1.79, 2.31, 2.76, 3.37, 4.12, 5.4)):
    """Short, high steel: many skewed partials that ring equally long."""
    r = np.array([x for x in ratios if f * x < 17000])
    fr = np.r_[f * r, f * r * 1.006]
    ta = np.r_[tau * r ** (-0.25), tau * 0.9 * r ** (-0.25)]
    am = np.r_[r ** (-0.35), 0.7 * r ** (-0.35)]
    return mix((modal(d, fr, ta, am, 0.0003), 0, 1), (noise_burst(0.006, 4000, 15000, 0.0001, 0.0012), 0, 0.5))


def noise_layers(d, rows, rough=70, depth=0.55):
    """Noise bands as (low, high, dB, start, attack, decay) that share one roughness."""
    y = np.zeros(int(SAMPLE_RATE * d))
    m = flicker(d, rough, depth)
    t = times(d)
    for lo, hi, db, st, a, tau in rows:
        b = filtered(white_noise(d), "band", [lo, hi], 2)
        b /= np.sqrt(np.mean(b**2))
        tt = t - st
        y += b * m * 10 ** (db / 20) * np.where(tt > 0, np.minimum(tt / a, 1) * np.exp(-np.maximum(tt - a, 0) / tau), 0)
    return normalize(y)


def clash(d, lo, hi, n, tau):
    """Clank: skewed partials at random, plus a hard contact noise."""
    f = np.exp(rng.uniform(np.log(lo), np.log(hi), n))
    return normalize(
        mix(
            (modal(d, f, rng.uniform(0.6, 1.3, n) * tau, rng.uniform(0.4, 1, n), 0.0004), 0, 1),
            (normalize(noise_layers(d, [(900, 3500, 0, 0, 0.0008, tau * 0.6), (3500, 9000, -1, 0, 0.0006, tau * 0.6)], 90, 0.4)), 0, 0.7),
        )
    )


def ring(f, d, a, tau, up=0.012):
    """Single, clear ringing tone."""
    t = times(d)
    g = f * (1 + up * t / d)
    e = np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / tau)
    return normalize(
        sum((k * np.sin(2 * np.pi * np.cumsum(g * r) / SAMPLE_RATE) for r, k in ((1, 1), (1.007, 0.45), (1.283, 0.14), (0.713, 0.12)))) * e
    )


def decibel_curve(d, pts):
    """Envelope through points given as (second, dB)."""
    a, b = zip(*pts)
    return 10 ** (np.interp(times(d), a, b) / 20)


def noise_band(d, lo, hi, o=2):
    """Noise band at an even level."""
    x = filtered(white_noise(d), "band", [lo, hi], o)
    return x / np.sqrt(np.mean(x**2))


def arpeggio(notes, step, fn, g=0.6, s0=0.0):
    """Notes one after the other, as parts for mix()."""
    return [(fn(pitch(n)), s0 + i * step, g) for i, n in enumerate(notes)]


def choir_pad(notes, d, a, r, g=0.5, s=0.0):
    """Choir chord, as parts for mix()."""
    return [(choir(pitch(n), d, a, r), s, g) for n in notes]


def air_swell(d, lo, hi, pk, w1, w2):
    """Breath of air."""
    return normalize(filtered(white_noise(d), "band", [lo, hi], 1) * bump(d, pk, w1, w2))


def sparkle(d, n, lo=3000, hi=8500, p=1.0):
    """Scattered tiny bells."""
    return normalize(grains(d, n, lambda: chime(rng.uniform(lo, hi), 0.25, 0.045), lambda u: 0.95 * u**p))


def glide(d, f0, f1, a=0.02, r=0.1, h=(1, 0.3, 0.12), vib=0.0):
    """Tone that glides from f0 to f1."""
    t = times(d)
    f = f0 * (f1 / f0) ** (t / d) * (1 + vib * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SAMPLE_RATE
    return normalize(sum((k * np.sin((i + 1) * ph) for i, k in enumerate(h))) * np.minimum(t / a, 1) * np.minimum((d - t) / r, 1).clip(0))


def ooze(d, n, lo=150, hi=950, p=1.0):
    """Thick bubbling."""
    return normalize(grains(d, n, lambda: bubble(lo, hi), lambda u: 0.92 * u**p))


def deep_heartbeat(f=1.0):
    """Deep double heartbeat."""
    return mix(
        (normalize(noise_burst(0.22, 38 * f, 120 * f, 0.006, 0.045)), 0, 1),
        (normalize(noise_burst(0.2, 42 * f, 140 * f, 0.006, 0.035)), 0.17, 0.7),
    )


def short_harp(f):
    """Harp with a short tail."""
    return harp(f, 0.9, 0.8)


def long_harp(f):
    """Harp with a long tail."""
    return harp(f, 1.6, 1.7)


def hum(d, f, a, r):
    """Magical hum."""
    t = times(d)
    return normalize(
        sum(
            (
                np.sin(2 * np.pi * f * k * t + k) * g * (1 + 0.25 * np.sin(2 * np.pi * (4 + k) * t))
                for k, g in ((1, 1), (2.01, 0.6), (3.02, 0.4), (5.03, 0.2))
            )
        )
        * np.minimum(t / a, 1)
        * np.minimum((d - t) / r, 1).clip(0)
    )


def thread(f, d, a=0.2, r=0.35, trem=0.0):
    """The thread of the bond: a thin, singing tone like bowed glass."""
    t = times(d)
    v = 1 + 0.0025 * np.sin(2 * np.pi * 5 * t)
    ph = 2 * np.pi * np.cumsum(f * v) / SAMPLE_RATE
    y = sum((g * np.sin(k * ph + k) for k, g in ((1, 1), (2, 0.45), (3, 0.22), (5, 0.08)))) * (1 + trem * np.sin(2 * np.pi * 7 * t))
    return normalize(
        y * np.minimum(t / a, 1) * np.minimum((d - t) / r, 1).clip(0)
        + 0.05 * normalize(filtered(white_noise(d), "band", [3000, 8000])) * np.sin(np.pi * t / d)
    )


def pitch_bend(f0, f1, d, a=0.03, r=0.2):
    """Gliding tone with soft overtones."""
    return glide(d, f0, f1, a, r, (1, 0.4, 0.2, 0.08))


def rush_up(d, lo, hi, p=1.2, q=1.4):
    """Rush of air upwards."""
    return normalize(swept_noise(d, np.geomspace(lo, hi, int(SAMPLE_RATE * d)), q) * swell_curve(d, p, 0.03))


def rush_down(d, hi, lo, tau=0.12, q=1.3):
    """Rush of air downwards."""
    return normalize(swept_noise(d, np.geomspace(hi, lo, int(SAMPLE_RATE * d)), q) * envelope(d, 0.004, tau))


def mix_stereo(*p):
    """Stereo mix of parts given as (signal, start, level, from, to); -1 is left, 1 is right."""
    n = max((int(q[1] * SAMPLE_RATE) + len(q[0]) for q in p))
    o = np.zeros((n, 2))
    for x, s, g, a, b in p:
        th = (np.linspace(a, b, len(x)) + 1) * np.pi / 4
        i = int(s * SAMPLE_RATE)
        o[i : i + len(x), 0] += x * g * np.cos(th) * 1.414
        o[i : i + len(x), 1] += x * g * np.sin(th) * 1.414
    return o


def finish_stereo(o, peak=-5.0, reverb=0.2, reverb_time=0.9, low=0.8, drive=0.0):
    """The same as finish() for a stereo mix."""
    o = np.stack([(lambda x: x - (1 - low) * filtered(x, "low", 160, 1))(filtered(o[:, c], "high", 35)) for c in (0, 1)], 1)
    if drive:
        o = np.tanh(o / np.max(np.abs(o)) * (1 + drive))
    n = int(SAMPLE_RATE * reverb_time * 1.1)
    t = np.arange(n) / SAMPLE_RATE
    w = []
    for c in (0, 1):
        ir = rng.standard_normal(n) * np.exp(-6.9 * t / reverb_time) * np.minimum(t / 0.012, 1)
        ir = filtered(filtered(ir, "low", 6500, 1), "high", 180, 1)
        ir /= np.sqrt(np.sum(ir**2))
        w.append(fftconvolve(0.7 * o[:, c] + 0.3 * o[:, 1 - c], ir))
    y = np.r_[o, np.zeros((n - 1, 2))] + reverb * np.stack(w, 1)
    y /= np.max(np.abs(y))
    y = y[: np.where(np.max(np.abs(y), 1) > 0.0012)[0][-1] + 1]
    k = min(int(0.012 * SAMPLE_RATE), len(y) // 4)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    return y * 10 ** (peak / 20)


def sub_boom(d=1.0, a=0.004, ta=0.2, hi=130):
    """Pressure below the thump."""
    return normalize(noise_burst(d, 34, hi, a, ta, 1))


def rock_impact(sc=1.0):
    """Bursting rock."""
    return mix(
        *[
            (thwack(0.5, 5000 * rng.uniform(0.8, 1.2), 130, 0.03, 0.09), x, g)
            for x, g in ((0, 1.0), (0.07, 0.6), (0.16, 0.6), (0.29, 0.35))
        ],
        (normalize(grind(0.9 * sc, 300, 3500, 42) * decay(0.9 * sc, 0.22, 0.01)), 0.01, 0.6),
        (debris(1.1 * sc, 60, 1.2), 0.05, 0.16),
        (sub_boom(0.7, ta=0.12), 0, 0.7),
    )


def heartbeat(f=1.0, lo=1.0):
    """Double heartbeat that small speakers can carry."""
    return mix(
        (normalize(noise_burst(0.2, 55 * f, 190 * f, 0.005, 0.035)), 0, 1 * lo),
        (normalize(noise_burst(0.18, 60 * f, 210 * f, 0.005, 0.028)), 0.16, 0.7 * lo),
    )


def seal_impact(big=1.0):
    """Largest impact of the game: the seal falls shut."""
    return mix(
        (sub_boom(2.0, 0.003, 0.42, 150), 0, 1.5 * big),
        (thwack(1.4, 8000, 80, 0.05, 0.24), 0, 1.2),
        (thump(1.8, 120, 30, 0.5, 0.07), 0, 1.0),
        (cymbal(2.4, 0.004, 0.6), 0, 0.45),
        (metal(3.0, 73, 26, 1.3, 1.1), 0, 0.5),
    )


def brass_chord(ns, d, g=0.4, s=0.0):
    """Brass chord, as parts for mix()."""
    return [(trombone(pitch(n), d), s, g) if int(n[-1]) < 4 else (trumpet(pitch(n), d, 1.1), s, g) for n in ns]


def death_bell(f=98.0, d=2.6):
    """Death bell."""
    return modal(
        d,
        [f * k for k in (0.5, 1, 1.19, 1.5, 2, 2.74, 3.76, 5.2)],
        [1.1, 0.9, 0.6, 0.5, 0.4, 0.25, 0.15, 0.08],
        [0.7, 1, 0.7, 0.45, 0.55, 0.35, 0.25, 0.18],
        0.001,
    )


def energy_blade(d, f0, f1):
    """Blade of energy: a hum that grows."""
    t = times(d)
    f = f0 * (f1 / f0) ** (t / d) ** 1.6
    c = 2 * np.pi * np.cumsum(f) / SAMPLE_RATE
    b = t / d
    return normalize(
        sum((np.sin(k * c + 0.6 * np.sin(2 * np.pi * 31 * t)) / k * np.exp(-k * (1 - b) * 0.55) for k in range(1, 14)))
        * (0.25 + 0.75 * b**1.5)
        * np.minimum(t / 0.15, 1)
        * (1 + 0.18 * np.sin(2 * np.pi * (9 + 14 * b) * t))
    )


def light_beam(d=1.8):
    """Beam of light striking."""
    return mix(
        (normalize(swept_noise(d, 900 + 6000 * np.exp(-times(d) / 0.3), 1.0) * envelope(d, 0.004, 0.38)), 0, 1.0),
        (sub_boom(1.4, ta=0.3), 0, 1.2),
        (thwack(1.0, 9000, 90, 0.05, 0.2), 0, 1.0),
        (glide(1.2, 330, 70, 0.003, 0.9, (1, 0.6, 0.4, 0.3, 0.2)), 0, 0.4),
    )


def glass_cracks(n, d=0.35, p=1.8):
    """Cracks running through glass."""
    return normalize(grains(d, n, lambda: ice_chip(2200, 7500), lambda u: 0.85 * u**p))


def chain_rattle(d, n0, n1, f0=1500, f1=3300):
    """Rattling chain that speeds up."""
    y = [(np.zeros(int(SAMPLE_RATE * d)), 0, 1)]
    t = 0.0
    while t < d - 0.06:
        u = t / d
        y.append((steel(rng.uniform(f0, f1), 0.16, 0.022), t, rng.uniform(0.4, 1) * (0.45 + 0.55 * u)))
        t += rng.uniform(0.6, 1.4) / (n0 + (n1 - n0) * u)
    return normalize(mix(*y))


def chain_snap(f=760):
    """Chain snapping taut."""
    return mix(
        (steel(f, 0.9, 0.13), 0, 0.8),
        (steel(f * 1.62, 0.6, 0.08), 0.004, 0.5),
        (normalize(noise_burst(0.25, 90, 600, 0.001, 0.045)), 0, 1.0),
        (normalize(noise_burst(0.03, 1500, 9000, 0.0002, 0.004)), 0, 0.6),
    )


def flames(d, tau, a=0.02, cut_=900):
    """Dying flames."""
    return normalize(flame_noise(d, cut_) * decay(d, tau, a))


def fire_crackle(d, r, tau):
    """Dying crackle of a fire."""
    return normalize(crackle(d, r) * decay(d, tau, 0.02))


def bubbles(d, n, lo=300, hi=1900, p=1.0):
    """Many bubbles."""
    return normalize(grains(d, n, lambda: bubble(lo, hi), lambda u: 0.92 * u**p))


def ice_shards(d, n, p=1.6, lo=1500, hi=7500):
    """Falling splinters of ice."""
    return normalize(grains(d, n, lambda: ice_chip(lo, hi), lambda u: 0.88 * u**p))


def zap(g=1.0):
    """Electric discharge."""
    return mix(
        (normalize(noise_burst(0.07, 900, 12000, 0.0002, 0.01)), 0, g), (electric_arc(0.18, 115) * envelope(0.18, 0.002, 0.05), 0, 0.6 * g)
    )


def gust(d, pk, hi=2600, lo=250):
    """Gust of wind."""
    return normalize(whoosh(d, pk, lo, hi, 1.0, (0.3 * pk + 0.03, (d - pk) * 0.4)))


def swirl(d, r=4.0, lo=350, hi=2600):
    """Whirling wind that speeds up."""
    t = times(d)
    m = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(r * (1 + t / d)) / SAMPLE_RATE)
    return normalize(swept_noise(d, lo + (hi - lo) * m, 1.8) * (0.35 + 0.65 * m) * np.sin(np.pi * np.minimum(t / d, 1)) ** 0.7)


def whispers(d):
    """Whispering."""
    return normalize(filtered(white_noise(d), "band", [900, 2600]) * flicker(d, 8, 1.6) * np.sin(np.pi * times(d) / d))


def dark_strings(ns, d, a=0.05, r=0.8, g=0.5, s=0.0):
    """Dark string chord, as parts for mix()."""
    return [(strings(pitch(n), d, a, r), s, g) for n in ns]


def boom(g=1.0, ta=0.16):
    """Explosion, as a part for mix()."""
    return (mix((thwack(0.8, 8000, 100, 0.04, ta * 0.8), 0, 1.0), (sub_boom(1.1, ta=ta), 0, 1.0)), 0, g)


def moved_to(x, s):
    """The same part, starting at another moment."""
    return (x[0], s, x[2])


def slam_impact():
    """Heavy impact."""
    return mix(
        (thwack(1.0, 8000, 85, 0.04, 0.16), 0, 1.1),
        (sub_boom(1.3, 0.003, 0.26, 150), 0, 1.2),
        (thump(1.1, 130, 36, 0.28, 0.05), 0, 0.8),
        (cymbal(1.6, 0.004, 0.4), 0, 0.3),
    )


def chorus_chord(ns, d, s, g=0.5, br=()):
    """Choir and brass spread across the stereo field, as parts for mix_stereo()."""
    return [(choir(pitch(n), d, 0.03, d * 0.75), s, g, -0.6 if i % 2 else 0.6, -0.6 if i % 2 else 0.6) for i, n in enumerate(ns)] + [
        (
            trumpet(pitch(n), d * 0.55, 1.1) if int(n[-1]) > 3 else trombone(pitch(n), d * 0.55),
            s,
            g * 0.75,
            0.4 if i % 2 else -0.4,
            0.4 if i % 2 else -0.4,
        )
        for i, n in enumerate(br)
    ]


def crossing_sweeps(d, s, g=1.0, lo=(300, 220), hi=(4600, 3200)):
    """Two heavy sweeps that pass each other, loudest in the middle."""
    return [(normalize(whoosh(d, d * 0.55, lo[k], hi[k], 1.2, (d * 0.22, d * 0.16))), s, g, (-1, 1)[k], (1, -1)[k]) for k in (0, 1)]


def crossing_tone(f0, f1, d, s, g, a, b):
    """Singing sweep whose pitch changes as it passes the middle."""
    t = times(d)
    u = 1 / (1 + np.exp(-(t / d - 0.55) * 14))
    f = f0 * (f1 / f0) ** u
    c = 2 * np.pi * np.cumsum(f) / SAMPLE_RATE
    y = sum((np.sin(k * c + j) / k**1.3 * np.exp(-((f * k / 2600) ** 2)) for k in range(1, 9) for j in (0, 1.7)))
    y = normalize(y * np.minimum(t / 0.12, 1) * np.minimum((d - t) / 0.03, 1) * (0.35 + 0.65 * np.exp(-(((t / d - 0.6) / 0.3) ** 2))))
    return (y, s, g, a, b)


def map_heartbeat(f=1.0):
    """Heartbeat that reaches the whole map."""
    return mix(
        (deep_heartbeat(0.85 * f), 0, 1.2),
        (sub_boom(0.9, 0.006, 0.14, 120), 0, 0.9),
        (normalize(noise_burst(0.3, 120, 600, 0.004, 0.05)), 0, 0.5),
    )


def spreading_wave(d, s, g):
    """Wave that spreads from the centre to both sides."""
    return [
        (normalize(swept_noise(d, 300 + 2400 * np.exp(-times(d) / (d * 0.35)), 0.9) * envelope(d, 0.05, d * 0.3)), s, g, 0, x)
        for x in (-1, 1)
    ]


def surf_wave(d, pk, g, a, b):
    """Wave of the sea."""
    return (normalize(filtered(white_noise(d), "band", [350, 3200], 1) * bump(d, pk, pk * 0.5, (d - pk) * 0.42)), 0, g, a, b)


def recording(n, start=0.0, d=None, rate=1.0):
    """Part of a recording from recordings/, optionally at another speed."""
    x = wavfile.read(f"{RECORDINGS}/{n}.wav")[1] / 32768
    x = x[int(start * SAMPLE_RATE) :]
    x = x[: int(d * SAMPLE_RATE)] if d else x
    if rate != 1:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    k = min(200, len(x) // 4)
    x = x.copy()
    x[:20] *= np.linspace(0, 1, 20)
    x[-k:] *= np.linspace(1, 0, k)
    return normalize(filtered(x, "high", 40))


def boost_mids(x, g=0.8, f=(700, 4500)):
    """Lifts the mids, so small speakers carry the sound."""
    return normalize(x + g * 3 * filtered(x, "band", list(f), 1))


def held_body(f, b=0.13, g=0.0):
    """Rough body that stands for b seconds and then drops: this is the weight of a blow."""
    d = b + 0.22
    y = noise_band(d, 420 * f, 1000 * f) * decibel_curve(d, [(0, -8), (0.004, 0), (b * 0.5, -2.5), (b, -6), (b + 0.07, -24), (d, -60)])
    y += noise_band(d, 1000 * f, 2300 * f) * decibel_curve(d, [(0, -10), (0.003, -4), (b * 0.5, -8), (b, -12), (b + 0.06, -28), (d, -65)])
    y += noise_band(d, 2300 * f, 5500 * f) * decibel_curve(
        d, [(0, -10), (0.002, -7 + g), (b * 0.6, -13 + g), (b, -16 + g), (b + 0.08, -32), (d, -70)]
    )
    return normalize(y * flicker(d, 55, 0.45))


def hit_core(f):
    """Core of the hit, a shorter version of the critical hit."""
    d = 0.22
    q = swept_noise(d, 6500 * np.exp(-times(d) / 0.05) + 600, 1.4) * envelope(d, 0.0015, 0.045)
    return mix(
        (impact_core(0.95 * f), 0, 1.0),
        (thump(0.35, 170 * f, 45, 0.075, 0.025), 0, 0.8),
        (q, 0, 0.75),
        (metal(0.35, 900 * f, 16, 2.6, 0.075), 0, 0.5),
        (impact_core(1.2 * f), 0.04, 0.35),
    )


def punch(r, g=1.0):
    """Recorded punch on a body."""
    return mix(
        (boost_mids(recording(f"impactPunch_medium_00{take}", 0.018, None, r), 0.8), 0, g),
        (recording(f"impactPunch_heavy_00{take}", 0.008, 0.35, r), 0, 0.8 * g),
    )
