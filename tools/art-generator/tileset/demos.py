"""Sample maps that show what the tileset can do. They are not in the game."""

from atlas import tile_index
from maps import Map

GRASS = ["grass0", "grass1", "grass2", "grass0", "grass1", "grass3", "grass4", "grass5"]
COBBLES = [f"cobble{i}" for i in range(6)]


def bellum():
    m = Map("bellum_marketplace", 28, 20, COBBLES, "Bellum – Marketplace", (255, 244, 222))
    m.house("bellum", 0, 0, 5, 2, 2, 2, extras=[("chimney", 1, 0), ("shield_tavern", 4, 3)])
    m.house("bellumalt", 5, 0, 3, 2, 2, 1, extras=[("dormer", 1, 0)])
    m.obj("dome_bellum", 12, -2)
    m.house("bellum", 9, 1, 10, 1, 3, None, arcade=(1, 2, 3, 6, 7, 8), extras=[("gate", 4, 3), ("banner", 1, 2), ("banner", 8, 2)])
    m.house("bellumalt", 20, 0, 4, 2, 2, 1, extras=[("chimney", 2, 0), ("shield_wares", 2, 3)])
    m.house("bellum", 24, 0, 4, 2, 2, 2, extras=[("dormer", 1, 0)])
    m.house("bellum", 0, 6, 3, 3, 2, 1, extras=[("chimney", 0, 1)])
    m.house("bellumalt", 0, 12, 4, 2, 2, 2)
    m.house("bellum", 24, 6, 4, 3, 2, 1, extras=[("chimney", 2, 1), ("shield_weapons", 2, 4)])
    m.house("bellumalt", 25, 12, 3, 2, 2, 1)
    m.house("bellum", 0, 18, 7, 2, 1)
    m.house("bellumalt", 9, 18, 4, 2, 1)
    m.house("bellum", 17, 18, 6, 2, 1)
    m.house("bellumalt", 23, 18, 5, 2, 1)
    m.autotile("grasspatch", m.cells((11, 8, 16, 12)))
    m.line(
        "hedge",
        m.cells(
            (11, 8, 12, 8),
            (15, 8, 16, 8),
            (11, 12, 12, 12),
            (15, 12, 16, 12),
            (11, 9, 11, 9),
            (16, 9, 16, 9),
            (11, 11, 11, 11),
            (16, 11, 16, 11),
        ),
    )
    m.tree("tree_great", 13, 11)
    for i, (x, y) in enumerate(((5, 6), (8, 6), (19, 6), (21, 6), (5, 12), (8, 13), (18, 13), (21, 12))):
        m.obj(f"market_stall{i%4}", x, y)
    m.obj("well", 13, 14)
    m.obj("cart", 5, 15)
    m.obj("cart_empty", 20, 15)
    m.obj("fruit_crate", 11, 16)
    for n, x, y in (
        ("barrels", 7, 8),
        ("crates", 10, 6),
        ("sacks", 7, 9),
        ("barrel", 21, 9),
        ("crate", 22, 9),
        ("amphorae", 4, 8),
        ("sacks", 23, 14),
        ("crates", 4, 14),
        ("bush1", 5, 10),
        ("stool", 9, 10),
    ):
        m.obj(n, x, y)
    for x, y in ((9, 5), (18, 5), (10, 15), (17, 15)):
        m.obj("street_lantern", x, y - 1)
    return m


