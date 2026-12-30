"""The maps the chapters are fought on. Unlike the samples in demos.py their terrain is game design:
moving an obstacle inside a battle's area changes the fight, see wiki/design/levels/ and test/game/campaign/Level01.spec.ts.
"""

from maps import Map

COBBLES = [f"cobble{i}" for i in range(6)]
GRASS = ["grass0", "grass1", "grass2", "grass3"]
LEVEL_01 = "design/levels/Level-01-Every-End.md"


def market_square():
    """Fights 1 and 2. The battle takes columns and rows 7 to 23, everything around it is backdrop."""
    m = Map("market_square", 31, 31, COBBLES, "Bellum – market square", (255, 244, 222), LEVEL_01)
    # town hall, its door above the leader's tile
    m.house(
        "bellum",
        10,
        1,
        11,
        3,
        3,
        5,
        arcade=(1, 2, 3, 7, 8, 9),
        extras=[("banner", 3, 4), ("banner", 7, 4), ("dormer", 2, 1), ("dormer", 8, 1), ("chimney", 5, 0)],
    )
    for x in (9, 21):
        for y in (2, 4, 6):
            m.tree("cypress", x, y)
    # west side
    m.house("bellum", 0, 0, 4, 2, 2, 2, extras=[("chimney", 1, 0), ("shield_tavern", 3, 3)])
    m.house("bellumalt", 4, 0, 3, 2, 2, 1, extras=[("dormer", 1, 0)])
    m.house("bellumalt", 0, 6, 3, 2, 2, 1, extras=[("dormer", 1, 0)])
    m.house("bellum", 3, 6, 3, 2, 2, 1, extras=[("chimney", 2, 0), ("shield_wares", 2, 3)])
    m.house("bellum", 0, 10, 6, 2, 2, 4, extras=[("chimney", 1, 0)])
    m.house("bellumalt", 0, 17, 4, 2, 2, 2, extras=[("chimney", 2, 0)])
    m.house("bellum", 4, 17, 2, 2, 2, 0)
    m.house("bellum", 0, 22, 6, 2, 2, 3, extras=[("dormer", 2, 0), ("shield_weapons", 4, 3)])
    # east side
    m.house("bellum", 24, 0, 3, 2, 2, 1, extras=[("dormer", 1, 0)])
    m.house("bellumalt", 27, 0, 4, 2, 2, 1, extras=[("chimney", 2, 0), ("shield_wares", 2, 3)])
    m.house("bellum", 25, 6, 6, 2, 2, 2, extras=[("chimney", 4, 0), ("shield_weapons", 3, 3)])
    m.house("bellumalt", 25, 10, 3, 2, 2, 1, extras=[("chimney", 0, 0)])
    m.house("bellum", 28, 10, 3, 2, 2, 1, extras=[("dormer", 1, 0)])
    m.house("bellum", 25, 17, 2, 2, 2, 1)
    m.house("bellumalt", 27, 17, 4, 2, 2, 1, extras=[("dormer", 2, 0)])
    m.house("bellumalt", 25, 22, 6, 2, 2, 3, extras=[("chimney", 1, 0), ("dormer", 4, 0)])
    # south side, open where the orphans come from
    m.house("bellum", 7, 25, 6, 2, 2, 3, extras=[("chimney", 4, 0)])
    m.house("bellumalt", 18, 25, 6, 2, 2, 2, extras=[("dormer", 1, 0), ("shield_tavern", 4, 3)])
    for x, w, s in ((0, 7, "bellumalt"), (7, 6, "bellum"), (18, 6, "bellum"), (24, 7, "bellumalt")):
        m.house(s, x, 29, w, 2, 0)
    for x, y in ((13, 26), (17, 26)):
        m.obj("street_lantern", x, y - 1)
    # park
    park = m.cells((14, 12, 16, 18), (13, 13, 17, 17), (12, 14, 18, 16))
    m.autotile("grasspatch", park)
    for x, y in ((15, 12), (13, 13), (17, 13), (12, 15), (18, 15), (13, 17), (17, 17), (15, 18)):
        m.obj(["tree_small0", "tree_small1", "tree_small2"], x, y)
    for x, y in ((14, 12), (16, 12), (12, 14), (18, 14), (12, 16), (18, 16), (14, 18), (16, 18)):
        m.obj(["bush0", "bush1"], x, y)
    m.obj("bush0", 15, 15)  # Dardan's cover in the middle of the duel
    # stalls and goods, each block as wide as the battle needs it
    stalls = (
        (8, 8, 0),
        (12, 8, 1),
        (21, 8, 2),
        (8, 12, 3),
        (21, 12, 0),
        (8, 17, 1),
        (21, 17, 3),
        (8, 21, 2),
        (12, 21, 0),
        (19, 21, 1),
        (21, 21, 2),
    )
    for x, y, i in stalls:
        m.obj(f"market_stall{i}", x, y)
    for n, x, y in (
        ("crates", 10, 8),
        ("barrels", 10, 9),
        ("barrel", 20, 8),
        ("amphorae", 20, 9),
        ("cart", 17, 8),
        ("fruit_crate", 18, 9),
        ("crate", 10, 21),
        ("barrels", 10, 22),
        ("crates", 18, 22),
    ):
        m.obj(n, x, y)
    for n, x, y in (
        ("fruit_crate", 9, 24),
        ("crates", 6, 8),
        ("barrel", 6, 9),
        ("sacks", 6, 10),
        ("barrels", 6, 18),
        ("crate", 24, 20),
        ("sacks", 24, 9),
        ("amphorae", 24, 18),
        ("cart_empty", 2, 15),
        ("cart", 27, 15),
    ):
        m.obj(n, x, y)
    return m


