"""Every finished figure with its look, and the sheet of its frames: people in clothes of their own, and creatures.
What a class wears is drawn as layers, see modular.py and masters.py."""

import numpy as np

from colors import OUTLINE
from creatures import beast_diagonal, beast_straight, golem_diagonal, golem_straight, wraith
from diagonal import walking_figure
from figure import make_look
from lib import outline, over, shadow
from mounts import mount_diagonal, mount_straight

PLAYABLE = {  # playable figures, looks after wiki/story/characters/playable
    "dardan": make_look(
        hair_color="hbrown",
        skin="skinb",
        top="navy",
        jacket="blackarm",
        pants="blackarm",
        boots="blackarm",
        pads="leather",
        pad_trim="silver",
        beard="stubble",
        weapon="sword",
        gloves="leather",
    ),
    "hasan": make_look(
        hair="spikes",
        hair_color="hblack",
        skin="skind",
        top="iron",
        pants="blackarm",
        broad=1,
        chain=1,
        beard="dense",
        weapon="axe",
        gloves="leather",
    ),
    "tifa": make_look(
        hair="ponytail", hair_color="hdbrown", ribbon="bloodred", top="crimson", pants="hdbrown", weapon="gauntlet", gloves="leather"
    ),
    "claude": make_look(
        hair="medium",
        hair_color="hdbrown",
        top="navy",
        pants="blackarm",
        boots="blackarm",
        pads="navy",
        pad_trim="silver",
        collar="silver",
        weapon="sword",
    ),
    "leona": make_look(
        hair="wavy", hair_color="hblond", skin="skinl", top="forest", under="cream", skirt=1, collar="cream", weapon="staff"
    ),
    "lina": make_look(hair="long", hair_color="hbrown", top="white", jacket="crimson", pants="blackarm", weapon="knife"),
    "ivan": make_look(hair="parting", hair_color="hdbrown", top="white", jacket="leather", pants="olive", weapon="lance"),
    "maksimo": make_look(
        hair="parting", hair_color="hbrown", top="hgray", jacket="hdbrown", pants="olive", beard="stubble", weapon="sword"
    ),
    "marven": make_look(hair="side", hair_color="hblack", top="leather", jacket="forest", pants="leather", beard="stubble", weapon="bow"),
    "mikael": make_look(
        hair="forward",
        hair_color="hbrown",
        top="blackarm",
        pants="blackarm",
        boots="blackarm",
        cape="blackarm",
        beard="chin",
        weapon="knife",
    ),
    "elena": make_look(
        hair="braid", hair_color="hblond", skin="skinl", top="cream", under="lightblue", skirt=1, apron="white", weapon="staff"
    ),
    "fabius": make_look(
        hair_color="horange", skin="skinl", top="navy", arm="navy", pads="silver", pants="blackarm", trim="silver", weapon="sword"
    ),
    "asta": make_look(
        hair_color="hblack", top="navy", arm="navy", pads="navy", pad_trim="silver", pants="blackarm", beard="stubble", weapon="lance"
    ),
    "vector": make_look(hair="side", hair_color="hblack", top="blackarm", pants="hblack", beard="chin", weapon="knife"),
    "kassandra": make_look(
        hair="braid",
        hair_color="hdbrown",
        skin="skinb",
        top="blackarm",
        jacket="leather",
        pads="leather",
        pants="blackarm",
        weapon="greatsword",
    ),
    "rohan": make_look(hair="medium", hair_color="hblack", skin="skind", top="thatch", jacket="leather", pants="leather", weapon="blade"),
    "shira": make_look(hair="bun", hair_color="hblack", skin="skinl", top="slate", robe=1, trim="hgray", weapon="battle_staff"),
    "rael": make_look(hair="curly", hair_color="hblack", skin="skind", top="leather", jacket="hblack", pants="hdbrown", weapon="sword"),
    "matteo": make_look(
        hair="spikes", hair_color="hbrown", top="cream", jacket="hdbrown", pants="leather", broad=1, beard="full", weapon="lance"
    ),
    "luca": make_look(
        hair="forward", hair_color="hbrown", top="thatch", apron="hdbrown", pants="leather", beard="stubble", weapon="tome:fire"
    ),
    "jessy": make_look(hair="long", hair_color="hbrown", top="olive", pants="hdbrown", crystal=1, weapon="tome:purple"),
    "aldric": make_look(
        hair_color="hdbrown",
        top="navy",
        arm="blue",
        pads="silver",
        pants="navy",
        boots="blue",
        broad=1,
        beard="stubble",
        weapon="sword",
        shield="blue",
    ),
    "corvan": make_look(
        hair="medium",
        hair_color="hdbrown",
        top="hdbrown",
        jacket="hdbrown",
        pads="iron",
        pants="hdbrown",
        broad=1,
        beard="full",
        weapon="axe",
    ),
    "maike": make_look(
        hair="wavy", hair_color="hdbrown", top="blackarm", jacket="iron", cape="iron", pants="blackarm", weapon="tome:umbra"
    ),
    "edric": make_look(
        hair="medium",
        hair_color="hbrown",
        top="navy",
        arm="navy",
        pads="silver",
        mount="griffon",
        mount_color="ochre",
        tack="navy",
        weapon="sword",
    ),
    "maluna": make_look(
        hair="long",
        hair_color="hdbrown",
        top="lightblue",
        arm="lightblue",
        pads="cream",
        mount="pegasus",
        mount_color="white",
        mane="hgray",
        tack="lightblue",
        weapon="lance",
    ),
    "rijona": make_look(
        hair="curly",
        hair_color="hbrown",
        skin="skinl",
        top="blackarm",
        arm="iron",
        pads="bloodred",
        mount="wyvern",
        mount_color="slate",
        tack="bloodred",
        weapon="axe",
    ),
    "aylin": make_look(
        hair="long",
        hair_color="hdbrown",
        top="crimson",
        arm="blackarm",
        pads="ochre",
        mount="horse",
        mount_color="hdbrown",
        mane="hblack",
        tack="crimson",
        weapon="sword",
    ),
}