def adolla():
    m = Map("adolla_landscape", 30, 20, GRASS, "Adolla – hills with a village", (255, 250, 232))
    m.autotile("cliff", m.cells((0, 0, 10, 2), (0, 3, 6, 4), (25, 0, 29, 3)))
    for x, y in ((1, 1), (4, 1), (8, 1)):
        m.obj("mountain_big", x, y - 1)
    m.obj("mountain_huge", 26, -1)
    river = m.cells((13, 0, 15, 5), (14, 5, 17, 9), (16, 9, 19, 13), (18, 13, 20, 19))
    m.autotile("water", river)
    path = m.cells((0, 8, 29, 8), (8, 8, 8, 19), (9, 14, 12, 14), (23, 4, 23, 8), (25, 8, 25, 14)) - m.cells((14, 7, 17, 9))
    m.autotile("path", path, link=m.cells((14, 8, 17, 8)))
    for x in (14, 15, 16, 17):
        m.obj("bridge_stone_h_a", x, 7)
        m.obj("bridge_stone_h_c", x, 8)
    m.house("adolla", 2, 10, 5, 2, 2, 2, extras=[("chimney", 1, 0), ("banner", 4, 2)])
    m.house("village", 10, 10, 4, 2, 1, 1, extras=[("chimney", 2, 0)])
    m.house("village", 10, 15, 4, 2, 1, 2)
    m.house("adolla", 2, 15, 4, 2, 1, 1)
    m.obj("windmill", 21, 0)
    m.obj("well", 6, 14)
    m.ground(23, 10, 29, 12, ["field_wheat0", "field_wheat1"])
    m.ground(23, 15, 29, 16, "field_crop")
    m.ground(23, 17, 29, 18, "field_tilled")
    m.line("fence", m.cells((22, 14, 24, 14), (26, 14, 29, 14), (22, 14, 22, 19)))
    forest = {(x, y) for x, y in m.cells((9, 3, 12, 6), (18, 2, 20, 6), (0, 5, 3, 6), (27, 5, 29, 6)) if m.random.random() < 0.72}
    for x, y in forest:
        m.obj([f"forest_leaf{i}" for i in range(3)], x, y)
    for x, y in ((7, 6), (20, 12), (22, 9), (15, 13), (14, 17), (1, 19), (16, 18)):
        m.tree(["tree_oak0", "tree_oak1"], x, y)
    for n, x, y in (
        ("fort", 19, 7),
        ("bush0", 11, 7),
        ("rock0", 5, 6),
        ("reeds", 12, 4),
        ("straw_bale", 24, 9),
        ("stump", 17, 16),
        ("log", 15, 15),
        ("flowers0", 12, 18),
    ):
        m.obj(n, x, y)
    m.obj("lily", 17, 11)
    m.obj("ui_target", 28, 8)
    return m


def velinor():
    m = Map("velinor_mist_forest", 26, 18, [f"mistgrass{i}" for i in range(4)], "Velinor – mist forest at night", (112, 128, 178))
    edges = {
        (x, y)
        for x in range(26)
        for y in range(18)
        if (x < 3 + ((y * 7) % 3) or x > 22 - ((y * 5) % 3) or y < 2 + ((x * 5) % 7 == 0) or y > 15) and not (8 <= y <= 9)
    }
    m.autotile("swamp", m.cells((15, 11, 19, 13), (17, 10, 19, 10)))
    m.autotile("path", m.cells((0, 8, 25, 9), (12, 3, 13, 8)))
    m.autotile("wood_mist", edges)
    for x, y in ((6, 5), (9, 4), (17, 4), (20, 6), (7, 13), (10, 15), (14, 15), (21, 14), (16, 7)):
        m.tree(["tree_mist0", "tree_mist1", "tree_dead0", "tree_dead1"], x, y)
    for i in range(16):
        x, y = m.random.randrange(4, 22), m.random.randrange(3, 15)
        if y not in (8, 9) and not (14 < x < 20 and y > 9):
            m.obj(m.random.choice(["forest_mist0", "forest_mist1", "forest_mist2", "bush_mist", "rock0", "tallgrass"]), x, y)
    for x, y in ((8, 7), (17, 8), (12, 11), (12, 5)):
        m.obj("campfire", x, y)
        m.light(x, y, 4.4, (255, 170, 90), 1.0)
    m.obj("tent", 9, 10)
    m.obj("tent", 14, 5)
    m.obj("log", 11, 12)
    m.obj("log", 13, 12)
    fog = {
        c
        for x, y, a, b in ((1, 2, 9, 2), (15, 3, 9, 2), (3, 12, 8, 3), (18, 14, 7, 2), (0, 9, 5, 2), (21, 8, 5, 3), (9, 0, 8, 2))
        for c in m.cells((x, y, x + a - 1, y + b - 1), (x + 1, y - 1, x + a - 2, y + b))
    }
    m.autotile("fog_field", fog, "objects4")
    return m


