"""What happens in the cutscenes and nowhere in a battle."""

import numpy as np

import lib
from lib import boom, debris, decay, finish, mix, moved_to, rumble, sound, sub_boom, swell_curve


@sound("scene/rumble", "Distant rumble, the ground begins to tremble", seeds=[2071560418])
def scene_rumble():
    d = 2.4
    return finish(mix((rumble(d, 8) * swell_curve(d, 0.7, 1.2), 0, 1.0), (sub_boom(1.6, 0.05, 0.5, 90), 0.5, 0.5)), -9, 0.3, 1.6, low=0.9)


@sound("scene/explosion", "Explosion somewhere in the town", seeds=[918273645, 1837465920, 3141592653])
def scene_explosion():
    d = 2.2
    near = lib.rng.uniform(0.8, 1.1)
    return finish(
        mix(
            boom(near, 0.3),
            moved_to(boom(0.35, 0.2), lib.rng.uniform(0.12, 0.22)),
            (rumble(d, 9) * decay(d, 0.6, 0.02), 0.02, 0.9),
            (debris(d, 26, 1.4) * np.linspace(1, 0, int(lib.SAMPLE_RATE * d)), 0.25, 0.22),
        ),
        -3,
        0.3,
        1.6,
        drive=0.6,
        low=0.5,
    )