# The yard of the third fight, columns 8 to 22 and rows 2 to 12: f burns, everything else is placed below.
YARD = """
..f.f.f.f.f.f..
f..............
f.....f.f......
.f.f...f....f.f
.f.........f...
f..f...f.......
f........f....f
.fff.f....fffff
.fff.ff.f..fff.
f.ffff.........
.f...f...f.....""".split()


def bellum_orphanage_war():
    """Fight 3. The yard and its gate at 15,13 are the battle, the burning town around them is backdrop."""
    m = Map(
        "bellum_orphanage_war",
        31,
        17,
        ["cobble0", "cobble1", "cobble_moss0", "cobble2", "cobble_moss1"],
        "Bellum – the burning orphanage",
        (214, 176, 178),
        LEVEL_01,
    )
    fires = {(8 + x, 2 + y) for y, row in enumerate(YARD) for x, c in enumerate(row) if c == "f"}
    house = m.cells((11, 4, 17, 4), (10, 5, 20, 7))
    m.ground(7, 1, 23, 13, GRASS)
    m.autotile("path", m.cells((15, 8, 15, 14), (14, 11, 14, 12), (14, 8, 16, 8)))
    m.autotile(
        "scorch",
        {(x + dx, y + dy) for x, y in fires for dx, dy in ((0, 0), (1, 0), (0, 1)) if 8 <= x + dx <= 22 and 2 <= y + dy <= 12}
        - {(15, y) for y in range(8, 13)}
        - house,
    )
    # houses behind the yard, then the orphanage with its roof broken in on the right
    m.house("ruin", 10, 0, 5, 2, 1)
    m.house("ruin", 15, 0, 6, 2, 1)
    for x in range(11, 18):
        m.obj("ruin_roof_t" + ("l" if x == 11 else "r" if x == 17 else "m"), x, 4)
    for x in range(10, 21):
        m.obj("ruin_roof_b" + ("l" if x == 10 else "r" if x == 20 else "m"), x, 5)
    for x in range(10, 21):
        e = "l" if x == 10 else "r" if x == 20 else "m"
        m.obj("bellum_window_upper_lit" if x in (12, 14, 16) else "ruin_window_upper" if x in (18, 19) else f"bellum_wall_upper_{e}", x, 6)
        m.obj(
            (
                "bellum_doorway"
                if x == 15
                else "bellum_window_lower" if x in (12, 13) else "ruin_window_lower" if x in (17, 18) else f"bellum_wall_lower_{e}"
            ),
            x,
            7,
        )
        m.obj("shadows_s", x, 8)
    # the wall around the yard, open only at the gate
    m.line("stonewall", m.cells((7, 1, 7, 13), (23, 1, 23, 13), (7, 1, 9, 1), (21, 1, 23, 1), (7, 13, 14, 13), (16, 13, 23, 13)))
    m.obj("well_small", 12, 10)
    m.obj("bush0", 16, 8)
    m.obj("bush1", 18, 10)
    m.obj("cart_empty", 21, 3)
    for x, y in ((9, 9), (11, 11), (19, 9), (20, 10), (21, 9), (10, 9)):
        m.obj(["wreckage", "rubble_dark"], x, y)
    # the town around it
    west = ((0, 0, 6), (0, 5, 6), (0, 10, 6))
    east = ((25, 0, 6), (25, 5, 6), (25, 10, 6))
    for n, (x, y, w) in enumerate(west + east):
        m.house("ruin" if n % 2 else "bellumalt", x, y, w, 2, 2, 2 + n % 3, extras=[("chimney", 1 + n % 3, 0)])
    m.house("ruin", 0, 15, 13, 2, 0)
    m.house("ruin", 18, 15, 13, 2, 0)
    for n, x, y in (
        ("cart", 14, 15),
        ("rubble_cobble", 16, 16),
        ("rubble_cobble", 13, 14),
        ("wreckage", 18, 14),
        ("rubble_dark", 6, 4),
        ("rubble_cobble", 24, 8),
        ("wreckage", 2, 14),
        ("rubble_dark", 27, 4),
        ("rubble_cobble", 4, 9),
    ):
        m.obj(n, x, y)
    town = (
        (1, 1),
        (4, 0),
        (2, 2),
        (5, 3),
        (0, 6),
        (3, 5),
        (4, 7),
        (1, 8),
        (2, 11),
        (5, 10),
        (3, 12),
        (0, 13),
        (26, 0),
        (29, 1),
        (27, 3),
        (30, 2),
        (25, 6),
        (28, 5),
        (30, 7),
        (27, 8),
        (26, 11),
        (29, 10),
        (28, 13),
        (30, 12),
        (3, 15),
        (9, 16),
        (6, 15),
        (20, 15),
        (25, 16),
        (29, 15),
        (14, 15),
        (17, 16),
        (4, 14),
        (24, 4),
        (6, 9),
    )
    for x, y in sorted(fires) + list(town):
        m.obj("blaze", x, y)
        m.light(x, y, 2.4, (255, 150, 70), 0.22, 0.45)
    return m


CHAPTERS = [market_square, bellum_orphanage_war]
