"""Elements, staves, status effects and fields."""

import numpy as np

import lib
from lib import (
    SAMPLE_RATE,
    air_swell,
    arpeggio,
    bubble,
    bump,
    chime,
    choir,
    choir_pad,
    crackle,
    debris,
    decay,
    deep_heartbeat,
    electric_arc,
    envelope,
    filtered,
    finish,
    flame_noise,
    flicker,
    foliage,
    glide,
    grains,
    grind,
    ice_chip,
    long_harp,
    mix,
    noise_burst,
    normalize,
    ooze,
    pitch,
    ring,
    rise_curve,
    rock_impact,
    rumble,
    sparkle,
    strings,
    swell_curve,
    swept_noise,
    thwack,
    times,
    vine,
    whip,
    white_noise,
    whoosh,
    sound,
)


@sound("magic/pyro-cast", "Flames gather", seeds=[353765955])
def magic_pyro_cast():
    d = 1.1
    return finish(
        normalize(
            mix(
                (normalize(noise_burst(0.35, 90, 900, 0.05, 0.08)), 0, 0.8),
                (flame_noise(d) * swell_curve(d, 0.9), 0, 1),
                (normalize(crackle(d, 55) * swell_curve(d, 0.6)), 0, 0.4),
            )
        ),
        -6.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/pyro-hit", "Flames burst", seeds=[2965365392])
def magic_pyro_hit():
    d = 1.4
    return finish(
        normalize(
            mix(
                (normalize(noise_burst(0.3, 60, 1800, 0.002, 0.06)), 0, 1.2),
                (flame_noise(d, 900) * decay(d, 0.38, 0.02), 0, 1.2),
                (normalize(crackle(d, 75) * decay(d, 0.5, 0.05)), 0.05, 0.4),
            )
        ),
        -2.5,
        0.14,
        0.7,
        drive=0.6,
        low=0.75,
    )


@sound("magic/hydro-cast", "Bubbling water rises", seeds=[1384495181])
def magic_hydro_cast():
    d = 1.1
    return finish(
        normalize(
            mix(
                (grains(d, 75, bubble, lambda u: 0.95 * u**0.7), 0, 0.5),
                (
                    normalize(swept_noise(d, np.linspace(350, 1100, int(SAMPLE_RATE * d)), 0.8)) * flicker(d, 9, 0.7) * swell_curve(d, 1.1),
                    0,
                    0.6,
                ),
            )
        ),
        -6.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/hydro-hit", "Splash", seeds=[190011949])
def magic_hydro_hit():
    d = 1.3
    return finish(
        normalize(
            mix(
                (normalize(noise_burst(d, 500, 7000, 0.004, 0.13, 1)), 0, 1),
                (normalize(noise_burst(d, 120, 700, 0.003, 0.09)), 0, 0.9),
                (normalize(noise_burst(d, 1500, 9000, 0.09, 0.2, 1)), 0.05, 0.35),
                (grains(d, 60, lambda: bubble(300, 2200), lambda u: 0.05 + 0.8 * u**1.7), 0.05, 0.28),
            )
        ),
        -3.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/cryo-cast", "Ice crackles together", seeds=[1488440739])
def magic_cryo_cast():
    d = 1.1
    return finish(
        normalize(
            mix(
                (grains(d, 46, ice_chip, lambda u: 0.97 * u**0.5), 0, 0.5),
                (normalize(filtered(white_noise(d), "band", [3500, 9000])) * swell_curve(d, 1.3), 0, 0.3),
                (grains(d, 30, lambda: noise_burst(0.01, 1500, 7000, 0.0002, 0.0015), lambda u: 0.97 * u**0.5), 0, 0.8),
            )
        ),
        -7.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/cryo-hit", "Ice shatters", seeds=[3955297230])
def magic_cryo_hit():
    d = 1.3
    return finish(
        normalize(
            mix(
                (normalize(noise_burst(0.12, 700, 9000, 0.0003, 0.018)), 0, 1.2),
                (normalize(noise_burst(0.15, 120, 700, 0.001, 0.03)), 0, 0.8),
                (grains(d, 75, lambda: ice_chip(1500, 7500), lambda u: 0.85 * u**2.4), 0.005, 0.6),
                (normalize(noise_burst(d, 4000, 11000, 0.01, 0.22)), 0, 0.22),
            )
        ),
        -3.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/electro-cast", "Humming current builds", seeds=[1634004326])
def magic_electro_cast():
    d = 1.0
    return finish(
        normalize(
            mix(
                (electric_arc(d, 90) * swell_curve(d, 0.8), 0, 1),
                (normalize(filtered(times(d) * (70 + 60 * times(d)) % 1 - 0.5, "band", [90, 1800])) * swell_curve(d, 1.6), 0, 0.35),
                (grains(d, 34, lambda: noise_burst(0.012, 2500, 12000, 0.0002, 0.002), lambda u: 0.97 * u**0.6), 0, 0.9),
            )
        ),
        -7.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/electro-hit", "Thunderclap", seeds=[1713517022])
def magic_electro_hit():
    d = 1.5
    return finish(
        normalize(
            mix(
                (normalize(noise_burst(0.1, 900, 13000, 0.0002, 0.014)), 0, 1.5),
                (normalize(noise_burst(0.1, 700, 9000, 0.0002, 0.018)), 0.045, 1.0),
                (electric_arc(0.4, 120) * decay(0.4, 0.11), 0.03, 0.9),
                (normalize(filtered(white_noise(d), "low", 260, 1)) * flicker(d, 11, 1.0) * decay(d, 0.34, 0.02), 0.02, 1.1),
            )
        ),
        -2.5,
        0.14,
        0.7,
        drive=0.5,
        low=0.75,
    )


@sound("magic/aero-cast", "Whistling wind builds", seeds=[1207726126])
def magic_aero_cast():
    d = 1.15
    t = times(d)
    return finish(
        normalize(
            mix(
                (normalize(swept_noise(d, 500 + 900 * (t / d) + 260 * np.sin(2 * np.pi * 1.7 * t), 5)) * swell_curve(d, 1.0), 0, 0.7),
                (normalize(swept_noise(d, 280 + 700 * t / d, 0.9)) * swell_curve(d, 1.2), 0, 0.8),
            )
        ),
        -7.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/aero-hit", "Three gusts", seeds=[3493608882])
def magic_aero_hit():
    return finish(
        normalize(
            mix(
                (normalize(whoosh(0.35, 0.06, 500, 3800, 1.6, (0.03, 0.07))), 0, 1),
                (normalize(whoosh(0.35, 0.06, 700, 5200, 2.2, (0.025, 0.05))), 0.11, 0.8),
                (normalize(whoosh(0.45, 0.07, 400, 3000, 1.6, (0.03, 0.1))), 0.21, 0.7),
                (normalize(whoosh(1.1, 0.2, 220, 900, 0.9, (0.12, 0.32))), 0, 0.9),
            )
        ),
        -4.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/lux-cast", "Bright choir with rising bells", seeds=[1381814168])
def magic_lux_cast():
    d = 1.2
    p = [(choir(pitch(n), d, 0.8, 0.15), 0, 0.45) for n in ("D4", "A4", "D5", "Gb5")] + [
        (chime(pitch(n), 1.0, 0.22), 0.1 + i * 0.12, 0.3) for i, n in enumerate(("D6", "Gb6", "A6", "D7", "Gb7", "A7"))
    ]
    return finish(
        normalize(mix((normalize(filtered(white_noise(d), "high", 6000)) * swell_curve(d, 1.6), 0, 0.12), *p)), -7.0, 0.14, 0.7, low=0.75
    )


@sound("magic/lux-hit", "Bells in a burst of light", seeds=[964529969])
def magic_lux_hit():
    p = [(chime(pitch(n), 1.6, 0.45), i * 0.012, 0.5) for i, n in enumerate(("D5", "A5", "D6", "Gb6", "A6", "D7"))]
    g = grains(1.1, 26, lambda: chime(lib.rng.uniform(3000, 8000), 0.3, 0.05), lambda u: 0.05 + 0.85 * u**1.4)
    return finish(
        normalize(
            mix(
                (normalize(noise_burst(0.25, 1500, 12000, 0.004, 0.05)), 0, 0.7),
                (normalize(noise_burst(0.2, 100, 500, 0.002, 0.04)), 0, 0.6),
                (choir(pitch("D5"), 1.1, 0.02, 0.9), 0, 0.7),
                (choir(pitch("A4"), 1.1, 0.02, 0.9), 0, 0.6),
                (g, 0, 0.3),
                *p
            )
        ),
        -4.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/umbra-cast", "Whispers and dark strings", seeds=[3330900323])
def magic_umbra_cast():
    d = 1.2
    w = normalize(filtered(white_noise(d), "band", [900, 2600])) * flicker(d, 7, 1.6)
    p = [(strings(pitch(n), d, 0.9, 0.05) * swell_curve(d, 1.1, 0.05), 0, 0.8) for n in ("D2", "Eb2", "A2")]
    return finish(
        normalize(
            mix(
                (w * swell_curve(d, 1.0), 0, 0.4),
                (normalize(swept_noise(d, 900 - 650 * times(d) / d, 1.3)) * swell_curve(d, 1.2), 0, 0.6),
                *p
            )
        ),
        -6.0,
        0.14,
        0.7,
        low=0.75,
    )


@sound("magic/umbra-hit", "Dark implosion", seeds=[1599164165])
def magic_umbra_hit():
    d = 1.6
    suck = normalize(swept_noise(0.16, np.linspace(300, 2200, int(SAMPLE_RATE * 0.16)), 1.4) * rise_curve(0.16, 2))
    return finish(
        normalize(
            mix(
                (suck, 0, 0.7),
                (normalize(noise_burst(0.6, 40, 240, 0.003, 0.13)), 0.16, 1.6),
                (normalize(swept_noise(d, 120 + 800 * np.exp(-times(d) / 0.2), 1.1) * decay(d, 0.35)), 0.16, 0.9),
                *[(choir(pitch(n), 1.4, 0.03, 1.1), 0.16, 0.5) for n in ("D3", "Eb3", "Ab3")],
                (normalize(filtered(white_noise(d), "band", [900, 2400])) * flicker(d, 8, 1.6) * decay(d, 0.4), 0.16, 0.2)
            )
        ),
        -3.0,
        0.14,
        0.7,
        drive=0.4,
        low=0.75,
    )


@sound("magic/geo-cast", "Rock grinds on rock", seeds=[1879199276])
def magic_geo_cast():
    d = 1.15
    return finish(
        mix(
            (rumble(d) * swell_curve(d, 0.9), 0, 1),
            (normalize(grind(d, 140, 1100) * swell_curve(d, 1.0)), 0, 0.75),
            (normalize(grind(d, 1800, 6500, 45) * swell_curve(d, 1.2)), 0, 0.22),
        ),
        -6,
        0.12,
        0.6,
        drive=0.5,
        low=0.5,
    )


@sound("magic/geo-hit", "Rockfall", seeds=[138815142])
def magic_geo_hit():
    d = 1.6
    hits = [
        (thwack(0.5, 5000 * lib.rng.uniform(0.8, 1.2), 130, 0.03, 0.09), x, g)
        for x, g in ((0, 1.0), (0.09, 0.6), (0.21, 0.75), (0.36, 0.45), (0.55, 0.3))
    ]
    return finish(
        mix(
            *hits,
            (rumble(d, 9) * decay(d, 0.45, 0.01), 0, 1.0),
            (normalize(grind(d, 300, 3500, 42) * decay(d, 0.32, 0.03)), 0.04, 0.45),
            (debris(d, 75, 1.2), 0.1, 0.14)
        ),
        -2.5,
        0.14,
        0.8,
        drive=1.4,
        low=0.8,
    )


@sound("magic/dendro-cast", "Vines grow and stretch", seeds=[3846475579])
def magic_dendro_cast():
    d = 1.2
    return finish(
        mix(
            (foliage(d, 6) * swell_curve(d, 1.0, 0.2), 0, 0.6),
            (vine(d, 240, 900) * swell_curve(d, 0.9, 0.15), 0, 0.8),
            (vine(0.8, 420, 1500) * swell_curve(0.8, 1.0, 0.15), 0.4, 0.45),
        ),
        -7,
        0.12,
        0.6,
        low=0.9,
    )


@sound("magic/dendro-hit", "A vine lashes, leaves scatter", seeds=[3627956605])
def magic_dendro_hit():
    d = 1.2
    return finish(
        mix((whip(), 0, 0.8), (thwack(0.3, 7500, 200, 0.016, 0.035), 0.13, 0.9), (foliage(d, 8) * decay(d, 0.24, 0.012), 0.13, 0.75)),
        -3.5,
        0.12,
        0.6,
        drive=0.5,
        low=0.85,
    )


@sound("staff/cast", "Gentle choir with sparkle", seeds=[1381134453])
def staff_cast():
    return finish(
        mix(*choir_pad(("G4", "B4", "D5", "Gb5"), 1.2, 0.8, 0.25, 0.6), (sparkle(1.1, 18, 2500, 7000, 0.6), 0, 0.25)), -9, 0.28, 1.2
    )


@sound("staff/heal", "Warm choir chord", seeds=[1947240230])
def staff_heal():
    return finish(
        mix(
            *choir_pad(("D4", "Gb4", "A4", "D5", "Gb5"), 1.5, 0.12, 1.1, 0.55),
            (long_harp(pitch("D5")), 0, 0.4),
            (long_harp(pitch("A5")), 0.09, 0.4),
            (air_swell(1.1, 900, 4000, 0.2, 0.12, 0.35), 0, 0.2)
        ),
        -6,
        0.28,
        1.3,
    )


@sound("staff/heal-all", "Large choir with bells", seeds=[2591568094])
def staff_heal_all():
    return finish(
        mix(
            *choir_pad(("D3", "A3", "D4", "Gb4", "A4", "D5"), 2.2, 0.5, 1.3, 0.5),
            *arpeggio(("A5", "D6", "Gb6", "A6"), 0.14, lambda f: chime(f, 1.4, 0.4), 0.35, 0.35),
            (air_swell(1.8, 1200, 6000, 0.5, 0.3, 0.5), 0, 0.18)
        ),
        -5,
        0.32,
        1.7,
    )


@sound("status/poison", "Bubbling with a sinking tone", seeds=[3263020272])
def status_poison():
    return finish(
        mix(
            (ooze(0.9, 30, p=0.8), 0, 0.8),
            (glide(0.8, 300, 150, 0.03, 0.35, (1, 0.5, 0.3), 0.03), 0, 0.35),
            (air_swell(0.8, 600, 2600, 0.15, 0.08, 0.3), 0, 0.25),
        ),
        -6,
        0.1,
        0.5,
        low=0.9,
    )


@sound("status/poison-damage", "Heartbeat with bubbling", seeds=[212203726])
def status_poison_damage():
    return finish(mix((deep_heartbeat(1.2), 0, 1), (ooze(0.5, 12, 170, 900, 1.0), 0.05, 0.6)), -5, 0.05, 0.3, low=1)


@sound("status/freeze", "Ice creeps up and locks", seeds=[2225067608])
def status_freeze():
    d = 0.75
    return finish(
        mix(
            (grains(d, 60, ice_chip, lambda u: 0.93 * u**0.5), 0, 0.45),
            (grains(d, 40, lambda: noise_burst(0.01, 1500, 7000, 0.0002, 0.0015), lambda u: 0.93 * u**0.5), 0, 0.7),
            (normalize(noise_burst(0.1, 800, 8000, 0.0003, 0.018)), d - 0.03, 1.0),
            (ring(3900, 0.7, 0.003, 0.16, 0), d - 0.03, 0.3),
        ),
        -5,
        0.15,
        0.7,
    )


@sound("status/paralyze", "Five twitching discharges", seeds=[2478760945])
def status_paralyze():
    return finish(
        mix(
            *[
                (electric_arc(0.12, 110 + 15 * i) * envelope(0.12, 0.002, 0.035), x, 1 - 0.12 * i)
                for i, x in enumerate((0, 0.13, 0.22, 0.38, 0.52))
            ],
            (normalize(noise_burst(0.06, 1200, 11000, 0.0002, 0.01)), 0, 0.8)
        ),
        -6,
        0.06,
        0.3,
    )


@sound("status/blind", "Flash of light, then ringing ears", seeds=[835581323])
def status_blind():
    return finish(
        mix(
            (normalize(noise_burst(0.3, 1500, 12000, 0.004, 0.05)), 0, 0.8),
            *arpeggio(("A6", "D7"), 0.01, lambda f: chime(f, 1.0, 0.2), 0.35),
            (ring(5200, 1.1, 0.05, 0.35, 0), 0.04, 0.3)
        ),
        -7,
        0.15,
        0.7,
    )


@sound("status/fear", "Heartbeat that quickens", seeds=[247760042])
def status_fear():
    return finish(
        mix(
            (deep_heartbeat(), 0, 1),
            (deep_heartbeat(1.04), 0.3, 1),
            (deep_heartbeat(1.08), 0.57, 1),
            (normalize(filtered(white_noise(1.0), "band", [1000, 2800]) * flicker(1.0, 8, 1.6) * bump(1.0, 0.55, 0.3, 0.2)), 0, 0.35),
            (strings(pitch("Db3"), 1.0, 0.6, 0.2), 0, 0.45),
            (strings(pitch("D3"), 1.0, 0.6, 0.2), 0, 0.45),
        ),
        -5,
        0.15,
        0.7,
        low=1,
    )


@sound("status/root", "Vines grow and take hold", seeds=[323781828])
def status_root():
    return finish(
        mix(
            (vine(0.7, 260, 900) * swell_curve(0.7, 0.9, 0.06), 0, 0.8),
            (vine(0.5, 420, 1300) * swell_curve(0.5, 1.0, 0.05), 0.18, 0.5),
            (foliage(0.8, 7) * bump(0.8, 0.5, 0.3, 0.12), 0, 0.45),
            (thwack(0.3, 3500, 150, 0.018, 0.045), 0.66, 1),
        ),
        -5,
        0.1,
        0.5,
        low=0.9,
    )


@sound("status/sleep", "Bells like a music box", seeds=[3533131934])
def status_sleep():
    return finish(
        mix(
            *choir_pad(("G4", "B4", "D5"), 1.7, 0.5, 0.9, 0.5),
            (chime(pitch("D6"), 1.4, 0.4), 0.1, 0.3),
            (chime(pitch("B5"), 1.4, 0.4), 0.45, 0.3),
            (chime(pitch("G5"), 1.4, 0.4), 0.8, 0.3),
            (air_swell(1.6, 300, 1500, 0.7, 0.35, 0.4), 0, 0.25)
        ),
        -9,
        0.28,
        1.3,
    )


@sound("field/burning-start", "Fire spreads slowly", seeds=[2288090969])
def field_burning_start():
    return finish(
        mix(
            (normalize(whoosh(0.9, 0.35, 250, 1900, 0.9, (0.2, 0.25))), 0, 0.9),
            (flame_noise(1.2, 900) * bump(1.2, 0.45, 0.25, 0.35), 0, 0.8),
            (normalize(crackle(1.2, 40) * bump(1.2, 0.6, 0.3, 0.3)), 0, 0.3),
        ),
        -6,
        0.12,
        0.6,
    )


@sound("field/flooded-start", "A wave rolls in", seeds=[930559294])
def field_flooded_start():
    return finish(
        mix(
            (normalize(swept_noise(1.3, 300 + 1500 * bump(1.3, 0.5, 0.25, 0.35), 0.8) * bump(1.3, 0.5, 0.28, 0.35)), 0, 1),
            (grains(1.2, 35, lambda: bubble(350, 1900), lambda u: 0.3 + 0.65 * u), 0, 0.22),
        ),
        -6,
        0.12,
        0.6,
    )


@sound("field/frozen-start", "Frozen at a stroke", seeds=[4206770391])
def field_frozen_start():
    return finish(
        mix(
            (normalize(noise_burst(0.12, 700, 8500, 0.0003, 0.02)), 0, 0.8),
            (normalize(swept_noise(1.1, np.geomspace(2500, 7500, int(SAMPLE_RATE * 1.1)), 2.0) * bump(1.1, 0.35, 0.2, 0.35)), 0, 0.35),
            (grains(0.9, 40, ice_chip, lambda u: 0.9 * u**1.4), 0.02, 0.45),
        ),
        -6,
        0.18,
        0.9,
    )


@sound("field/electrified-start", "Buzzing current", seeds=[2439723917])
def field_electrified_start():
    return finish(
        mix(
            (normalize(noise_burst(0.08, 900, 12000, 0.0002, 0.012)), 0, 0.8),
            (electric_arc(1.2, 95) * np.minimum((1.2 - times(1.2)) / 0.6, 1), 0, 0.7),
            (normalize(filtered(times(1.2) * 100 % 1 - 0.5, "band", [90, 1200])) * np.minimum((1.2 - times(1.2)) / 0.6, 1), 0, 0.3),
        ),
        -7,
        0.06,
        0.3,
    )


@sound("field/light-start", "Choir with sparkle", seeds=[1499887624])
def field_light_start():
    return finish(mix(*choir_pad(("D4", "A4", "D5", "Gb5"), 1.8, 0.5, 1.0, 0.55), (sparkle(1.5, 26, p=0.9), 0.1, 0.22)), -8, 0.28, 1.4)


@sound("field/shadow-start", "Dark choir", seeds=[1357596044])
def field_shadow_start():
    return finish(
        mix(
            *choir_pad(("D3", "Eb3", "Ab3"), 1.8, 0.4, 1.0, 0.6),
            (normalize(noise_burst(1.4, 45, 220, 0.15, 0.4)), 0, 0.7),
            (normalize(swept_noise(1.5, 350 + 500 * bump(1.5, 0.6, 0.3, 0.4), 1.3) * bump(1.5, 0.6, 0.35, 0.4)), 0, 0.45)
        ),
        -7,
        0.28,
        1.4,
        low=0.85,
    )


@sound("field/stone-rise", "Rock grinds upwards and bursts", seeds=[3692537895])
def field_stone_rise():
    return finish(
        mix(
            (rumble(0.9, 10) * swell_curve(0.9, 0.7, 0.05), 0, 0.9),
            (normalize(grind(0.85, 150, 1500) * swell_curve(0.85, 0.7, 0.04)), 0, 0.8),
            (rock_impact(), 0.8, 1.2),
        ),
        -3.5,
        0.12,
        0.7,
        drive=0.8,
        low=0.7,
    )
