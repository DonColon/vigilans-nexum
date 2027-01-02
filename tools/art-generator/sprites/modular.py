"""Paper doll system: mount, body, head and weapon as layers of their own with anchor points.
All layers are 48x48. Team colour and skin are swapped by way of fixed key colours."""

import json
import os

import numpy as np

from colors import OUTLINE
from diagonal import draw_head, rider_diagonal, torso, walking_figure
from figure import gait, layer_look, make_look
from lib import COLORS, around, fill, outline, pixel, save_png, shadow
from mancer import MANCER
from masters import BODIES, CLASS_LIST, OWN_HEADS, PATHS, UNIQUES
from mounts import SEAT_DIAGONAL, SEAT_STRAIGHT, hover, mount_diagonal, mount_straight
from roster import CHILDREN, PLAYABLE, RICH_CHILDREN
from shapes import lay, tube
from traits import BEHIND, PARTICLES, WORN, wear
from weapons import hand_weapon, saddle_lance, saddle_weapon

CLASSES = {
    "citizen": layer_look(top="thatch", jacket="leather", pants="hdbrown"),
    "swordsman": layer_look(top="team", pads="leather", pants="team2", gloves="leather"),
    "lancer": layer_look(top="team", arm="iron", pants="team2", pads="iron", trim="team"),
    "axe-fighter": layer_look(top="team", pants="leather", belt="hdbrown", pads="fur", broad=1, gloves="leather", traits=("bare",)),
    "archer": layer_look(top="team", jacket="forest", pants="leather", gloves="leather", traits=("quiver",)),
    "thief": layer_look(top="team", jacket="blackarm", pants="blackarm", boots="blackarm", traits=("neckerchief", "pouches")),
    "martial-artist": layer_look(top="team", pants="cream", boots="leather", belt="team2", traits=("bare", "sash", "bandages")),
    "artillerist": layer_look(top="team", jacket="hdbrown", pants="iron", boots="blackarm", gloves="leather", traits=("cartridges",)),
    "tamer": layer_look(top="team", pants="leather", pads="leather", gloves="iron", traits=("bare", "chain")),
    "acolyte": layer_look(top="white", robe=1, trim="team", collar="team"),
}

CLASSES.update(MANCER)

SIZE = 48
FOOT = (24, 44)  # where a figure stands
SEAT = (24, 30)  # where a rider sits; the anchors of the rider are relative to it
HEAD = (24, 16)  # crown of the head in the head sheets
HAND = (24, 24)  # hand in the weapon sheets
ROWS = [("i", "q"), ("w", "d"), ("w", "q"), ("w", "u")]  # animation and view of each row
TEAMS = {"blue": ("blue", "navy"), "red": ("red", "crimson"), "green": ("green", "forest"), "yellow": ("ochre", "leather")}

# Tomes are named after the element, `COLORS` after what they look like.
TOMES = dict(
    pyro="fire", aero="aero", electro="electro", hydro="water", cryo="lightblue", geo="geo", dendro="leaf", lux="lux", umbra="purple"
)

HEADS = PLAYABLE | CHILDREN | OWN_HEADS | {
    "generic_man": make_look(hair_color="hdbrown", skin="skin_tone"),
    "generic_man_blond": make_look(hair_color="hblond", hair="forward", skin="skin_tone"),
    "generic_woman": make_look(hair_color="hbrown", hair="braid", skin="skin_tone"),
    "generic_woman_short": make_look(hair_color="hblack", hair="medium", skin="skin_tone"),
    "generic_bearded": make_look(hair_color="hblack", skin="skin_tone", beard="full"),
    "helm": make_look(head="helm", arm="iron", top="team", skin="skin_tone"),
    "great_helm": make_look(head="great_helm", arm="iron", trim="team", skin="skin_tone"),
    "hood": make_look(head="hood", cape="team", skin="skin_tone"),
} | RICH_CHILDREN
# The name a weapon has in the game -> what draws it.
WEAPONS = {
    **{
        name: name.replace("-", "_")
        for name in ("sword", "lance", "axe", "bow", "knife", "gauntlet", "battle-staff", "staff", "chain", "artillery", "greatsword")
    },
    **{f"tome-{name}": f"tome:{color}" for name, color in TOMES.items()},
}
CLASS_WEAPONS = {
    "citizen": "sword",
    "swordsman": "sword",
    "lancer": "lance",
    "axe-fighter": "axe",
    "archer": "bow",
    "thief": "knife",
    "martial-artist": "gauntlet",
    "artillerist": "artillery",
    "tamer": "chain",
    "acolyte": "staff",
    **{f"{element}mancer": f"tome-{element}" for element in TOMES},
}
MOUNTS = {
    "horse": make_look(mount="horse", mount_color="hbrown", mane="hblack", tack="team"),
    "pegasus": make_look(mount="pegasus", mount_color="white", mane="hgray", tack="team"),
    "griffon": make_look(mount="griffon", mount_color="ochre", tack="team"),
    "wyvern": make_look(mount="wyvern", mount_color="slate", tack="team"),
    "kinshi": make_look(mount="kinshi", mount_color="kinshi", tack="team"),
}


