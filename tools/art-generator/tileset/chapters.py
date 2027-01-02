"""The maps the chapters are fought on. Unlike the samples in demos.py their terrain is game design:
moving an obstacle inside a battle's area changes the fight, see wiki/design/levels/ and test/game/campaign/Level01.spec.ts.
"""

from atlas import PLACES, tile_index
from maps import Map

COBBLES = [f"cobble{i}" for i in range(6)]
GRASS = ["grass0", "grass1", "grass2", "grass3"]
LEVEL_01 = "design/levels/Level-01-Every-End.md"


def market_square(lay_out=Map, name="market_square", title="Bellum – market square", tint=(255, 244, 222)):
    """Fights 1 and 2. The battle takes columns and rows 7 to 23, everything around it is backdrop."""
    m = lay_out(name, 31, 31, COBBLES, title, tint, LEVEL_01)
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


def bellum_burning_streets():
    """No battle, only a scene: the way from the market to the orphanage. Two streets, joined by two alleys,
    and each street is blocked once, so the children have to change over and back."""
    m = Map(
        "bellum_burning_streets",
        46,
        20,
        ["cobble0", "cobble1", "cobble_moss0", "cobble2", "cobble_moss1"],
        "Bellum – the burning streets",
        (214, 176, 178),
        LEVEL_01,
    )
    chimney = lambda i: [("chimney", i, 0)]  # noqa: E731
    # north of the upper street
    for n, (x, w) in enumerate(((0, 6), (6, 5), (11, 7), (18, 6), (24, 6), (30, 5), (35, 6), (41, 5))):
        m.house("ruin" if n % 2 else "bellumalt" if n % 4 else "bellum", x, 0, w, 2, 2, 1 + n % 3, extras=chimney(1 + n % 3))
    # between the streets, with the alleys at 13 to 15 and 30 to 32
    for n, (x, w) in enumerate(((0, 6), (6, 7), (16, 7), (23, 7), (33, 6), (39, 7))):
        m.house("bellum" if n in (0, 4) else "ruin" if n % 2 else "bellumalt", x, 8, w, 2, 2, 2 + n % 3, extras=chimney(1 + n % 4))
    # south of the lower street
    for n, (x, w) in enumerate(((0, 7), (7, 6), (13, 7), (20, 6), (26, 7), (33, 6), (39, 7))):
        m.house("ruin" if n % 2 == 0 else "bellumalt", x, 16, w, 2, 2, 2 + n % 3, extras=chimney(1 + n % 3))
    # the lower street is buried under a house, the upper one closed by burning carts
    for y in (12, 13, 14, 15):
        for x in (18, 19, 20):
            m.obj(["rubble_dark", "wreckage", "rubble_cobble"], x, y)
    for x, y in ((36, 5), (36, 7)):
        m.obj("cart", x, y)
    m.obj("barrels", 38, 5)
    for n, x, y in (
        ("rubble_cobble", 5, 14),
        ("crates", 8, 12),
        ("rubble_dark", 11, 15),
        ("wreckage", 23, 7),
        ("rubble_cobble", 27, 4),
        ("rubble_dark", 14, 9),
        ("cart_empty", 3, 4),
        ("sacks", 33, 15),
        ("rubble_cobble", 38, 14),
        ("rubble_dark", 31, 10),
    ):
        m.obj(n, x, y)
    fires = (
        # what blocks the way
        *((19, y) for y in (12, 13, 14, 15)),
        *((36, y) for y in (4, 5, 6, 7)),
        (18, 13),
        (20, 14),
        (37, 5),
        (37, 7),
        # the houses
        *((2, 1), (4, 3), (7, 0), (9, 2), (12, 1), (16, 3), (19, 0), (22, 2), (25, 1), (28, 3), (32, 0), (33, 2), (37, 1), (40, 3), (43, 0), (44, 2)),
        *((1, 9), (4, 8), (8, 9), (11, 11), (17, 8), (21, 10), (20, 9), (24, 9), (28, 8), (26, 11), (34, 9), (37, 11), (41, 8), (44, 10)),
        *((3, 17), (5, 16), (9, 18), (14, 16), (17, 17), (22, 18), (24, 16), (28, 17), (31, 16), (35, 18), (40, 17), (43, 16)),
        # the streets, by their edges
        *((6, 15), (10, 12), (24, 4), (18, 7), (27, 7), (42, 15), (35, 12), (1, 7)),
    )
    for x, y in fires:
        m.obj("blaze", x, y)
        m.light(x, y, 2.4, (255, 150, 70), 0.22, 0.45)
    return m


