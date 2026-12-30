"""The Nexus abilities. They share the harp fifth D-A and the choir."""

import numpy as np

import lib
from lib import (
    HEAL_MELODY,
    air_swell,
    brass_chord,
    chime,
    choir,
    choir_pad,
    chorus_chord,
    crossing_sweeps,
    crossing_tone,
    energy_blade,
    finish,
    finish_stereo,
    heartbeat,
    light_beam,
    long_harp,
    map_heartbeat,
    mix,
    mix_stereo,
    noise_burst,
    normalize,
    pitch,
    rush_up,
    seal_impact,
    slam_impact,
    spreading_wave,
    steel,
    strings,
    sub_boom,
    surf_wave,
    thread,
    thwack,
    times,
    trombone,
    trumpet,
    sound,
)


@sound("nexus/soulcairn", "Distant choir with two harp notes", seeds=[3819556597])
def nexus_soulcairn():
    return finish(
        mix(
            *choir_pad(("D3", "A3", "D4", "F4"), 2.0, 0.6, 1.1, 0.6),
            (long_harp(pitch("D5")), 0.35, 0.35),
            (long_harp(pitch("A4")), 0.55, 0.35),
            (air_swell(1.9, 400, 2200, 0.7, 0.4, 0.5), 0, 0.22)
        ),
        -7,
        0.38,
        2.0,
    )


@sound("nexus/lifeline", "The thread tightens and holds", seeds=[337201710])
def nexus_lifeline():
    return finish_stereo(
        mix_stereo(
            (long_harp(pitch("A5")), 0, 0.45, 0.8, 0.8),
            (thread(pitch("D5"), 0.55, 0.45, 0.02), 0.05, 0.35, -0.9, 0.8),
            (normalize(noise_burst(0.05, 900, 5000, 0.0003, 0.008)), 0.58, 0.4, 0, 0),
            (long_harp(pitch("D5")), 0.58, 0.55, -0.7, -0.7),
            (long_harp(pitch("A4")), 0.58, 0.5, 0.7, 0.7),
            (thread(pitch("D6"), 1.1, 0.02, 0.8), 0.58, 0.2, 0, 0),
            (heartbeat(1.0), 0.6, 1.0, 0, 0),
        ),
        -5,
        0.18,
        0.9,
        low=0.95,
    )


@sound("nexus/earthbound", "Three heavy locks, then the seal", seeds=[2631186931])
def nexus_earthbound():
    lk = lambda: mix((thwack(0.8, 5000, 80, 0.035, 0.13), 0, 1.2), (steel(330, 1.0, 0.16), 0, 0.6), (sub_boom(0.9, ta=0.18), 0, 1.0))
    return finish(
        mix(
            *brass_chord(("D2", "D3"), 1.9, 0.45),
            *[(strings(pitch(n), 2.1, 1.8, 0.05), 0, 0.6) for n in ("D3", "A3", "D4", "Ab4")],
            (lk(), 0.35, 0.7),
            (lk(), 1.0, 0.9),
            (lk(), 1.6, 1.1),
            (rush_up(0.55, 200, 4500, 1.8), 1.65, 0.6),
            (seal_impact(1.1), 2.3, 1.5),
            *choir_pad(("D3", "A3", "D4", "A4", "D5"), 2.8, 0.03, 2.2, 0.95, 2.3),
            *brass_chord(("D2", "A2", "D3", "A3", "D4"), 1.7, 0.5, 2.3)
        ),
        -1.2,
        0.34,
        2.6,
        drive=1.2,
        low=0.8,
    )


@sound("nexus/bloodoath", "Racing hearts, then only one is left", seeds=[1555051590])
def nexus_bloodoath():
    p = []
    s = 0.0
    for i in range(6):
        p += [(heartbeat(1.15 if i % 2 else 0.95), s, 0.6 + 0.12 * i, (-0.8 if i % 2 else 0.8) * (1 - i / 5), 0)]
        s += 0.34 - 0.04 * i
    d = s
    return finish_stereo(
        mix_stereo(
            *p,
            *[(strings(pitch(n), d, d * 0.9, 0.01), 0, 0.5, 0, 0) for n in ("D4", "Eb4", "A4", "Bb4")],
            (rush_up(d, 200, 3500, 2.2), 0, 0.35, 0, 0),
            (thwack(0.6, 4000, 80, 0.03, 0.1), d, 1.2, 0, 0),
            (sub_boom(1.0, ta=0.2), d, 1.0, 0, 0),
            (heartbeat(0.85), d + 0.75, 1.0, 0, 0),
            (thread(pitch("Eb5"), 1.6, 0.05, 1.2), d + 0.05, 0.2, 0, 0)
        ),
        -3.5,
        0.24,
        1.5,
        low=0.95,
    )


