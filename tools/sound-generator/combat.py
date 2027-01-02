"""Steps, weapons, blows and shields."""

import numpy as np

import lib
from lib import (
    arpeggio,
    arrow_flight,
    bow_release,
    bump,
    chain_rattle,
    chain_snap,
    clash,
    creak,
    cymbal,
    earth_step,
    envelope,
    filtered,
    finish,
    finish_stereo,
    glass_cracks,
    glint,
    grains,
    harp,
    held_body,
    hiss_cut,
    hit_core,
    hum,
    ice_chip,
    impact_core,
    long_harp,
    metal,
    mix,
    mix_stereo,
    noise_burst,
    normalize,
    pitch,
    punch,
    ring,
    rise_curve,
    rush_down,
    rush_up,
    short_harp,
    sparkle,
    strings,
    sub_boom,
    swept_noise,
    textured_noise,
    thump,
    times,
    white_noise,
    whoosh,
    sound,
)


@sound("step/grass", "Soft footstep on earth", seeds=[1360432463, 638696921, 3206081635, 3357531381])
def step_grass():
    f = lib.rng.uniform(0.88, 1.12)
    g = filtered(white_noise(0.09), "band", [500 * f, 3200 * f]) * envelope(0.09, 0.004, 0.018)
    return finish(mix((thump(0.1, 150 * f, 70 * f, 0.022), 0, 0.8), (g, 0.004, 0.8), (g[::-1] * 0.4, 0.03, 0.25)), -13, 0.05, 0.2)


@sound("step/hooves", "Muffled gallop on a meadow", seeds=[1209254923, 1058337949, 2786960679, 3508180401])
def step_hooves():
    f = lib.rng.uniform(0.93, 1.07)
    p = []
    for s, g in ((0, 0.7), (0.095, 0.6), (0.19, 1)):
        s += lib.rng.uniform(0, 0.01)
        p += [
            (thump(0.16, 115 * f, 60 * f, 0.04), s, g),
            (filtered(white_noise(0.1), "band", [300, 1500]) * envelope(0.1, 0.006, 0.022), s, 0.7 * g),
        ]
    return finish(mix(*p), -9, 0.05, 0.25, low=0.6)


@sound("step/wings", "Single wingbeat", seeds=[1238386436, 1054308242, 2816353832])
def step_wings():
    d = 0.42
    f = lib.rng.uniform(0.9, 1.12)
    t = times(d)
    a = swept_noise(d, f * (320 + 900 * np.exp(-(((t - 0.12) / 0.07) ** 2))), 0.9) * bump(d, 0.12, 0.055, 0.09)
    b = filtered(white_noise(d), "high", 3000) * bump(d, 0.13, 0.03, 0.05) * 0.12 * (1 + np.sin(2 * np.pi * 38 * t))
    return finish(mix((a, 0, 1), (b, 0, 1), (thump(0.2, 95 * f, 50 * f, 0.05), 0.1, 0.5)), -9, 0.1, 0.4)


@sound("weapon/sword", "Swing of a blade", seeds=[1323008373, 970764771, 2698371161])
def weapon_sword():
    d = 0.32
    t = times(d)
    f = lib.rng.uniform(0.88, 1.15)
    a = swept_noise(d, f * (700 + 3600 * np.exp(-(((t - 0.12) / 0.055) ** 2))), 2.2) * bump(d, 0.12, 0.045, 0.06)
    b = swept_noise(d, f * (280 + 500 * np.exp(-(((t - 0.12) / 0.07) ** 2))), 1) * bump(d, 0.12, 0.06, 0.07)
    r = metal(d, 2300 * f, 8, 2, 0.08) * bump(d, 0.13, 0.03, 0.08)
    return finish(mix((a, 0, 0.8), (b, 0, 0.55), (r, 0, 0.1)), -6, 0.1, 0.4)


@sound("hit/critical", "One mighty blow", seeds=[2370994884])
def hit_critical():
    d = 0.5
    s = swept_noise(d, 6500 * np.exp(-times(d) / 0.1) + 500, 1.4) * envelope(d, 0.002, 0.1)
    p = [
        (impact_core(0.85), 0, 1.0),
        (thump(1.0, 150, 34, 0.28, 0.045), 0, 1.0),
        (s, 0, 0.7),
        (metal(1.6, 760, 22, 2.6, 0.42), 0, 0.6),
        (metal(1.2, 2480, 12, 3, 0.3), 0.01, 0.35),
        (cymbal(1.4, 0.004, 0.3), 0, 0.6),
        (impact_core(1.1), 0.07, 0.45),
    ]
    return finish(mix(*p), -1.5, 0.28, 1.3, drive=1.3, low=0.35)