class Ruined(Map):
    """Lays a place out as it is after the war: the houses burnt out, the stalls in pieces, the trees bare."""

    REMAINS = ["rubble_dark", "wreckage", "rubble_cobble"]
    GONE = {"street_lantern": None, "cart": "wreckage", "cart_empty": "wreckage"}

    def house(self, style, x, y, w, roof=2, storeys=2, door=None, arcade=(), extras=()):
        kept = [(name, i, j) for name, i, j in extras if name in ("chimney", "dormer")]
        super().house("ruin", x, y, w, roof, storeys, door, arcade, kept)

    def tree(self, names, x, y):
        super().tree("tree_burnt" if (x + y) % 2 else "tree_dead", x, y)

    def obj(self, names, x, y):
        name = names if isinstance(names, str) else names[0]
        if name.startswith("market_stall"):
            for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
                super().obj(self.REMAINS[(x + i + 2 * (y + j)) % 3], x + i, y + j)
        elif name.startswith("tree_small"):
            super().obj("stump", x, y)
        elif name.startswith("bush"):
            super().obj("bush_dry0" if "bush_dry0" in PLACES else "bush_dry", x, y)
        elif name in self.GONE:
            if self.GONE[name]:
                super().obj(self.GONE[name], x, y)
        elif name in ("crates", "barrels", "barrel", "amphorae", "fruit_crate", "crate", "sacks"):
            super().obj(self.REMAINS[(x + y) % 3], x, y)
        else:
            super().obj(names, x, y)


def bellum_ruins():
    """No battle, only a scene: the market square on the morning after."""
    m = market_square(Ruined, "bellum_ruins", "Bellum – the morning after", (226, 220, 232))
    park = [(x, y) for y in range(12, 19) for x in range(12, 19) if abs(x - 15) + abs(y - 15) < 5]
    m.autotile("scorch", park)
    for x, y in ((11, 11), (20, 14), (9, 15), (22, 19), (13, 10), (18, 23), (12, 24), (10, 6)):
        m.obj(Ruined.REMAINS[(x + y) % 3], x, y)
    for x, y in ((3, 2), (28, 8), (12, 4), (26, 24)):
        m.obj("blaze", x, y)
        m.light(x, y, 2.4, (255, 150, 70), 0.3, 0.45)
    return m


def bellum_bunker():
    """No battle, only a scene: one of the old bunkers under the town, where the orphans wait for the morning."""
    m = Map("bellum_bunker", 29, 17, [f"darkfloor{i}" for i in range(4)], "Bellum – a bunker under the town", (120, 118, 146), LEVEL_01)
    room = m.cells((7, 5, 21, 12), (9, 13, 19, 13))
    solid = m.cells((0, 0, 28, 16)) - room
    m.autotile("crown_dark", solid)
    for x in range(7, 22):
        part = "_doorway" if x == 14 else "_holder" if x in (10, 18) else "_crack" if x in (8, 16) else ""
        m.put(x, 5, tile_index(f"inner_wall_dark{part}"))
        if part == "_holder":
            m.obj("torch", x, 5)
            m.light(x, 5.4, 4.6, (255, 170, 90), 0.85, 0.3)
    for n, x, y in (
        ("bed", 7, 7),
        ("bed", 7, 10),
        ("bed", 21, 7),
        ("crates", 19, 6),
        ("barrels", 8, 6),
        ("sacks", 20, 11),
        ("crate", 9, 13),
        ("pillar_dark_broken", 11, 6),
        ("straw_bale", 21, 12),
    ):
        m.obj(n, x, y)
    m.obj("campfire", 14, 11)
    m.light(14, 11, 4.2, (255, 160, 80), 0.8, 0.45)
    return m


CHAPTERS = [market_square, bellum_orphanage_war, bellum_burning_streets, bellum_bunker, bellum_ruins]
