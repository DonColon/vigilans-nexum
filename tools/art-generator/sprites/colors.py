"""The colours only units use, and the key colours of the layers. Importing this adds them to COLORS."""

from lib import COLORS, ramp, rgb

OUTLINE = rgb("241b28")

COLORS.update(
    # Hair, skin and cloth
    hbrown=ramp("2b1d1c 4a3026 6b4732 8a6142 a87e56 c49d72"),
    hdbrown=ramp("1f1718 35241f 4c342a 654737 7f5c46 9a7559"),
    hblack=ramp("131219 211f2a 33303e 484556 636074 827f92"),
    hblond=ramp("6e4f2b 9a7439 c39a4e dcb869 ecd18c f7e6b5"),
    horange=ramp("4f2617 7c3d1f a4562c c2733c d8935a e8b283"),
    hgray=ramp("4c4c58 6c6e79 8f9199 b0b2b6 cccfce e4e5e0"),
    skinb=ramp("5a3530 86543f b37a57 cf9b72 e2b78d f0d0ab"),
    skind=ramp("3f2622 643e30 8a5a42 a97555 c08e6b d3a886"),
    skinl=ramp("7a4a44 ab7162 d9a48a f0c7a9 f8dcc4 fdeee0"),
    navy=ramp("12182e 1c2745 293963 3a5084 5570a2 7f98bd"),
    crimson=ramp("30131c 521c28 7a2733 9d3b42 bb5a58 d3857a"),
    bloodred=ramp("3a1016 6b1720 9c2228 bf3a34 d75d4c e88d72"),
    silver=ramp("3a4152 5a6478 8290a3 aab6c3 ccd5da eef2f1"),
    blackarm=ramp("0f0f16 1a1b25 292b38 3c3f4e 565a6a 7b8090"),
    leather=ramp("2c1d1a 472f26 674536 855d46 a2785a bd9773"),
    lightblue=ramp("34506e 4d7093 6c93b4 8fb3cd b2cfde d5e5ea"),
    white=ramp("6b6878 9491a0 bcb9c0 d9d6d6 ebe9e4 faf8f1"),
    forest=ramp("16261f 233b2e 34543d 4a6d4c 678a60 8aa67c"),
    fur=ramp("3a2c26 5c4637 83684f a98d6c c9b08c e2d0b0"),
    star_blue=ramp("1a1a3a 2b2c5c 41458a 6168b0 8f96cf c4c9ea"),
    # Mounts
    wings=ramp("66708c 8d98b2 b6c0d0 d5dce3 ebeff0 fbfcfa"),
    membran=ramp("4a2b2c 7a4539 a3644a c4865f dba87e efcba3"),
    kinshik=ramp("7d6a63 a8928a cfc0b5 e8ddd0 f5efe4 fffdf8"),
    kinshif=ramp("3a1a22 662a30 96403c bd5f4b d98a69 efbb95"),
    kinshi=ramp("6b4a44 9a7263 c49c84 dfc2a6 efdcc3 faf0df"),
    # Elements, and the muted cloth of the mancers
    aero=ramp("24504c 3a7a70 58a592 86c6ae b4dfc9 dcf2e4"),
    electro=ramp("2d2358 4b3a8c 7358bd 9b84db c2b2ee e6dffb"),
    geo=ramp("4a3323 6d4d30 95703f b99355 d2b47c e8d5ab"),
    lux=ramp("847a68 b0a68f d3cab2 e9e3cf f6f2e4 ffffff"),
    copper=ramp("43241f 6e3c2c 9c5a3a c47d50 dfa477 f3cfa6"),
    pelt=ramp("76809a a3adc0 cad1da e2e6e9 f3f4f1 ffffff"),
    soot=ramp("1e1718 33262a 4a3632 63483c 7e604c 9f8066"),
    t_aero=ramp("45635f 63897f 8ab3a3 afd0bd d0e6d3 eef7e8"),
    t_electro=ramp("231f3a 352f56 4b4475 655d94 857eb2 aca6d0"),
    t_hydro=ramp("16303c 214a59 2f6877 448a95 6cadb2 a3d0cd"),
    t_cryo=ramp("344668 48618a 6383aa 83a4c4 a8c4da cfe0ea"),
    t_geo=ramp("3b2f22 584630 796242 9a8058 b9a076 d8c49c"),
    t_dendro=ramp("1f2d1f 314530 486143 63805a 86a077 b0c39d"),
    t_umbra=ramp("1f1b2a 302a3e 453d55 5b526c 776d88 978ea6"),
)


def shifted(name, by):
    """A ramp moved by a hair, so that it occurs nowhere else."""
    return [tuple(max(0, min(255, c + d)) for c, d in zip(color, by)) for color in COLORS[name]]


# Key colours: the game finds them in the layers and swaps them for the team's and the unit's own.
COLORS["team"] = shifted("blue", (1, 2, 1))
COLORS["team2"] = shifted("navy", (2, 1, 2))
COLORS["skin_tone"] = shifted("skin", (1, -1, 2))