def kala():
    m = Map("kala_harbor", 30, 20, [f"thysia_floor{i}" for i in range(6)], "Kala – harbor in Thysia", (255, 248, 234))
    sea = m.cells((0, 11, 29, 19), (24, 8, 29, 10))
    m.autotile("wharf", sea)
    m.house("thysia", 0, 0, 6, 2, 2, 2)
    m.house("thysia", 7, 0, 4, 2, 2, 1, extras=[("shield_wares", 2, 3)])
    m.house("thysia", 12, -1, 6, 2, 3, None, arcade=(1, 2, 3, 4), extras=[("banner", 0, 2), ("banner", 5, 2)])
    m.house("thysia", 19, 0, 5, 2, 2, 3)
    m.house("thysia", 25, 0, 5, 2, 2, 2)
    m.house("thysia", 0, 5, 4, 2, 2, 2)
    for x in range(5, 24):
        m.obj("thysia_trim_h", x, 10)

    def land(c):
        return {(x, y - 1) for x, y in c if (x, y - 1) not in sea}

    pier1 = m.cells((8, 11, 9, 17), (5, 16, 12, 17))
    m.autotile("jetty", pier1, link=land(pier1) | {(7, 10), (10, 10)})
    pier2 = m.cells((17, 11, 18, 14), (17, 14, 25, 15), (24, 14, 25, 17))
    m.autotile("jetty", pier2, link=land(pier2) | {(16, 10), (19, 10)})
    for x in (8, 9, 17, 18):
        m.obj("jetty_threshold_n", x, 11)
    m.obj("rowboat", 10, 14)
    m.obj("rowboat", 3, 14)
    m.obj("rowboat", 20, 17)
    m.obj("rowboat", 21, 12)
    for n, x, y in (
        ("barrels", 12, 16),
        ("rope_coil", 5, 16),
        ("crate", 25, 14),
        ("fish_crate", 6, 8),
        ("fish_crate", 5, 9),
        ("net", 6, 9),
        ("crates", 15, 9),
        ("barrels", 14, 9),
        ("amphorae", 5, 7),
        ("anchor", 11, 8),
        ("cart", 12, 8),
        ("chest", 26, 5),
    ):
        m.obj(n, x, y)
    m.obj("lighthouse", 22, 4)
    m.obj("market_stall1", 8, 5)
    m.obj("market_stall3", 11, 5)
    for x, y in ((7, 8), (17, 8), (25, 7), (28, 7)):
        m.tree(["palm0", "palm1"], x, y)
    for x, y in ((6, 4), (11, 4), (18, 4)):
        m.tree("cypress", x, y)
    m.obj("mosaic_round", 15, 6)
    m.obj("fountain", 19, 6)
    return m