def canvas(rows=1, columns=1):
    return np.zeros((SIZE * rows, SIZE * columns, 4), np.uint8)


def place(sheet, a, row, column):
    sheet[row * SIZE : (row + 1) * SIZE, column * SIZE : (column + 1) * SIZE] = a


def draw_hand(look, x, y):
    """The hand as a layer of its own, it goes over the weapon."""
    a = canvas()
    r = COLORS[look["arm"] or "skin_tone"]
    fill(a, x - 1, y, x + 1, y + 1, r[4])
    pixel(a, x + 1, y + 1, r[2])
    return a


def body_on_foot(look):
    """-> body, hand, anchors of head and hand per row and frame."""
    bodies, hands = canvas(4, 4), canvas(4, 4)
    anchors = {"head": [], "hand": []}
    cx, foot = FOOT
    hip = foot - 7
    for row, (anim, view) in enumerate(ROWS):
        heads_at, hands_at = [], []
        for frame in range(4):
            stride, bob = gait(anim, frame)
            ty = foot - 15 + bob
            pose = dict(look=look, view=view, cx=cx, ty=ty, hip=hip, foot=foot, stride=stride, frame=frame)
            a = canvas()
            wear(BEHIND, a, **pose)
            lay(a, walking_figure(look, view, anim, frame, cx, foot, SIZE), OUTLINE)
            wear(WORN, a, **pose)
            outline(a, OUTLINE)
            wear(PARTICLES, a, **pose)
            place(bodies, a, row, frame)
            hand_at = [cx + 7 if view == "u" else cx - 7, ty + 7]
            if view != "u":
                place(hands, draw_hand(look, *hand_at), row, frame)
            heads_at.append([cx, ty - 10])
            hands_at.append(hand_at)
        anchors["head"].append(heads_at)
        anchors["hand"].append(hands_at)
    return bodies, hands, anchors


def body_in_saddle(look):
    """-> rider, hand, anchors of head and hand relative to the seat. Columns: q, d, u."""
    bodies, hands = canvas(1, 3), canvas(1, 3)
    anchors = {"head": [], "hand": []}
    cx, seat = SEAT
    for column, view in enumerate("qdu"):
        a = canvas()
        if view == "q":
            ty, hip = seat - 10, seat
            head_at, hand_at = (cx - 1, ty - 10), (cx - 8, ty + 7)
            pose = dict(look=look, view=view, cx=cx, ty=ty, hip=hip, foot=seat + 10, seat=True)
            wear(BEHIND, a, **pose)
            rider_diagonal(a, look, cx, seat)
            wear(WORN, a, **pose)
            place(hands, draw_hand(look, hand_at[0], hand_at[1] - 1), 0, column)
        else:
            ty = seat - 8
            head_at, hand_at = (cx, ty - 10), (cx - 7 if view == "d" else cx + 7, ty + 7)
            if look["cape"] and view == "d":
                tube(a, [(cx, ty + 3, 4.6), (cx, seat, 5)], COLORS[look["cape"]], hi=3)
            torso(a, look, view, cx, ty, ty + 8)
            wear(WORN, a, look, view, cx, ty, ty + 8, seat + 10, seat=True)
            a[seat + 3 :] = 0
            if view == "d":
                place(hands, draw_hand(look, *hand_at), 0, column)
        place(bodies, outline(a, OUTLINE), 0, column)
        anchors["head"].append([head_at[0] - cx, head_at[1] - seat])
        anchors["hand"].append([hand_at[0] - cx, hand_at[1] - seat])
    return bodies, hands, anchors


def body_sheet(look):
    """-> sheet with the body on foot, its hand, the rider and the rider's hand below each other, anchors."""
    on_foot, hand, foot_anchors = body_on_foot(look)
    rider, rider_hand, rider_anchors = body_in_saddle(look)
    sheet = canvas(10, 4)
    sheet[: SIZE * 4] = on_foot
    sheet[SIZE * 4 : SIZE * 8] = hand
    sheet[SIZE * 8 : SIZE * 9, : SIZE * 3] = rider
    sheet[SIZE * 9 :, : SIZE * 3] = rider_hand
    return sheet, dict(foot=foot_anchors, rider=rider_anchors)


def head_sheet(look):
    """Columns: q, d, u."""
    sheet = canvas(1, 3)
    bare = dict(look, pads=None, pad_trim=None, apron=None)
    for column, view in enumerate("qdu"):
        a = canvas()
        draw_head(a, bare, view, HEAD[0], HEAD[1] + 10)
        place(sheet, outline(a, OUTLINE), 0, column)
    return sheet