@sound("nexus/dawnbreak", "Friends gather, the blade charges, one great blow", seeds=[4293434288])
def nexus_dawnbreak():
    return finish(
        mix(
            *choir_pad(("D4", "A4", "D5"), 1.75, 1.5, 0.04, 0.7),
            *[(chime(pitch(n), 1.0, 0.24), 0.2 + 0.24 * i, 0.28) for i, n in enumerate(("D5", "A5", "D6", "E6", "Gb6", "A6"))],
            (energy_blade(1.8, 147, 294), 0, 0.45),
            (rush_up(1.75, 250, 6000, 2.0), 0.05, 0.5),
            (light_beam(), 1.9, 1.5),
            *choir_pad(("D4", "A4", "D5", "Gb5"), 2.2, 0.02, 1.7, 0.8, 1.9),
            *[(chime(pitch(n), 1.8, 0.5), 1.92, 0.3) for n in ("D5", "A5", "D6", "Gb6")]
        ),
        -1.8,
        0.3,
        1.7,
        drive=0.7,
        low=0.8,
    )


@sound("nexus/heartpulse", "Three waves, each larger than the last", seeds=[1125032106])
def nexus_heartpulse():
    p = []
    for k, (s, g) in enumerate(((0, 0.8), (0.7, 1.05), (1.4, 1.45))):
        p += [
            (map_heartbeat(), s, g, 0, 0),
            *spreading_wave(1.2 + 0.3 * k, s + 0.02, 0.35 + 0.2 * k),
            *[
                (choir(pitch(n), 1.6 + 0.6 * k, 0.04, 1.2 + 0.5 * k), s, 0.3 + 0.13 * k, x, x)
                for n, x in zip(
                    (("D3", "A3"), ("D3", "A3", "D4", "Gb4"), ("D3", "A3", "D4", "Gb4", "A4", "D5"))[k], (-0.7, 0.7, -0.3, 0.3, -0.9, 0.9)
                )
            ],
        ]
    return finish_stereo(
        mix_stereo(
            *p,
            *[(trombone(pitch(n), 1.3) if n[-1] == "3" else trumpet(pitch(n), 1.3), 1.4, 0.45, 0, 0) for n in ("D3", "A3", "D4", "A4")],
            *[(chime(pitch(n), 1.5, 0.4), 1.6 + b * 0.9, 0.4, (-1) ** i * 0.7, (-1) ** i * 0.7) for i, (n, b) in enumerate(HEAL_MELODY)]
        ),
        -2.2,
        0.34,
        2.2,
        low=0.85,
        drive=0.4,
    )


@sound("nexus/wavelength", "Waves of a choir from left and right come together", seeds=[3758996308])
def nexus_wavelength():
    w = lambda ns, s, g, x: [(choir(pitch(n), 0.95, 0.42, 0.45), s, g, x, x) for n in ns] + [
        (surf_wave(0.95, 0.42, 1, 0, 0)[0], s, g * 0.45, x, x)
    ]
    return finish_stereo(
        mix_stereo(
            *w(("D4", "D5"), 0, 0.55, -0.95),
            *w(("A4", "E5"), 0.42, 0.55, 0.95),
            *w(("D4", "D5"), 0.8, 0.65, -0.6),
            *w(("A4", "Gb5"), 1.0, 0.65, 0.6),
            *w(("D4", "A4", "D5", "Gb5"), 1.4, 0.8, 0),
            *[(long_harp(pitch(n)), 1.82, 0.5, x, x) for n, x in (("D5", -0.4), ("A5", 0.4), ("D6", 0))]
        ),
        -4.5,
        0.28,
        1.5,
        low=0.9,
    )


@sound("nexus/exchange", "Time runs backwards, then a blow on either side", seeds=[2209194911])
def nexus_exchange():
    p = [
        (long_harp(pitch("D5")), 0, 0.45, -0.95, -0.95),
        (long_harp(pitch("A5")), 0.09, 0.45, 0.95, 0.95),
        *crossing_sweeps(0.62, 0.16, 1.1),
        crossing_tone(pitch("D4"), pitch("A4"), 0.62, 0.16, 0.6, -1, 1),
        crossing_tone(pitch("A4"), pitch("D4"), 0.62, 0.16, 0.6, 1, -1),
        (slam_impact(), 0.76, 1.0, -0.95, -0.95),
        (slam_impact(), 0.88, 1.25, 0.95, 0.95),
    ]
    chorus_chord(("D4", "A4", "D5", "Gb5"), 1.8, 0.88, 0.6, ("D3", "A3", "D4", "A4"))
    hall = lib.rng
    lib.rng = np.random.default_rng(7)
    ending = [
        (strings(pitch(n), 1.7, 0.015, 1.4) * (0.45 + 0.55 * np.exp(-times(1.7) / 0.16)), 0.88, 0.95, x, x)
        for n, x in (("D3", 0), ("A3", -0.5), ("D4", 0.5), ("A4", -0.7), ("D5", 0.7), ("Gb5", 0))
    ] + [(long_harp(pitch("A5")), 0.76, 0.6, -0.95, -0.95), (long_harp(pitch("D5")), 0.88, 0.6, 0.95, 0.95)]
    lib.rng = hall
    return finish_stereo(mix_stereo(*p, *ending), -2.2, 0.26, 1.4, low=0.75, drive=0.7)