def colosseum():
    m = Map("athea_colosseum", 28, 20, ["colosseum_crowd", "colosseum_crowd", "colosseum_stands"], "Athea – Colosseum", (255, 240, 212))
    arena = {(x, y) for x in range(28) for y in range(20) if ((x - 13.5) / 10.6) ** 2 + ((y - 10.5) / 6.8) ** 2 <= 1}
    ring = {(x + dx, y + dy) for x, y in arena for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - arena
    for x, y in arena:
        m.ground(x, y, x, y, ["arenasand0", "arenasand1", "arenasand2"])
    m.autotile("crown_glow", ring)
    for x, y in arena:
        if (x, y - 1) in ring:
            m.put(x, y, tile_index(m.pick(["inner_wall_glow", "inner_wall_glow", "inner_wall_glow_bars"])))
    for x in (13, 14):
        m.obj("inner_wall_glow_passage", x, 4)
    for x in range(0, 28, 4):
        m.obj("thysia_banner", x, 1)
    for x, y in ((8, 7), (19, 7), (8, 13), (19, 13)):
        m.obj("pillar_marble" if x < 12 else "pillar_marble_broken", x, y - 1)
    for n, x, y in (
        ("weapon_rack", 5, 9),
        ("weapon_rack", 22, 9),
        ("bones", 12, 14),
        ("rock_sand", 16, 9),
        ("brazier", 10, 4),
        ("brazier", 17, 4),
    ):
        m.obj(n, x, y)
    m.light(10, 5, 3, p=0.3)
    m.light(17, 5, 3, p=0.3)
    for x, y in ((13, 10), (14, 10)):
        m.obj("mosaic_round", x, y)
    m.ground(11, 0, 16, 1, "marblefloor0")
    m.autotile("carpet_blue", m.cells((11, 0, 16, 1)))
    m.obj("throne_adolla", 13, 0)
    m.obj("throne_adolla", 14, 0)
    return m


def oasis():
    m = Map("solmare_oasis", 28, 18, ["sand0", "sand1", "sand0", "sand1", "sand2", "sand3"], "Solmare Desert – oasis", (255, 244, 214))
    m.autotile("dune", m.cells((0, 0, 8, 2), (0, 3, 3, 4), (20, 0, 27, 1), (23, 2, 27, 3), (0, 14, 5, 15), (21, 14, 27, 16)))
    m.autotile("grasspatch", m.cells((9, 5, 18, 12), (10, 4, 17, 13), (8, 7, 19, 10)))
    m.autotile("water", m.cells((11, 7, 16, 10), (12, 6, 15, 11)))
    for x, y in ((9, 6), (18, 6), (8, 10), (19, 11), (11, 13), (16, 14), (13, 5), (20, 8)):
        m.tree(["palm0", "palm1"], x, y)
    for n, x, y in (
        ("reeds", 10, 8),
        ("reeds", 17, 9),
        ("bush_dry", 10, 11),
        ("bush0", 17, 11),
        ("rock_sand", 5, 8),
        ("rock_sand", 22, 6),
        ("bones", 6, 12),
        ("tent", 3, 9),
        ("tent", 4, 6),
        ("campfire", 5, 10),
        ("mountain_sand", 24, 8),
        ("mountain_sand", 1, 11),
        ("pillar_marble_broken", 21, 10),
        ("pillar_marble", 23, 11),
        ("rubble_marble", 22, 12),
        ("grab2", 12, 16),
        ("cauldron", 6, 10),
    ):
        m.obj(n, x, y)
    return m


def emira():
    m = Map(
        "emira_imperial_palace",
        30,
        20,
        ["coldfloor0", "coldfloor1", "coldfloor0"],
        "Emira – boulevard before the imperial palace",
        (226, 234, 255),
    )
    m.obj("dome_emira", 12, 0)
    m.house("vaestrall", 5, 2, 7, 1, 3)
    m.house("vaestrall", 17, 2, 7, 1, 3)
    for x in range(12, 17):
        m.obj("vaestrall_wall_lower_m", x, 4)
    m.obj("vaestrall_gate", 13, 4)
    m.obj("vaestrall_arcade", 12, 4)
    m.obj("vaestrall_arcade", 15, 4)
    for x in (7, 9, 19, 21):
        m.obj("vaestrall_banner", x, 4)
    m.ground(12, 5, 16, 5, "stairs_cold")
    m.autotile("carpet_black", m.cells((13, 6, 15, 13), (13, 18, 15, 19)))
    m.house("vaestrall", 0, 0, 4, 3, 3, 1)
    m.house("vaestrall", 26, 0, 4, 3, 3, 2)
    m.house("vaestrall", 0, 8, 5, 2, 3, 2, extras=[("banner", 0, 3)])
    m.house("vaestrall", 25, 8, 5, 2, 3, 2, extras=[("banner", 4, 3)])
    canal = m.cells((0, 15, 11, 17), (17, 15, 29, 17))
    m.autotile("canal", canal)
    m.autotile("canal", m.cells((12, 15, 16, 17)))
    for y in (15, 16, 17):
        for x in range(12, 17):
            m.obj(f'bridge_stone_v_{"a" if x==12 else "c" if x==16 else "b"}', x, y)
    m.obj("mosaic_round", 14, 14)
    for y in (7, 10, 13):
        m.obj("street_lantern", 11, y - 1)
        m.obj("street_lantern", 17, y - 1)
        m.light(11, y - 1, 2.2, p=0.25)
        m.light(17, y - 1, 2.2, p=0.25)
    for x, y in ((8, 7), (20, 7), (8, 11), (20, 11)):
        m.obj("statue_knight", x, y)
    m.line("hedge", m.cells((7, 9, 9, 9), (19, 9, 21, 9), (7, 13, 9, 13), (19, 13, 21, 13)))
    for x in (6, 22):
        m.tree("cypress", x, 8)
        m.tree("cypress", x, 12)
    m.obj("fountain", 5, 18)
    m.obj("fountain", 23, 18)
    return m


def eravan():
    m = Map("eravan_fortress", 28, 20, [f"darkfloor{i}" for i in range(4)], "Eravan Fortress – dungeon and gate", (148, 150, 190))
    solid = m.cells(
        (0, 0, 27, 0),
        (0, 0, 0, 19),
        (27, 0, 27, 19),
        (0, 19, 27, 19),
        (1, 6, 9, 6),
        (12, 6, 15, 6),
        (18, 6, 26, 6),
        (5, 1, 5, 3),
        (10, 1, 10, 3),
        (17, 1, 17, 3),
        (22, 1, 22, 3),
        (9, 7, 9, 10),
        (9, 13, 9, 18),
        (18, 7, 18, 10),
        (18, 13, 18, 18),
    )
    m.autotile("crown_dark", solid)
    front = [(x, y + 1) for x, y in solid if (x, y + 1) not in solid and y + 1 < 20]
    for x, y in front:
        n = "inner_wall_dark"
        if y == 1:
            n = "inner_wall_dark_holder" if x % 5 == 3 else "inner_wall_dark_window" if x % 5 == 1 else n
        if y == 7:
            n = "inner_wall_dark_holder" if x % 4 == 2 else "inner_wall_dark_crack" if x % 7 == 3 else n
        m.put(x, y, tile_index(n))
        if n.endswith("holder"):
            m.obj("torch", x, y)
            m.light(x, y + 0.4, 3.4, (255, 170, 90), 0.8)
    for a, b in ((1, 4), (6, 9), (18, 21), (23, 26)):
        for x in range(a, b + 1):
            m.obj("inner_wall_dark_doorway" if x == a + 2 else "inner_wall_dark_bars", x, 4)
        m.obj("straw_bale", a, 2)
        m.obj("chains", b, 2)
    m.ground(11, 2, 16, 18, "darkfloor0")
    m.autotile("carpet_red", m.cells((13, 8, 14, 18)))
    m.obj("portcullis_closed", 13, 18)
    m.obj("portcullis_open", 10, 5)
    m.obj("portcullis_open", 16, 5)
    for n, x, y in (
        ("winch", 11, 17),
        ("winch", 16, 17),
        ("lever_off", 2, 9),
        ("lever_an", 25, 9),
        ("pressure_plate", 22, 15),
        ("weapon_rack", 3, 8),
        ("weapon_rack", 4, 8),
        ("crates", 1, 17),
        ("barrels", 2, 17),
        ("table_map", 4, 13),
        ("stool", 4, 14),
        ("stool", 5, 14),
        ("chest", 25, 17),
        ("chest_ornate", 24, 17),
        ("catapult", 20, 9),
        ("ballista", 23, 11),
        ("rubble_dark", 7, 16),
        ("training_dummy", 2, 11),
        ("forge", 20, 16),
        ("anvil", 22, 17),
        ("brazier", 12, 8),
        ("brazier", 15, 8),
        ("brazier", 12, 14),
        ("brazier", 15, 14),
        ("pillar_dark", 11, 10),
        ("pillar_dark", 16, 10),
        ("bed", 1, 13),
    ):
        m.obj(n, x, y)
    for x, y in ((12, 8), (15, 8), (12, 14), (15, 14), (20, 17)):
        m.light(x, y, 3.6, (255, 160, 80), 0.75)
    return m


def temple():
    m = Map("temple_light_guardians", 26, 18, [f"glowfloor{i}" for i in range(4)], "Temple below Alvorath – Nexus symbols", (186, 166, 150))
    solid = m.cells(
        (0, 0, 25, 1),
        (0, 0, 1, 17),
        (24, 0, 25, 17),
        (0, 17, 25, 17),
        (6, 5, 10, 5),
        (15, 5, 19, 5),
        (6, 5, 6, 7),
        (19, 5, 19, 7),
        (6, 12, 10, 12),
        (15, 12, 19, 12),
        (6, 11, 6, 12),
        (19, 11, 19, 12),
    )
    m.autotile("crown_glow", solid)
    for x, y in solid:
        if (x, y + 1) not in solid and y < 17:
            m.put(x, y + 1, tile_index("inner_wall_glow_crack" if (x * 5 + y) % 9 == 0 else "inner_wall_glow"))
    m.autotile("carpet_blue", m.cells((12, 3, 13, 16)))
    canal = m.cells((10, 8, 15, 10))
    m.autotile("canal", canal)
    for y in (8, 9, 10):
        for x in (12, 13):
            m.obj(f'bridge_marble_v_{"a" if x==12 else "c"}', x, y)
    m.obj("statue_aurevia", 10, 2)
    m.obj("statue_aurevia", 15, 2)
    m.obj("altar", 12, 3)
    for x, y in ((4, 4), (21, 4), (8, 9), (17, 9), (4, 14), (21, 14), (11, 14), (14, 14)):
        m.obj("nexus_symbol", x, y)
        m.light(x, y, 2.6, (255, 214, 120), 0.7)
    for x, y in ((3, 7), (3, 11), (22, 7), (22, 11), (8, 14), (17, 14)):
        m.obj("pillar_glow", x, y - 1)
    for n, x, y in (
        ("chest_ornate", 8, 7),
        ("chest_ornate", 17, 7),
        ("rubble_marble", 5, 9),
        ("pillar_glow_broken", 20, 8),
        ("crystal_amber", 23, 16),
        ("crystal_amber", 2, 16),
    ):
        m.obj(n, x, y)
    m.light(12.5, 9, 4, (255, 220, 150), 0.5)
    m.light(12.5, 3, 4, (255, 220, 150), 0.5)
    return m


def ships():
    m = Map("sea_battle", 30, 20, ["grass0"], "Sea battle – two ships", (236, 242, 250))
    m.autotile("sea", m.cells((0, 0, 29, 19)))
    for y0, mast in ((2, "mast"), (12, "mast_pirate")):
        m.autotile("ship", m.cells((5, y0, 24, y0 + 4)), link=m.cells((4, y0, 4, y0 + 4), (25, y0, 25, y0 + 4)))
        m.obj("ship_tip_left_5", 2, y0)
        m.obj("ship_tip_right_5", 25, y0)
        for x in range(5, 25):
            m.obj("hull_side_porthole" if x % 2 else "hull_side_m", x, y0 + 5)
        m.obj(mast, 8, y0 - 2)
        m.obj(mast, 16, y0 - 2)
        for n, x, y in (
            ("ships_wheel", 23, y0 + 2),
            ("rope_coil", 12, y0 + 3),
            ("barrels", 5, y0 + 1),
            ("crates", 7, y0 + 1),
            ("cargo_hatch", 13, y0 + 2),
            ("cannon", 7, y0 + 4),
            ("cannon", 18, y0 + 4),
        ):
            m.obj(n, x, y)
    for x in (14, 21):
        for y in range(6, 14):
            m.obj("plank_v_" + ("start" if y == 6 else "end" if y == 13 else "middle"), x, y)
    m.obj("rowboat", 2, 9)
    m.obj("rowboat", 25, 9)
    m.obj("ui_target", 22, 4)
    return m


def island():
    m = Map("island_of_the_dajjal", 28, 20, [f"blackrock{i}" for i in range(4)], "Island of the Dajjal – before the tower", (150, 140, 196))
    m.autotile("sea", m.cells((0, 17, 27, 19), (0, 14, 3, 16), (25, 15, 27, 16)))
    m.autotile("blackcliff", m.cells((0, 0, 10, 2), (17, 0, 27, 2), (0, 3, 5, 4), (23, 3, 27, 5)))
    m.obj("dajjal_tower_middle", 11, -1)
    m.obj("dajjal_tower_bases", 11, 2)
    m.autotile(
        "chasm", m.cells((6, 8, 9, 8), (8, 9, 10, 9), (19, 7, 20, 9), (18, 9, 21, 9), (3, 12, 5, 12), (15, 13, 19, 13), (19, 12, 19, 12))
    )
    for x, y in ((7, 8), (9, 9), (20, 9), (17, 13), (4, 12)):
        m.light(x, y, 2.8, (150, 90, 230), 0.6)
    m.autotile("scorch", m.cells((12, 5, 14, 16), (11, 14, 16, 16)))
    for n, x, y in (
        ("rock_black", 9, 6),
        ("rock_black", 22, 11),
        ("rock_black", 7, 14),
        ("mountain_black", 1, 6),
        ("mountain_black", 24, 8),
        ("crystal_umbra", 10, 5),
        ("crystal_umbra", 16, 5),
        ("crystal_umbra", 21, 14),
        ("crystal_umbra", 5, 10),
        ("bones", 17, 11),
        ("bones", 8, 11),
        ("brazier", 11, 6),
        ("brazier", 15, 6),
        ("campfire", 13, 15),
        ("tent", 9, 14),
        ("tent", 17, 14),
        ("wreckage", 12, 12),
    ):
        m.obj(n, x, y)
    for x, y in ((10, 12), (22, 7), (6, 7), (19, 16)):
        m.tree("tree_burnt", x, y)
    for x, y in ((10, 5), (16, 5), (21, 14), (5, 10)):
        m.light(x, y, 2.6, (150, 90, 230), 0.8)
    for x, y in ((11, 7), (15, 7), (13, 15)):
        m.light(x, y, 3.4, (255, 160, 90), 0.9)
    for x, y in ((13, 4), (12, 6), (14, 7), (9, 8), (19, 8), (16, 12)):
        m.obj("umbra_shimmer", x, y)
    m.obj("ui_target", 13, 5)
    return m


def nexus_dimension():
    m = Map("nexus_dimension", 24, 16, ["emptiness0", "emptiness1", "emptiness2"], "Nexus – the dimension of threads", (232, 226, 255))
    islands = [
        m.cells((9, 6, 14, 9), (10, 5, 13, 10)),
        m.cells((2, 3, 5, 5)),
        m.cells((18, 3, 21, 5)),
        m.cells((2, 11, 5, 13)),
        m.cells((18, 11, 21, 13)),
    ]
    for y in range(16):
        for x in range(24):
            if x in (7, 16):
                m.obj("thread_v", x, y)
    for y in (4, 12):
        for x in range(6, 18):
            m.obj("thread_h", x, y)
    for c in islands:
        m.autotile("nexus_island", c)
    for x, y in ((11, 7), (12, 7), (3, 4), (19, 4), (3, 12), (19, 12)):
        m.obj("nexus_symbol", x, y)
        m.light(x, y, 3, (255, 214, 120), 0.35)
    for x, y in ((10, 5), (13, 5)):
        m.obj("pillar_glow", x, y)
    m.obj("crystal_amber", 5, 3)
    m.obj("crystal_amber", 20, 12)
    return m


SAMPLES = [bellum, adolla, velinor, kala, colosseum, oasis, emira, eravan, temple, ships, island, nexus_dimension]