def weapon_sheet(kind):
    """Columns: q, d, u, mounted q."""
    sheet = canvas(1, 4)
    x, y = HAND
    for column, view in enumerate("ddu"):
        a = canvas()
        hand_weapon(a, kind, view, x, y)
        place(sheet, outline(a, OUTLINE), 0, column)
    a = canvas()
    if kind == "lance":  # the shaft lies over the neck
        saddle_lance(a, make_look(weapon="lance"), x + 7, y + 2, 0)
        fill(a, x - 1, y - 1, x + 1, y + 1, COLORS["wood"][4])
    elif kind in ("sword", "axe", "greatsword"):
        saddle_weapon(a, kind, x, y)
    else:
        hand_weapon(a, "knife_r" if kind == "knife" else kind, "d", x, y)
        outline(a, OUTLINE)
    place(sheet, a, 0, 3)
    return sheet


def mount_sheet(look):
    """-> sheet with the half behind the rider above the half in front of them, seat per row and frame."""
    sheet = canvas(8, 4)
    seats = []
    for row, (anim, view) in enumerate(ROWS):
        seats.append([])
        for frame in range(4):
            halves = []

            def split(a):
                halves.append(a.copy())

            if view == "q":
                whole = mount_diagonal(look, anim, frame, rider=split)
            else:
                whole = mount_straight(look, view, anim, frame, rider=split)
            behind = halves[0]
            changed = (whole != behind).any(-1) & (whole[..., 3] > 0)
            front = np.zeros_like(whole)
            front[changed] = whole[changed]
            front[around(front[..., 3] > 0) & (behind[..., 3] == 0)] = (*OUTLINE, 255)
            place(sheet, outline(behind, OUTLINE), row, frame)
            place(sheet, front, row + 4, frame)
            lift, nod = hover(look, anim, frame)
            x, y = SEAT_DIAGONAL if view == "q" else SEAT_STRAIGHT
            seats[-1].append([x, y + lift + nod])
    return sheet, seats


def shadow_layer(large):
    a = canvas()
    shadow(a, 24, 44.5, 13 if large else 8, 3.2 if large else 2.6, 90)
    return a


def hex_ramp(name):
    return ["#%02x%02x%02x" % tuple(color) for color in COLORS[name]]


def describe():
    """What modular.json says about all layers; the pictures add their anchors."""
    classes = {
        name: dict(tier="citizen" if name == "citizen" else "base", body=name, mount=None, weapon=CLASS_WEAPONS[name]) for name in CLASSES
    }
    for name, entry in CLASS_LIST.items():
        classes[name] = dict(tier=entry["rank"], body=entry["body"], mount=entry["mount"], weapon=entry["weapon"], title=entry.get("title"))
    return dict(
        frame=SIZE,
        foot=FOOT,
        seat=SEAT,
        headAnchor=HEAD,
        handAnchor=HAND,
        rows=["idle_diagonal", "walk_down", "walk_diagonal_left", "walk_up"],
        viewPerRow=[view for _, view in ROWS],
        views=["q", "d", "u"],
        drawOrder=dict(
            front=["shadow", "mount_back", "body", "head", "mount_front", "weapon", "hand"],
            back=["shadow", "mount_back", "weapon", "body", "head", "mount_front"],
        ),
        sheet=dict(
            body="rows 0-3 on foot, 4-7 hand on foot, 8 rider (q,d,u), 9 hand of the rider",
            mount="rows 0-3 back, 4-7 front",
            head="columns q,d,u",
            weapon="columns q,d,u,mounted q",
        ),
        colors=dict(
            key=dict(team=hex_ramp("team"), team2=hex_ramp("team2"), skin=hex_ramp("skin_tone")),
            team={team: dict(team=hex_ramp(main), team2=hex_ramp(second)) for team, (main, second) in TEAMS.items()},
            skin={name: hex_ramp(name) for name in ("skinl", "skin", "skinb", "skind")},
        ),
        bodies={},
        mounts={},
        heads={},
        weapons=list(WEAPONS),
        classes=classes,
        uniques=UNIQUES,
        paths=PATHS,
    )


def export(folder):
    """Writes all layers and modular.json into the folder -> the content of modular.json."""

    def save(a, path):
        os.makedirs(os.path.dirname(os.path.join(folder, path)), exist_ok=True)
        save_png(a, os.path.join(folder, path))

    layers = describe()
    for name, look in (CLASSES | BODIES).items():
        sheet, layers["bodies"][name] = body_sheet(look)
        save(sheet, f"bodies/{name}.png")
    for name, look in MOUNTS.items():
        sheet, seats = mount_sheet(look)
        layers["mounts"][name] = dict(seat=seats)
        save(sheet, f"mounts/{name}.png")
    for name, look in HEADS.items():
        head_id = name.replace("_", "-")
        layers["heads"][head_id] = dict(skin=look["skin"] if name in PLAYABLE | CHILDREN else None)
        save(head_sheet(look), f"heads/{head_id}.png")
    for name, kind in WEAPONS.items():
        save(weapon_sheet(kind), f"weapons/{name}.png")
    save(shadow_layer(False), "shadow-small.png")
    save(shadow_layer(True), "shadow-large.png")
    with open(os.path.join(folder, "modular.json"), "w", encoding="utf-8", newline="\n") as file:
        json.dump(layers, file, ensure_ascii=False)
    return layers
