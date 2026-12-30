"""Interface, phases, bars and bonds."""

import numpy as np

import lib
from lib import (
    arpeggio,
    brass,
    bump,
    chime,
    choir_pad,
    crackle,
    cymbal,
    death_bell,
    deep_heartbeat,
    envelope,
    filtered,
    finish,
    harp,
    long_harp,
    mix,
    pitch,
    short_harp,
    slam_impact,
    sparkle,
    steel,
    strings,
    thread,
    thump,
    timpani,
    trombone,
    trumpet,
    white_noise,
    wood,
    sound,
)


@sound("ui/cursor-move", "Bright bell tick", seeds=[3965591853])
def ui_cursor_move():
    return finish(
        mix(
            (chime(1480, 0.12, 0.022), 0, 0.8),
            (filtered(white_noise(0.012), "band", [2500, 7000]) * envelope(0.012, 0.0005, 0.003), 0, 0.25),
        ),
        -13,
        0.05,
        0.2,
    )


@sound("ui/cancel", "Two falling harp notes", seeds=[1489434293])
def ui_cancel():
    return finish(mix((harp(pitch("D5"), 0.5, 0.5), 0, 0.7), (harp(pitch("A4"), 0.6, 0.5), 0.07, 0.8)), -10, 0.14, 0.5)


@sound("ui/invalid", "Double low buzz", seeds=[408024146])
def ui_invalid():
    b = filtered(brass(pitch("C3"), 0.11, 0.005, 0.04) + brass(pitch("Db3"), 0.11, 0.005, 0.04), "low", 1400)
    return finish(
        mix((b, 0, 1), (b, 0.13, 1), (thump(0.1, 140, 80, 0.03), 0, 0.4), (thump(0.1, 140, 80, 0.03), 0.13, 0.4)), -10, 0.06, 0.25
    )


@sound("ui/menu-open", "Rustling parchment", seeds=[2716890412])
def ui_menu_open():
    d = 0.32
    return finish(
        mix(
            (
                filtered(white_noise(d), "band", [1200, 6000])
                * bump(d, 0.1, 0.06, 0.07)
                * (0.5 + 0.5 * np.abs(filtered(white_noise(d), "low", 40)) * 8).clip(0, 1.6),
                0,
                0.4,
            ),
            (crackle(d, 70) * bump(d, 0.12, 0.08, 0.08), 0, 0.7),
            (wood(340, 0.1, 0.015), 0.2, 0.25),
        ),
        -11,
        0.06,
        0.25,
    )


@sound("exp/tick", "Plucked harp, one per step of the experience bar", seeds=[1053112662, 1237453248, 3502987386])
def exp_tick():
    return finish(harp([pitch("D5"), pitch("E5"), pitch("Gb5")][lib.take], 0.16, 0.35), -14, 0.05, 0.2)


@sound("exp/level-up", "Fanfare with a harp run", seeds=[2275726688])
def exp_level_up():
    p = []
    for i, n in enumerate(("D5", "Gb5", "A5", "D6")):
        p += [(harp(pitch(n), 1.2, 1.3), i * 0.07, 0.45)]
    for n, s, d in (("D4", 0.0, 0.2), ("D4", 0.22, 0.1), ("E4", 0.33, 0.1), ("Gb4", 0.44, 0.24), ("A4", 0.7, 1.2)):
        p.append((brass(pitch(n), d, 0.02, 0.45 if d > 1 else 0.05, 1.25), s, 0.8))
    p += [(brass(pitch(n), 1.2, 0.03, 0.5), 0.7, 0.42) for n in ("D3", "A3", "D4", "Gb4")] + [
        (strings(pitch(n), 1.5, 0.08, 0.7), 0.7, 0.45) for n in ("D4", "Gb4", "A4", "D5")
    ]
    p += [(timpani(pitch("A2")), 0, 0.6), (timpani(pitch("D2")), 0.7, 1), (cymbal(1.8, 0.005, 0.5), 0.7, 0.45)] + [
        (chime(pitch(n), 1.4, 0.4), 0.72 + i * 0.06, 0.18) for i, n in enumerate(("A5", "D6", "Gb6", "A6", "D7"))
    ]
    return finish(mix(*p), -3, 0.32, 1.6)


@sound("ui/confirm", "Two rising harp notes, the mirror of cancel", seeds=[387709642])
def ui_confirm():
    return finish(mix((harp(pitch("A4"), 0.6, 0.6), 0, 0.7), (harp(pitch("D5"), 0.9, 0.8), 0.07, 0.9)), -9, 0.14, 0.5)