@sound("unit/death-sting", "Falling harp for the last words of a player unit", seeds=[3505426230])
def unit_death_sting():
    p = [(strings(pitch(n), 1.5, 0.12, 0.9), s, 0.5) for n, s in (("A3", 0), ("F3", 0.28), ("D3", 0.56), ("D2", 0.56))] + [
        (thump(0.6, 110, 44, 0.16), 0.5, 0.8),
        (metal(0.5, 560, 12, 1.2, 0.1), 0.52, 0.25),
        (harp(pitch("A4"), 1.2), 0, 0.3),
        (harp(pitch("F4"), 1.2), 0.28, 0.3),
        (harp(pitch("D4"), 1.6), 0.56, 0.4),
    ]
    return finish(mix(*p), -6, 0.35, 1.7)


@sound("hit/miss", "Low, quick rush of air", seeds=[1127898378])
def hit_miss():
    return finish(
        mix((whoosh(0.3, 0.09, 130, 620, 0.8, (0.04, 0.06)), 0, 1), (whoosh(0.24, 0.08, 700, 1700, 1.3, (0.03, 0.045)), 0.01, 0.25)),
        -7,
        0.07,
        0.3,
        low=1,
    )


@sound("combat/critical-cue", "Suction, then a glint", seeds=[2352852626])
def combat_critical_cue():
    return finish(
        mix((swept_noise(0.6, 300 + 4800 * (times(0.6) / 0.6) ** 2, 1.6) * rise_curve(0.6, 2.2), 0, 0.9), (glint(), 0.6, 1)), -6, 0.22, 0.9
    )


@sound("unit/defeated", "Fading away on the wind", seeds=[227930752])
def unit_defeated():
    d = 1.3
    return finish(swept_noise(d, 400 + 3600 * np.exp(-times(d) / 0.5), 1.2) * bump(d, 0.22, 0.13, 0.45), -9, 0.3, 1.3)


@sound("unit/fall", "Knees, then the whole body drops to the ground", seeds=[2719460835, 941287306])
def unit_fall():
    f = lib.rng.uniform(0.94, 1.06)
    cloth = textured_noise(0.3, 900, 4200, 45, 0.9) * bump(0.3, 0.1, 0.06, 0.09)
    dust = noise_burst(0.35, 700, 3600, 0.02, 0.08)
    return finish(
        mix(
            (earth_step(f, 145, 70, 0.04, 0.5, 0.03), 0.02, 0.55),  # the knees
            (cloth, 0.03, 0.22),
            (thump(0.4, 190 * f, 72 * f, 0.07), 0.2, 1.0),  # the body
            (noise_burst(0.2, 220, 1500, 0.002, 0.045), 0.2, 2.4),
            (dust, 0.22, 0.3),
            (earth_step(1.15 * f, 130, 75, 0.03, 0.4, 0.025), 0.33, 0.35),  # an arm
        ),
        -4,
        0.06,
        0.3,
        low=0.5,
    )


@sound("hit/no-damage", "Ting, then a clank", seeds=[2164370875])
def hit_no_damage():
    return finish(
        mix(
            (ring(6350, 0.3, 0.001, 0.05, 0.0), 0, 0.4),
            (clash(0.3, 1700, 8200, 18, 0.028), 0, 0.7),
            (clash(0.3, 540, 1250, 12, 0.032), 0.035, 0.75),
        ),
        -7,
        0.03,
        0.2,
    )


@sound("step/armor", "Heavy footstep with a dull plate", seeds=[3045984014, 3263772568, 1535141410, 747067060])
def step_armor():
    f = lib.rng.uniform(0.9, 1.1)
    m = filtered(metal(0.25, 390 * f, 8, 1.0, 0.035), "low", 1900) * np.minimum(times(0.25) / 0.012, 1)
    return finish(mix((earth_step(f, 130, 60, 0.036, 0.75, 0.03), 0, 1), (m, 0.045, 0.14)), -9, 0.04, 0.2, low=0.5)


@sound("weapon/bow-draw", "Creaking wood under tension", seeds=[3416436001])
def weapon_bow_draw():
    return finish(creak(0.7, 38, 95, [430, 790, 1260, 1980, 2900]) * bump(0.7, 0.45, 0.33, 0.1), -9, 0.05, 0.25, low=1)


