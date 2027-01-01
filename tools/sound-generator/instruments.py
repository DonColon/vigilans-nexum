"""The instruments songs are played on.

Each takes the frequency, the seconds a note is held and its loudness from 0 to 1, and returns the note with its release.
"""

import numpy as np

import lib
from lib import SAMPLE_RATE, brass, chime, choir, envelope, filtered, harp, strings, timpani, times, white_noise


def released(x, d, r):
    """Lets a tone fade with time constant r once it is no longer held."""
    t = np.arange(len(x)) / SAMPLE_RATE
    return x * np.exp(-np.maximum(t - d, 0) / r)


def piano(f, d, level):
    """Soft grand piano: slightly sharp partials, two strings a tone, a felt hammer. Louder is brighter."""
    d_all = d + 0.7
    t = times(d_all)
    stiffness = 0.00022 * (f / 262) ** 1.1
    ring = 3.4 * (262 / f) ** 0.55
    y = np.zeros(len(t))
    for k in range(1, 25):
        fk = f * k * np.sqrt(1 + stiffness * k * k)
        if fk > 9000:
            break
        strength = k ** -(2.15 - 0.85 * level) * (0.35 + abs(np.sin(np.pi * k * 0.127))) * np.exp(-fk / (2200 + 3800 * level))
        fade = ring / (1 + 0.32 * (k - 1))
        body = 0.62 * np.exp(-t / (fade * 0.3)) + 0.38 * np.exp(-t / fade)
        phase = lib.rng.uniform(0, 6.28)
        y += strength * body * (np.sin(2 * np.pi * fk * t + phase) + 0.6 * np.sin(2 * np.pi * fk * 1.0007 * t + phase))
    y *= np.minimum(t / (0.007 - 0.004 * level), 1)
    knock = filtered(white_noise(0.06), "band", [180, 1400]) * envelope(0.06, 0.002, 0.012)
    y[: len(knock)] += knock * 0.05 * level
    return released(y, d, 0.16) * level * 0.62


def held(tone, a, r, gain):
    """An instrument that sounds as long as it is held. Short notes start faster."""

    def play(f, d, level):
        rise = min(a, d * 0.45)
        return tone(f, d + r, rise, r) * gain * level

    return play


def plucked(tone, gain, r):
    def play(f, d, level):
        return released(tone(f, d + r * 4), d, r) * gain * level

    return play


def bass(f, d, level):
    """Plucked double bass."""
    t = times(d + 0.4)
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (0.7 + 0.8 * k)) / k**1.6 for k in range(1, 7))
    return released(y * np.minimum(t / 0.008, 1), d, 0.09) * level * 0.8


def staccato(f, d, level):
    """String section with short, hard bows. A longer note rings only a little longer."""
    d = min(d, 0.3) + 0.12
    t = times(d)
    return strings(f, d, 0.012, 0.1) * np.exp(-t / 0.16) * level * 1.9


def snare_stroke(f, level):
    """One stroke on a field drum: the skin, and the wires under it. Louder is brighter."""
    d = 0.3
    t = times(d)
    skin = np.sin(2 * np.pi * f * 0.7 * t + 1.5 * np.exp(-t / 0.012)) * np.exp(-t / 0.05)
    wires = filtered(white_noise(d), "band", [900, 4500 + 4500 * level]) * envelope(d, 0.001, 0.05 + 0.03 * level)
    return (skin * 0.5 + wires * 0.8) * level


def snare(f, d, level):
    """Field drum. A note longer than half a second is a roll that swells up to its loudness."""
    if d <= 0.5:
        return snare_stroke(f, level)
    y = np.zeros(int((d + 0.4) * SAMPLE_RATE))
    for at in np.arange(0, d - 0.03, 0.062):
        stroke = snare_stroke(f, level * (0.12 + 0.68 * (at / d) ** 1.6) * lib.rng.uniform(0.85, 1))
        i = int(at * SAMPLE_RATE)
        y[i : i + len(stroke)] += stroke
    return y


# With the side each of them sits on: -1 is left, 1 is right.
INSTRUMENTS = dict(
    piano=(piano, 0.0),
    harp=(plucked(lambda f, d: harp(f, d, 1.4), 0.8, 0.4), -0.35),
    bells=(plucked(lambda f, d: chime(f, max(d, 2.0), 0.9), 1.5, 0.9), 0.4),
    strings=(held(strings, 1.1, 1.3, 1.35), -0.15),
    choir=(held(choir, 1.3, 1.5, 2.0), 0.15),
    brass=(held(brass, 0.08, 0.3, 0.55), 0.3),
    bass=(bass, 0.1),
    drums=(plucked(lambda f, d: timpani(f, max(d, 1.4)), 0.9, 0.5), -0.1),
    staccato=(staccato, 0.3),
    snare=(snare, 0.1),
)