# The same people as children, in chapter 1: without the beards they have as adults.
CHILDREN = {f"{name}_child": PLAYABLE[name] | dict(beard=0) for name in ("dardan", "hasan", "maksimo", "marven", "mikael")}

# The rich children of chapter 1, each a head on clothes of its own: finer cloth and careful hair.
RICH_CHILDREN = {
    "rich_boy_blond": make_look(
        hair="curls", hair_color="hblond", skin="skin_tone", top="white", jacket="purple", pants="blackarm", boots="blackarm", collar="silver"
    ),
    "rich_girl": make_look(hair="bun", hair_color="hblack", skin="skin_tone", top="t_electro", under="white", skirt=1, collar="white"),
    "rich_boy": make_look(hair="side", hair_color="hdbrown", skin="skin_tone", top="white", jacket="t_hydro", pants="blackarm", boots="blackarm"),
    "rich_boy_dark": make_look(
        hair="parting", hair_color="hblack", skin="skin_tone", top="white", jacket="bloodred", pants="blackarm", boots="blackarm"
    ),
}

# Who starts as a citizen and then wears what the character sheet describes, not what everybody wears.
CITIZENS = ("dardan", "hasan", "leona", "lina", "ivan", "maksimo", "marven", "mikael", "elena")

STORY = {  # story figures whose looks are documented
    "riku": make_look(hair_color="hgray", top="navy", robe=1, trim="silver", weapon="sword"),
    "soran": make_look(hair_color="hdbrown", skin="skinl", top="blackarm", robe=1, trim="ochre"),
    "bashkim": make_look(
        hair="parting",
        hair_color="hdbrown",
        skin="skinb",
        top="iron",
        arm="silver",
        pads="silver",
        pants="iron",
        boots="iron",
        weapon="sword",
    ),
    "rayloth": make_look(hair="spikes", hair_color="hgray", skin="skinb", top="leather", cape="blackarm", pants="leather", weapon="sword"),
    "kallias": make_look(hair_color="hdbrown", skin="skinb", top="white", jacket="navy", pants="leather", beard=0),
    "oswin": make_look(hair="medium", hair_color="hgray", head="hat", beard="long", top="thatch", jacket="leather", pants="leather"),
    "laurent": make_look(hair="parting", hair_color="hgray", top="white", jacket="lightblue", pants="slate", cape="blue"),
    "general_black": make_look(
        head="great_helm",
        arm="blackarm",
        top="blackarm",
        pads="blackarm",
        pants="blackarm",
        boots="blackarm",
        broad=1,
        cape="blackarm",
        weapon="greatsword",
    ),
    "silver_knight": make_look(
        head="great_helm", arm="silver", top="iron", pads="silver", pants="silver", boots="silver", cape="white", weapon="sword"
    ),
}

