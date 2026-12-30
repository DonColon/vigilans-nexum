"""Elemental reactions. Swirl and crystallize are played over the hit of the element."""

import numpy as np

from lib import (
    SAMPLE_RATE,
    boom,
    bubbles,
    bump,
    chime,
    choir_pad,
    cymbal,
    dark_strings,
    death_bell,
    decay,
    deep_heartbeat,
    electric_arc,
    envelope,
    filtered,
    finish,
    fire_crackle,
    flames,
    flicker,
    foliage,
    glide,
    grind,
    gust,
    hum,
    ice_shards,
    long_harp,
    mix,
    moved_to,
    muffling_noise,
    noise_burst,
    normalize,
    pitch,
    pitch_bend,
    ring,
    rock_impact,
    rumble,
    rush_down,
    rush_up,
    sparkle,
    strings,
    sub_boom,
    swell_curve,
    swept_noise,
    swirl,
    thwack,
    times,
    vine,
    whip,
    whispers,
    white_noise,
    zap,
    sound,
)


@sound("reaction/vaporize", "Hissing steam", seeds=[813604371])
def reaction_vaporize():
    return finish(
        mix(
            (normalize(noise_burst(1.3, 2200, 9500, 0.015, 0.3, 1)), 0, 0.8),
            (normalize(noise_burst(0.5, 150, 1200, 0.003, 0.08)), 0, 0.9),
            (bubbles(0.7, 40, 500, 2400, 1.4), 0, 0.3),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/melt", "Ice cracks, flames break through", seeds=[2183965796])
def reaction_melt():
    return finish(
        mix((ice_shards(0.35, 26, 1.0), 0, 0.4), boom(0.9), (flames(1.2, 0.3), 0.03, 0.8), (bubbles(1.1, 22, 400, 1500, 0.8), 0.25, 0.28)),
        -3.0,
        0.14,
        0.8,
        drive=0.8,
        low=0.8,
    )


@sound("reaction/burn", "Leaves catch fire", seeds=[4115964381])
def reaction_burn():
    return finish(
        mix(
            (foliage(0.5, 9) * bump(0.5, 0.12, 0.06, 0.14), 0, 0.6),
            (flames(1.5, 0.45, 0.18), 0.05, 1.0),
            (fire_crackle(1.5, 90, 0.5), 0.05, 0.5),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/shock-charge", "Current races through water", seeds=[1470595113])
def reaction_shock_charge():
    return finish(
        mix(
            (zap(), 0, 1.0),
            (normalize(noise_burst(0.6, 400, 6000, 0.004, 0.11, 1)), 0, 0.7),
            (electric_arc(1.0, 100) * decay(1.0, 0.28), 0.04, 0.7),
            (bubbles(0.8, 40), 0.03, 0.25),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/freeze", "Water sets and locks", seeds=[1474859763])
def reaction_freeze():
    return finish(
        mix(
            (normalize(noise_burst(0.4, 400, 4500, 0.03, 0.1, 1)), 0, 0.6),
            (ice_shards(0.55, 48, 0.6), 0.1, 0.55),
            (normalize(noise_burst(0.1, 800, 8000, 0.0003, 0.018)), 0.62, 1.0),
            (ring(3700, 0.7, 0.003, 0.16, 0), 0.62, 0.25),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/shock-frost", "Four quick bolts and splinters", seeds=[3829956082])
def reaction_shock_frost():
    return finish(
        mix(*[(zap(0.9), x, g) for x, g in ((0, 1.0), (0.07, 0.6), (0.12, 0.8), (0.2, 0.5))], (ice_shards(0.6, 45, 1.5), 0.02, 0.7)),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/overgrow", "Vines charge up and burst", seeds=[1104010665])
def reaction_overgrow():
    return finish(
        mix(
            (vine(0.5, 260, 1300) * swell_curve(0.5, 1.0, 0.03), 0, 0.6),
            (foliage(0.5, 9) * swell_curve(0.5, 1.0, 0.03), 0, 0.5),
            (electric_arc(0.45, 90) * swell_curve(0.45, 1.5, 0.02), 0.05, 0.3),
            moved_to(boom(1.1), 0.5),
            (zap(), 0.5, 0.7),
            (foliage(0.8, 8) * decay(0.8, 0.18), 0.52, 0.5),
        ),
        -3.0,
        0.14,
        0.8,
        drive=0.9,
        low=0.8,
    )


@sound("reaction/swirl", "Whirl, played over the hit of the element", seeds=[4207506088])
def reaction_swirl():
    return finish(mix((swirl(1.3, 3.5), 0, 1.0), (gust(1.2, 0.35), 0, 0.5)), -4.0, 0.14, 0.8, drive=0.5, low=0.8)


@sound("reaction/crystallize", "Rock turns to crystal", seeds=[3767291041])
def reaction_crystallize():
    return finish(
        mix(
            (normalize(grind(0.45, 200, 1800) * swell_curve(0.45, 0.9, 0.03)), 0, 0.6),
            (ice_shards(0.5, 22, 0.8, 1200, 4500), 0.05, 0.45),
            (normalize(noise_burst(0.12, 300, 3000, 0.0005, 0.02)), 0.45, 0.7),
            (ring(2100, 1.0, 0.003, 0.24, 0), 0.45, 0.35),
            (hum(0.9, pitch("D4"), 0.02, 0.7), 0.45, 0.3),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/snow-shove", "Gust with a dull thump of snow", seeds=[596197975])
def reaction_snow_shove():
    return finish(
        mix(
            (gust(0.9, 0.18, 3200), 0, 1.0),
            (normalize(muffling_noise(0.6, 250 + 1500 * np.exp(-times(0.6) / 0.05)) * envelope(0.6, 0.006, 0.12)), 0.16, 1.0),
            (normalize(filtered(white_noise(0.9), "band", [3500, 9000], 1) * bump(0.9, 0.25, 0.08, 0.25)), 0, 0.35),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/mud", "Thick, deep gurgling", seeds=[2316353290])
def reaction_mud():
    return finish(
        mix(
            (bubbles(1.0, 26, 90, 420, 0.9), 0, 1.0),
            (normalize(noise_burst(0.8, 90, 700, 0.03, 0.16, 1)) * flicker(0.8, 12, 0.9), 0, 0.8),
            (bubbles(0.6, 8, 70, 220), 0.4, 0.7),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.3,
        low=1.0,
    )


@sound("reaction/sandstorm", "Rattling sand in the wind", seeds=[2768828941])
def reaction_sandstorm():
    return finish(
        mix(
            (
                normalize(
                    filtered(white_noise(1.6), "band", [1600, 6500], 1)
                    * flicker(1.6, 30, 0.5)
                    * flicker(1.6, 4, 0.6)
                    * np.sin(np.pi * times(1.6) / 1.6)
                ),
                0,
                0.7,
            ),
            (gust(1.5, 0.6, 1500), 0, 0.8),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/chain-frost", "Lightning jumps five times", seeds=[2128006553])
def reaction_chain_frost():
    return finish(
        mix(
            *[(zap(), x, 1 - 0.12 * i) for i, x in enumerate((0, 0.17, 0.31, 0.42, 0.51))],
            *[(ice_shards(0.25, 8, 1.2), x + 0.01, 0.5) for x in (0, 0.17, 0.31, 0.42, 0.51)]
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/vine-net", "Three vines pull tight", seeds=[1188325986])
def reaction_vine_net():
    return finish(
        mix(
            (vine(0.5, 300, 1200), 0, 0.5),
            (vine(0.45, 420, 1600), 0.14, 0.5),
            (vine(0.4, 380, 1900), 0.27, 0.5),
            (foliage(0.8, 9) * bump(0.8, 0.4, 0.2, 0.12), 0, 0.45),
            (whip(), 0.42, 0.6),
            (thwack(0.3, 4000, 170, 0.018, 0.045), 0.55, 0.9),
        ),
        -4.0,
        0.14,
        0.8,
        drive=0.5,
        low=0.8,
    )


@sound("reaction/sunfire", "Choir, then a vast flame", seeds=[343839230])
def reaction_sunfire():
    return finish(
        mix(
            *choir_pad(("D4", "A4", "D5", "Gb5"), 1.8, 0.1, 1.3, 0.6),
            (rush_up(0.3, 500, 5000), 0, 0.4),
            moved_to(boom(1.2, 0.2), 0.3),
            (flames(1.6, 0.45, 0.03, 1200), 0.3, 1.1),
            (fire_crackle(1.4, 60, 0.4), 0.35, 0.3)
        ),
        -2.5,
        0.24,
        1.4,
        drive=0.9,
        low=0.75,
    )


@sound("reaction/rainbow", "Seven bells, then a dazzling flash", seeds=[399761340])
def reaction_rainbow():
    return finish(
        mix(
            *[(chime(pitch(n), 1.0, 0.24), i * 0.06, 0.4) for i, n in enumerate(("D5", "E5", "Gb5", "A5", "B5", "D6", "E6"))],
            (bubbles(0.7, 30, 600, 2400), 0, 0.22),
            (ring(5200, 0.8, 0.03, 0.22, 0), 0.42, 0.22),
            (normalize(noise_burst(0.3, 1500, 11000, 0.004, 0.05)), 0.42, 0.4)
        ),
        -6.0,
        0.24,
        1.2,
        drive=0,
        low=0.8,
    )


@sound("reaction/light-crystal", "Crystals grow and glow", seeds=[1048163561])
def reaction_light_crystal():
    return finish(
        mix(
            (ice_shards(0.6, 32, 0.8), 0, 0.4),
            *[(chime(pitch(n), 1.4, 0.4), 0.4, 0.35) for n in ("D5", "A5", "D6", "Gb6")],
            (hum(1.0, pitch("D4"), 0.05, 0.8), 0.4, 0.35)
        ),
        -6.0,
        0.22,
        1.2,
        drive=0,
        low=0.8,
    )


@sound("reaction/ray-shock", "Laser beam", seeds=[362305221])
def reaction_ray_shock():
    return finish(
        mix(
            (rush_up(0.18, 900, 7000), 0, 0.4),
            (glide(0.5, 2600, 240, 0.001, 0.25, (1, 0.7, 0.5, 0.4, 0.3)), 0.18, 0.6),
            (zap(), 0.18, 1.0),
            (electric_arc(0.7, 130) * decay(0.7, 0.18), 0.2, 0.6),
            (normalize(noise_burst(0.4, 80, 500, 0.001, 0.06)), 0.18, 0.8),
        ),
        -3.5,
        0.12,
        0.7,
        drive=0.8,
        low=0.8,
    )


@sound("reaction/blinding-vortex", "Sparkling whirl with a flash", seeds=[3155445379])
def reaction_blinding_vortex():
    return finish(
        mix(
            (swirl(1.2, 4.5, 700, 4200), 0, 0.8),
            (sparkle(1.1, 30), 0, 0.3),
            (normalize(noise_burst(0.35, 1500, 11000, 0.004, 0.06)), 0.5, 0.6),
            (ring(4700, 0.8, 0.01, 0.2, 0), 0.5, 0.2),
        ),
        -5.0,
        0.2,
        1.0,
        drive=0,
        low=0.8,
    )


@sound("reaction/light-pillar", "Rock rises, a choir sets in", seeds=[2117286890])
def reaction_light_pillar():
    return finish(
        mix(
            (normalize(grind(0.5, 150, 1600) * swell_curve(0.5, 0.8, 0.03)), 0, 0.6),
            (rock_impact(0.7), 0.48, 0.7),
            *choir_pad(("D4", "A4", "D5", "Gb5"), 1.8, 0.08, 1.3, 0.6, 0.48),
            (chime(pitch("D6"), 1.4, 0.4), 0.5, 0.35)
        ),
        -4.0,
        0.24,
        1.3,
        drive=0.4,
        low=0.8,
    )


@sound("reaction/holy-bloom", "Petals open, a harp rises", seeds=[1882412122])
def reaction_holy_bloom():
    return finish(
        mix(
            (foliage(1.0, 6) * bump(1.0, 0.35, 0.2, 0.25), 0, 0.5),
            *[(long_harp(pitch(n)), 0.1 + i * 0.08, 0.45) for i, n in enumerate(("D5", "Gb5", "A5", "D6"))],
            *choir_pad(("D4", "A4", "Gb5"), 1.6, 0.25, 1.0, 0.45, 0.2)
        ),
        -6.0,
        0.24,
        1.2,
        drive=0,
        low=0.8,
    )


@sound("reaction/shadow-burn", "Muffled, dark flame", seeds=[1099975553])
def reaction_shadow_burn():
    return finish(
        mix(
            (normalize(filtered(flames(1.5, 0.45, 0.05, 600), "low", 1600)), 0, 1.0),
            *dark_strings(("D3", "Eb3"), 1.4),
            (whispers(1.4), 0, 0.35),
            (fire_crackle(1.2, 30, 0.4), 0, 0.2)
        ),
        -4.0,
        0.2,
        1.1,
        drive=0.6,
        low=0.9,
    )


@sound("reaction/dark-flood", "Black wave with a choir", seeds=[1267501869])
def reaction_dark_flood():
    return finish(
        mix(
            (normalize(swept_noise(1.5, 200 + 750 * bump(1.5, 0.5, 0.25, 0.35), 0.8) * bump(1.5, 0.5, 0.25, 0.4)), 0, 1.0),
            (bubbles(1.2, 24, 140, 700), 0.1, 0.35),
            *choir_pad(("D3", "Ab3"), 1.7, 0.3, 1.0, 0.5)
        ),
        -4.0,
        0.22,
        1.2,
        drive=0.3,
        low=0.95,
    )


@sound("reaction/grave-frost", "Ice and a deep bell", seeds=[337468061])
def reaction_grave_frost():
    return finish(
        mix(
            (ice_shards(0.7, 40, 0.6, 1200, 5000), 0, 0.45),
            (normalize(noise_burst(0.12, 500, 6000, 0.0003, 0.02)), 0.7, 0.9),
            (death_bell(92.5, 2.0), 0.7, 0.8),
            (sub_boom(1.0, ta=0.18), 0.7, 0.8),
        ),
        -4.0,
        0.28,
        1.7,
        drive=0.2,
        low=0.55,
    )


@sound("reaction/shadow-charge", "Dark chain lightning", seeds=[2276472132])
def reaction_shadow_charge():
    return finish(
        mix(
            (rush_down(0.4, 2200, 250, 0.2), 0, 0.5),
            *[(normalize(filtered(zap(), "low", 4500)), x, 0.9 - 0.1 * i) for i, x in enumerate((0.18, 0.3, 0.4, 0.56))],
            *dark_strings(("D3", "Eb3"), 1.2, 0.05, 0.9, 0.4, 0.18),
            (sub_boom(0.8, ta=0.14), 0.18, 0.6)
        ),
        -4.0,
        0.16,
        0.9,
        drive=0.6,
        low=0.9,
    )


@sound("reaction/nightmare-storm", "Howling wind and whispers", seeds=[1876391702])
def reaction_nightmare_storm():
    return finish(
        mix(
            (
                normalize(
                    swept_noise(1.8, 450 + 350 * np.sin(2 * np.pi * 1.4 * times(1.8)) + 500 * bump(1.8, 0.9, 0.4, 0.4), 4.0)
                    * np.sin(np.pi * times(1.8) / 1.8)
                ),
                0,
                0.6,
            ),
            (gust(1.7, 0.6, 1400), 0, 0.6),
            (whispers(1.7), 0, 0.6),
            *[(strings(pitch(n), 1.7, 0.6, 0.7) * (1 + 0.5 * np.sin(2 * np.pi * 9 * times(1.7))), 0, 0.4) for n in ("Eb4", "A4")]
        ),
        -4.5,
        0.26,
        1.4,
        drive=0.2,
        low=0.9,
    )


@sound("reaction/shadow-monolith", "A pillar breaks out, dark choir", seeds=[3382752062])
def reaction_shadow_monolith():
    return finish(
        mix(
            (rumble(0.7, 9) * swell_curve(0.7, 0.8, 0.04), 0, 0.8),
            (normalize(grind(0.65, 120, 1000) * swell_curve(0.65, 0.8, 0.04)), 0, 0.6),
            (rock_impact(), 0.66, 1.0),
            *choir_pad(("D3", "Eb3", "Ab3"), 1.8, 0.04, 1.4, 0.6, 0.66)
        ),
        -3.5,
        0.24,
        1.4,
        drive=0.7,
        low=0.85,
    )


@sound("reaction/soul-eater", "Suction, then a heavy heartbeat", seeds=[2950049734])
def reaction_soul_eater():
    return finish(
        mix(
            (normalize(swept_noise(0.7, np.geomspace(2600, 280, int(SAMPLE_RATE * 0.7)), 1.5) * swell_curve(0.7, 1.4, 0.04)), 0, 0.7),
            (whispers(1.1), 0, 0.5),
            (deep_heartbeat(0.85), 0.68, 1.1),
            (pitch_bend(pitch("D5"), pitch("Ab4"), 1.0, 0.05, 0.5), 0.15, 0.25),
            (vine(0.6, 900, 260), 0.1, 0.35),
        ),
        -4.5,
        0.24,
        1.3,
        drive=0.2,
        low=0.95,
    )


@sound("reaction/dissolution", "Light rises, dark falls, silence, explosion", seeds=[681842698])
def reaction_dissolution():
    return finish(
        mix(
            *choir_pad(("D5", "A5"), 0.75, 0.6, 0.02, 0.5),
            *dark_strings(("D3", "Eb3"), 0.75, 0.6, 0.02, 0.6),
            (rush_up(0.72, 400, 6500, 1.8), 0, 0.5),
            (normalize(swept_noise(0.72, np.geomspace(1500, 120, int(SAMPLE_RATE * 0.72)), 1.2) * swell_curve(0.72, 1.6, 0.02)), 0, 0.5),
            moved_to(boom(1.6, 0.28), 0.9),
            (normalize(noise_burst(0.6, 900, 12000, 0.0005, 0.12)), 0.9, 0.8),
            (cymbal(1.8, 0.004, 0.45), 0.9, 0.35)
        ),
        -1.8,
        0.28,
        1.7,
        drive=1.1,
        low=0.8,
    )


@sound("reaction/conflagration", "Wind, steam, a giant fire", seeds=[1207456462])
def reaction_conflagration():
    return finish(
        mix(
            (gust(1.0, 0.4, 3200), 0, 0.7),
            (normalize(noise_burst(1.4, 2200, 9000, 0.02, 0.3, 1)), 0.35, 0.4),
            moved_to(boom(1.4, 0.24), 0.42),
            (flames(2.0, 0.6, 0.03, 1300), 0.42, 1.2),
            (fire_crackle(1.8, 80, 0.6), 0.45, 0.4),
        ),
        -2.0,
        0.2,
        1.4,
        drive=1.1,
        low=0.8,
    )


@sound("reaction/ice-storm", "Blizzard with lightning", seeds=[3482045864])
def reaction_ice_storm():
    return finish(
        mix(
            (gust(1.9, 0.6, 3400), 0, 0.9),
            (swirl(1.8, 3.5, 900, 4200), 0, 0.45),
            (ice_shards(1.7, 90, 0.9), 0, 0.45),
            *[(zap(), x, g) for x, g in ((0.5, 1.0), (0.78, 0.7), (0.95, 0.85), (1.3, 0.6))],
            (sub_boom(1.0, ta=0.2), 0.5, 0.7)
        ),
        -2.5,
        0.2,
        1.3,
        drive=0.7,
        low=0.85,
    )


@sound("reaction/volcanic-eruption", "Quake, eruption, falling lava", seeds=[160726371])
def reaction_volcanic_eruption():
    return finish(
        mix(
            (rumble(1.0, 10) * swell_curve(1.0, 1.2, 0.03), 0, 1.0),
            (normalize(grind(0.9, 120, 1200) * swell_curve(0.9, 1.3, 0.03)), 0.05, 0.5),
            moved_to(boom(1.6, 0.3), 0.95),
            (rock_impact(1.2), 0.95, 1.0),
            (flames(1.8, 0.55, 0.03, 900), 0.98, 1.0),
            *[(thwack(0.5, 3500, 110, 0.03, 0.09), x, g) for x, g in ((1.3, 0.5), (1.52, 0.4), (1.8, 0.3))]
        ),
        -1.6,
        0.2,
        1.5,
        drive=1.4,
        low=0.8,
    )


@sound("reaction/biocontamination", "Bubbles, charges up, bursts", seeds=[3358732022])
def reaction_biocontamination():
    return finish(
        mix(
            (bubbles(0.75, 34, 140, 900, 0.7), 0, 0.7),
            (electric_arc(0.7, 85) * swell_curve(0.7, 1.4, 0.02), 0, 0.35),
            (vine(0.7, 220, 1100) * swell_curve(0.7, 1.0, 0.03), 0, 0.4),
            moved_to(boom(1.3, 0.18), 0.74),
            (normalize(noise_burst(0.8, 200, 2600, 0.004, 0.14, 1)), 0.74, 0.8),
            (bubbles(0.9, 36, 150, 1100, 1.4), 0.76, 0.5),
            (zap(), 0.74, 0.7),
        ),
        -2.5,
        0.14,
        0.9,
        drive=1.0,
        low=0.9,
    )


@sound("reaction/holy-ice-field", "Ice spreads, choir and bells", seeds=[4244476830])
def reaction_holy_ice_field():
    return finish(
        mix(
            (ice_shards(1.0, 55, 0.8), 0, 0.35),
            *choir_pad(("D4", "A4", "D5", "Gb5"), 2.2, 0.5, 1.4, 0.6),
            *[(chime(pitch(n), 1.6, 0.45), 0.45 + i * 0.1, 0.32) for i, n in enumerate(("A5", "D6", "Gb6", "A6"))]
        ),
        -5.0,
        0.28,
        1.6,
        drive=0,
        low=0.9,
    )


@sound("reaction/dark-firestorm", "Dark explosion with lightning", seeds=[2896439358])
def reaction_dark_firestorm():
    return finish(
        mix(
            (rush_down(0.5, 2500, 200, 0.25), 0, 0.5),
            *dark_strings(("D3", "Eb3", "A3"), 2.0, 0.3, 1.0, 0.5),
            moved_to(boom(1.5, 0.26), 0.45),
            (normalize(filtered(flames(1.9, 0.6, 0.03, 800), "low", 2600)), 0.45, 1.1),
            *[(zap(), x, g) for x, g in ((0.45, 0.9), (0.75, 0.6), (1.05, 0.7))],
            (whispers(1.8), 0.2, 0.3)
        ),
        -2.0,
        0.24,
        1.5,
        drive=1.1,
        low=0.85,
    )


@sound("reaction/whirl-of-life", "Wind of petals with harp and choir", seeds=[508434075])
def reaction_whirl_of_life():
    return finish(
        mix(
            (swirl(1.8, 3.0, 400, 2400), 0, 0.5),
            (foliage(1.7, 6) * np.sin(np.pi * times(1.7) / 1.7), 0, 0.4),
            *[(long_harp(pitch(n)), 0.15 + i * 0.11, 0.42) for i, n in enumerate(("D5", "E5", "Gb5", "A5", "B5", "D6"))],
            *choir_pad(("D4", "A4", "D5", "Gb5"), 2.0, 0.5, 1.2, 0.5, 0.3)
        ),
        -5.0,
        0.26,
        1.5,
        drive=0,
        low=0.9,
    )


@sound("reaction/death-frost", "Everything sets, a deep bell", seeds=[2663428067])
def reaction_death_frost():
    return finish(
        mix(
            (rumble(1.0, 8) * swell_curve(1.0, 1.0, 0.03), 0, 0.7),
            (ice_shards(0.95, 60, 0.6, 1000, 4500), 0, 0.45),
            (normalize(noise_burst(0.15, 400, 6000, 0.0003, 0.025)), 1.0, 1.0),
            (rock_impact(0.8), 1.0, 0.7),
            (death_bell(82.0, 2.4), 1.0, 0.8),
            *choir_pad(("D3", "Ab3"), 2.2, 0.03, 1.8, 0.5, 1.0)
        ),
        -3.0,
        0.3,
        1.9,
        drive=0.5,
        low=0.5,
    )