def war_call(lead, call, on_top, chords, choir, drums, on_impact, peak):
    """Call of a phase: a marching melody over low brass and drums, then a blow and a held chord with choir.

    Six beats, the last one held. call and drums give a note per beat, chords one for beats 1, 4, 5 and 6.
    on_top and on_impact are functions, so that the random numbers are drawn in the order of the parts."""
    beats = [(0, 0.13), (0.17, 0.06), (0.255, 0.06), (0.34, 0.14), (0.51, 0.14), (0.68, 0.95)]
    last = beats[-1][0]
    return finish(
        mix(
            *[(lead(pitch(note), d, 1.05), s, 0.8) for note, (s, d) in zip(call, beats)],
            (on_top(), last, 0.4),
            *[(trombone(pitch(note), d, 0.9), s, 0.5) for notes, (s, d) in zip(chords, beats[:1] + beats[3:]) for note in notes],
            *choir_pad(choir, 1.25, 0.06, 0.6, 0.4, last),
            *[(timpani(pitch(note)), s, level) for note, (s, _), level in zip(drums, beats, (0.9, 0.5, 0.6, 0.7, 0.8, 1.2))],
            (slam_impact(), 0, 0.35),
            (slam_impact(), last, 0.7),
            (on_impact(), last, 0.12),
        ),
        peak,
        0.28,
        1.4,
        drive=0.8,
        low=0.8,
    )


@sound("phase/player", "War call: low brass over drums climbs to a bare fifth, with choir and a drawn blade", seeds=[1343940754])
def phase_player():
    # The melody climbs the minor scale. The last chord has no third, so it is neither merry nor sad.
    return war_call(
        trumpet,
        ("D4", "D4", "D4", "F4", "G4", "A4"),
        lambda: trumpet(pitch("D5"), 0.95, 0.9),
        [("D3", "A3"), ("Bb2", "F3", "D4"), ("C3", "G3", "E4"), ("D3", "A3", "D4")],
        ("D3", "A3", "D4", "A4"),
        ("D2", "D2", "D2", "Bb2", "C2", "D2"),
        lambda: steel(2300, 0.9, 0.22),
        -6,
    )


@sound("phase/enemy", "The war call turned around: it sinks into a dark minor chord, with low choir and a bell", seeds=[1095820909])
def phase_enemy():
    # The melody of the player phase downwards, from its last note to its first, past the dark step Eb to D.
    return war_call(
        trombone,
        ("A3", "A3", "A3", "F3", "Eb3", "D3"),
        lambda: trombone(pitch("D2"), 0.95, 0.9),
        [("D2", "A2"), ("Bb2", "F3"), ("Eb2", "Bb2", "G3"), ("D2", "A2", "F3")],
        ("D3", "F3", "A3"),
        ("D2", "D2", "D2", "Bb2", "Eb2", "D2"),
        lambda: death_bell(pitch("D3"), 2.0),
        -7.3,
    )


@sound("hp/gain", "Harp run upwards", seeds=[33574536])
def hp_gain():
    return finish(
        mix(*arpeggio(("D5", "E5", "Gb5", "A5", "B5", "D6", "E6", "Gb6"), 0.07, lambda f: harp(f, 0.4, 0.45), 0.5)), -13, 0.08, 0.35
    )


@sound("hp/drain", "Harp run downwards", seeds=[193103047])
def hp_drain():
    return finish(
        mix(*arpeggio(("A4", "G4", "F4", "E4", "D4", "C4", "Bb3", "A3"), 0.035, lambda f: harp(f, 0.2, 0.2), 0.5)), -11, 0.04, 0.12
    )


@sound("bio/peak", "Heartbeat with a pure chord: resonance", seeds=[3221100878])
def bio_peak():
    return finish(
        mix(
            (deep_heartbeat(1.1), 0, 0.8),
            (long_harp(pitch("D5")), 0.02, 0.5),
            (long_harp(pitch("Gb5")), 0.06, 0.45),
            (long_harp(pitch("A5")), 0.1, 0.5),
        ),
        -9,
        0.15,
        0.7,
        low=0.9,
    )


@sound("bio/low", "Heartbeat with a clashing chord: dissonance", seeds=[3655653717])
def bio_low():
    return finish(
        mix(
            (deep_heartbeat(0.85), 0, 0.8),
            (long_harp(pitch("D5")), 0.02, 0.5),
            (long_harp(pitch("Ab4")), 0.06, 0.5),
            (long_harp(pitch("Eb5")), 0.1, 0.45),
        ),
        -9,
        0.12,
        0.6,
        low=0.9,
    )


@sound("bond/up", "Two quiet harp notes", seeds=[2824035171])
def bond_up():
    return finish(
        mix((short_harp(pitch("D5")), 0, 0.5), (short_harp(pitch("A5")), 0.08, 0.55), (thread(pitch("A5"), 0.5, 0.08, 0.35), 0.08, 0.15)),
        -12,
        0.14,
        0.6,
    )


@sound("bond/rank-up", "Rising harp with choir and sparkle", seeds=[3828790511])
def bond_rank_up():
    return finish(
        mix(
            *arpeggio(("D5", "A5", "D6", "Gb6"), 0.13, long_harp, 0.5),
            *choir_pad(("D4", "A4", "Gb5"), 1.7, 0.5, 0.9, 0.5),
            (thread(pitch("D6"), 1.3, 0.3, 0.7), 0.4, 0.2),
            (sparkle(1.0, 16, p=1.2), 0.5, 0.18)
        ),
        -6,
        0.28,
        1.4,
    )