OTHERS = {
    "cultist": make_look(top="umbra", robe=1, cape="umbra", head="hood", trim="ash", weapon="tome:umbra"),
    "cult_warrior": make_look(top="umbra", arm="blackarm", cape="umbra", head="hood", pads="blackarm", weapon="sword"),
    "pirate": make_look(
        head="shawl", trim="red", hair_color="hblack", skin="skinb", top="white", jacket="leather", pants="navy", beard="full", weapon="axe"
    ),
    "pirate_captain": make_look(
        head="captains_hat",
        hair="long",
        hair_color="hblack",
        skin="skinb",
        top="white",
        jacket="crimson",
        pants="blackarm",
        beard="full",
        weapon="sword",
    ),
    "bandit": make_look(
        head="shawl", trim="leather", hair_color="hbrown", top="leather", pants="hdbrown", beard="stubble", broad=1, weapon="axe"
    ),
    "mercenary_iron_claw": make_look(head="helm", arm="iron", top="hgray", pads="blackarm", pants="blackarm", weapon="greatsword"),
    "soldier_adolla": make_look(head="helm", arm="silver", top="blue", pads="blue", pants="navy", weapon="lance", shield="blue"),
    "soldier_vaestrall": make_look(
        head="helm", arm="blackarm", top="black", pads="ochre", pants="blackarm", weapon="lance", shield="blackarm"
    ),
    "guard_thysia": make_look(
        head="helm", arm="ochre", top="white", pads="ochre", cape="blue", pants="white", weapon="lance", shield="blue"
    ),
    "rebel": make_look(hair_color="hdbrown", skin="skinb", top="leather", jacket="olive", pants="hdbrown", cape="autumn", weapon="sword"),
    "citizen_man": make_look(hair_color="hbrown", top="thatch", pants="leather"),
    "citizen_woman": make_look(hair="braid", hair_color="hdbrown", top="terra", under="cream", skirt=1),
    "market_woman": make_look(hair="bun", hair_color="hgray", top="olive", apron="cream", skirt=1),
    "merchant": make_look(head="hat", hair_color="hgray", top="green", jacket="leather", pants="leather", beard="full"),
    "monk": make_look(top="thatch", robe=1, hair_color="hdbrown"),
    "beast": dict(make_look(), kind="beast"),
    "golem": dict(make_look(), kind="golem"),
    "light_guardian": dict(make_look(), kind="wraith"),
}


GROUPS = {
    "playable": PLAYABLE,
    "story": STORY,
    "enemies_npcs": OTHERS,
}
ROWS = [("i", "q"), ("w", "d"), ("w", "q"), ("w", "u")]


def draw_frame(look, view, anim, frame):
    """One frame of a figure, creature or mounted unit, without its shadow."""
    kind = look.get("kind")
    if kind == "beast":
        return beast_diagonal(anim, frame) if view == "q" else beast_straight(view, anim, frame)
    if kind == "golem":
        return golem_diagonal(anim, frame) if view == "q" else golem_straight(view, anim, frame)
    if kind == "wraith":
        return wraith(view, anim, frame)
    if look["mount"]:
        a = mount_diagonal(look, anim, frame) if view == "q" else mount_straight(look, view, anim, frame)
    else:
        a = walking_figure(look, view, anim, frame)
    return outline(a, OUTLINE)


def figure_sheet(look):
    """All rows and frames of a finished figure -> picture, size of a frame."""
    mounted = look["mount"]
    size = 48 if mounted or look.get("kind") in ("beast", "golem") else 32
    sheet = np.zeros((size * 4, size * 4, 4), np.uint8)
    for row, (anim, view) in enumerate(ROWS):
        for frame in range(4):
            b = np.zeros((size, size, 4), np.uint8)
            if size == 32:
                shadow(b, 16, 29.5, 8, 2.6, 90)
            elif mounted:
                shadow(b, 24, 44.5, 13, 3.2, 90)
            else:
                shadow(b, 24, 44.5, 15, 3.5, 90)
            over(b, draw_frame(look, view, anim, frame))
            sheet[row * size : (row + 1) * size, frame * size : (frame + 1) * size] = b
    return sheet, size


def finished_figures():
    """Every finished figure -> {(group, name): (sheet, size of a frame)}."""
    return {(group, name): figure_sheet(look) for group, looks in GROUPS.items() for name, look in looks.items()}