@sound("weapon/bow", "Arrow with fluttering feathers", seeds=[498653515])
def weapon_bow():
    return finish(
        mix(
            (normalize(bow_release()), 0, 0.3),
            (arrow_flight(0.36, 0.09, 4600, 2100, 48), 0.01, 1),
            (arrow_flight(0.36, 0.09, 1900, 800, 48, 1.2), 0.01, 0.45),
        ),
        -6,
        0.06,
        0.3,
    )


@sound("combat/shield-break", "Glass shatters", seeds=[3269307585])
def combat_shield_break():
    return finish(
        mix(
            (normalize(noise_burst(0.12, 700, 9000, 0.0003, 0.02)), 0, 1.0),
            (normalize(grains(0.9, 60, lambda: ice_chip(1500, 7000), lambda u: 0.85 * u**2.2)), 0.005, 0.7),
            (hum(0.3, 147, 0.001, 0.28), 0, 0.35),
        ),
        -4,
        0.15,
        0.7,
    )


@sound("position/teleport-out", "Pulled upwards and gone", seeds=[2181430332])
def position_teleport_out():
    return finish(
        mix(
            (rush_up(0.5, 400, 5200, 1.3, 1.6), 0, 0.7),
            (sparkle(0.5, 18, 3500, 9000), 0, 0.25),
            *arpeggio(("D5", "A5", "D6"), 0.12, short_harp, 0.35, 0.08),
            (normalize(noise_burst(0.03, 2500, 9000, 0.0003, 0.005)), 0.49, 0.4)
        ),
        -6,
        0.14,
        0.6,
    )


@sound("position/teleport-in", "Rushing down and arriving", seeds=[1017427389])
def position_teleport_in():
    return finish(
        mix(
            (rush_down(0.55, 5200, 450, 0.13, 1.5), 0, 0.8),
            (normalize(noise_burst(0.2, 70, 350, 0.002, 0.04)), 0, 0.5),
            *arpeggio(("D5", "A5", "D6"), 0.03, long_harp, 0.42),
            (sparkle(0.5, 12, 3000, 8000, 1.3), 0.03, 0.2)
        ),
        -6,
        0.2,
        0.9,
    )


@sound("combat/shield-crack", "Glass takes a crack", seeds=[4215625727])
def combat_shield_crack():
    return finish(
        mix(
            (normalize(noise_burst(0.06, 900, 9000, 0.0002, 0.008)), 0, 1.0),
            (glass_cracks(14), 0.004, 0.6),
            (hum(0.35, 165, 0.002, 0.3), 0, 0.25),
        ),
        -6,
        0.08,
        0.35,
    )


@sound("combat/chain-cue", "Three chains pull tight from left, right and centre", seeds=[1018891616])
def combat_chain_cue():
    return finish_stereo(
        mix_stereo(
            (chain_rattle(0.3, 30, 50), 0, 0.6, -1, -0.2),
            (chain_snap(690), 0.3, 0.6, -0.6, -0.6),
            (chain_rattle(0.28, 32, 52), 0.3, 0.65, 1, 0.2),
            (chain_snap(820), 0.58, 0.7, 0.6, 0.6),
            (chain_rattle(0.26, 36, 56), 0.58, 0.7, 0, 0),
            (chain_snap(930), 0.86, 1.2, 0, 0),
            (sub_boom(0.6, ta=0.12), 0.86, 0.7, 0, 0),
        ),
        -4,
        0.13,
        0.7,
        low=0.85,
        drive=0.4,
    )


@sound("hit/normal", "Short run-up, then the full blow", seeds=[3827047411, 2468031333, 168983263, 2098547273])
def hit_normal():
    f = lib.rng.uniform(0.95, 1.07)
    return finish(
        mix(
            (hiss_cut(0.07, 5800 * f, 3200 * f, 0.03, 0.025, 0.012), 0, 0.3),
            (normalize(noise_burst(0.05, 300, 2500, 0.001, 0.009)), 0.022, 0.35),
            (hit_core(f * 0.94), 0.05, 1.1),
            (held_body(f * 0.92, 0.15, 2.0), 0.052, 0.95),
            (punch(f * 0.95), 0.05, 1.0),
        ),
        -1.6,
        0.1,
        0.38,
        drive=2.0,
        low=0.8,
    )
