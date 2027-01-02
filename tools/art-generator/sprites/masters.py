"""Master classes: traits per class, described once and combinable with every base body."""

import math

import numpy as np

from colors import OUTLINE
from figure import layer_look, make_look
from lib import COLORS, fill, line, pixel
from roster import CHILDREN, CITIZENS, PLAYABLE, RICH_CHILDREN
from shapes import bar, blade_wing, lay, polygon, tube
from traits import BEHIND, trait


@trait("rays", layer=BEHIND)
def rays(a, cx, ty, **_):
    for i in range(9):
        an = math.pi * (i / 8)
        X, Y = cx + math.cos(an) * (12 if i % 2 == 0 else 10), ty - 3 - math.sin(an) * (11 if i % 2 == 0 else 9)
        line(a, int(cx + math.cos(an) * 4), int(ty - 3 - math.sin(an) * 4), int(X), int(Y), COLORS["ochre"][4])
        line(a, int(cx + math.cos(an) * 4) + 1, int(ty - 3 - math.sin(an) * 4), int(X) + 1, int(Y), COLORS["cream"][5])


@trait("high_collar", layer=BEHIND)
def high_collar(a, cx, ty, up, key, **_):
    if not up:
        r = COLORS[key]
        polygon(
            a,
            [(cx - 8, ty - 5), (cx - 3, ty - 1), (cx + 3, ty - 1), (cx + 9, ty - 5), (cx + 6, ty + 3), (cx - 6, ty + 3)],
            lambda x, y: r[4 if x < cx - 4 else 3 if x < cx + 4 else 2],
            r[0],
        )


@trait("ribbons", layer=BEHIND)
def ribbons(a, cx, ty, stride, up, key, **_):
    if not up:
        r = COLORS[key]
        for side, y in ((1, 0), (1, 4)):
            tube(a, [(cx + 3, ty + 3 + y, 1.5), (cx + 8 - stride, ty + 5 + y, 1.5), (cx + 11 - stride, ty + 9 + y, 1)], r)


@trait("canister", layer=BEHIND)
def canister_beside(a, cx, ty, up, **_):
    if not up:
        tube(a, [(cx + 6, ty + 1, 2.6), (cx + 6, ty + 7, 2.6)], COLORS["iron"])
        fill(a, cx + 5, ty - 3, cx + 7, ty - 2, COLORS["ochre"][3])


@trait("winglets", layer=BEHIND)
def winglets(a, cx, ty, up, key, **_):
    if not up:
        r = COLORS[key]
        blade_wing(a, (cx + 4, ty + 3), (cx + 12, ty - 3), 4, r)
        blade_wing(a, (cx - 3, ty + 3), (cx - 10, ty - 3), 3.4, r)


@trait("plate")
def plate(a, cx, ty, mid, up, broad, key, **_):
    r = COLORS[key]
    tube(a, [(cx, ty + 2.6, 3.5 + broad), (cx, ty + 5.4, 2.9 + broad)], r)
    if not up:
        fill(a, mid - 1, ty + 2, mid, ty + 3, r[5])
        fill(a, cx - 3, ty + 7, cx + 3, ty + 7, r[1])
        fill(a, mid, ty + 1, mid, ty + 6, r[2])


@trait("gorget")
def gorget(a, cx, ty, key, **_):
    r = COLORS[key]
    fill(a, cx - 4, ty - 1, cx + 4, ty, r[3])
    fill(a, cx - 4, ty - 1, cx, ty - 1, r[5])
    fill(a, cx + 3, ty, cx + 4, ty, r[1])


@trait("large_pads")
def large_pads(a, cx, ty, shoulders, key, **_):
    r = COLORS[key]
    for x, radius in shoulders:
        tube(a, [(x, ty + 0.8, radius + 0.9), (x, ty + 2, radius + 0.7)], r)
        fill(a, int(x - 2), int(ty + 4), int(x + 2), int(ty + 4), COLORS["ochre"][4 if x < cx else 2])


@trait("tips")
def tips(a, cx, ty, shoulders, key, **_):
    r = COLORS[key]
    for x, radius in shoulders:
        side = -1 if x < cx else 1
        polygon(a, [(x - 2, ty), (x + 2, ty), (x + side * 3.5, ty - 5)], lambda X, Y: r[5 if X < x else 3], OUTLINE)


@trait("horns")
def horns(a, cx, ty, shoulders, **_):
    for x, radius in shoulders:
        side = -1 if x < cx else 1
        for i in range(6):
            fill(
                a,
                int(x + side * (1 + [0, 1, 2, 2, 2, 1][i])),
                ty - 1 - i,
                int(x + side * (1 + [0, 1, 2, 2, 2, 1][i])) + 1,
                ty - 1 - i,
                COLORS["cream"][4 if i < 4 else 2],
            )


@trait("feathers")
def feathers(a, cx, ty, key, **_):
    r = COLORS[key]
    for i, x in enumerate(range(cx - 7, cx + 8, 2)):
        h = 3 + (i % 2)
        fill(a, x, ty, x + 1, ty + h - 1, r[4 if x < cx else 3])
        pixel(a, x, ty + h, r[2])
        pixel(a, x + 1, ty + h - 1, r[2])
    fill(a, cx - 5, ty - 1, cx + 5, ty - 1, r[5])


@trait("fins")
def fins(a, cx, ty, shoulders, key, **_):
    r = COLORS[key]
    for x, radius in shoulders:
        side = -1 if x < cx else 1
        polygon(
            a,
            [(x, ty - 1), (x + side * 6, ty - 3), (x + side * 5, ty + 2), (x + side * 3, ty + 4), (x, ty + 4)],
            lambda X, Y: r[5 if int(Y) % 3 == 0 else 3],
            r[0],
        )


@trait("stole")
def stole(a, cx, ty, hip, foot, seat, mid, up, key, **_):
    if not (seat and up):
        r = COLORS[key]
        y1 = min(hip + 5, foot - 2) if not seat else hip - 1
        if up:
            fill(a, cx - 4, ty, cx + 3, ty + 1, r[4])
        else:
            for x in (mid - 3, mid + 2):
                fill(a, x, ty, x + 1, y1, r[4])
                fill(a, x + 1, ty, x + 1, y1, r[3])
                fill(a, x, y1, x + 1, y1, COLORS["ochre"][4])
                pixel(a, x, ty + 4, COLORS["ochre"][3])


@trait("beads")
def beads(a, ty, mid, up, **_):
    if not up:
        for i, (x, y) in enumerate(((-3, 1), (-3, 3), (-2, 4), (-1, 5), (1, 5), (2, 4), (3, 3), (3, 1))):
            pixel(a, mid + x, ty + y, COLORS["leather"][1])
            pixel(a, mid + x, ty + y, COLORS["wood" if i % 2 else "cream"][4])


@trait("fur_shoulder")
def fur_shoulder(a, cx, ty, **_):
    r = COLORS["fur"]
    x = cx + 4.5
    tube(a, [(x - 2, ty + 0.5, 2), (x, ty + 1, 2.9), (x + 1, ty + 4, 2.2)], r)
    for i in range(5):
        pixel(a, int(x) - 2 + i, ty + 4 + (i % 2), r[1])


@trait("runes")
def runes(a, cx, ty, foot, seat, **_):
    y = foot - 3 if not seat else ty + 6
    for x, e in zip((cx - 5, cx - 2, cx + 1, cx + 4), ("fire", "aero", "water", "geo")):
        fill(a, x, y - 1, x + 1, y, COLORS[e][4])
        pixel(a, x, y - 1, COLORS[e][5])


@trait("flames")
def flames(a, cx, stride, foot, seat, key, **_):
    if not seat:
        r = COLORS[key]
        for x in range(cx - 6, cx + 7):
            h = [3, 5, 2, 4, 6, 3][(x + cx + stride) % 6]
            for k in range(h):
                if a[foot - 1 - k, x, 3]:
                    pixel(a, x, foot - 1 - k, r[2 if k < h - 2 else 4 if k == h - 1 else 3])


@trait("stars")
def stars(a, cx, ty, mid, up, **_):
    if up:
        for x, y in ((-3, 4), (1, 6), (-1, 9), (3, 10), (-3, 12), (1, 14)):
            if a[min(47, ty + y), cx + x, 3]:
                pixel(a, cx + x, ty + y, COLORS["lux"][5])
    else:
        for x, y in ((-2, 2), (1, 4), (-1, 6)):
            pixel(a, mid + x, ty + y, COLORS["lux"][5])


@trait("wire")
def wire(a, cx, ty, foot, seat, up, **_):
    if not seat and not up:
        for i, x in enumerate((cx - 9, cx - 7, cx - 5)):
            line(a, cx - 6, ty + 9, x, foot - 1, COLORS["silver"][4 - i % 2])


@trait("chest_strap")
def chest_strap(a, ty, hip, mid, key, **_):
    silver = COLORS["silver"]
    r = COLORS[key]
    for x0, x1 in ((mid - 3, mid + 3), (mid + 3, mid - 3)):
        line(a, x0, ty + 1, x1, hip - 2, r[3])
    fill(a, mid - 1, ty + 3, mid, ty + 4, silver[4])


@trait("canister")
def canister(a, cx, ty, up, **_):
    if up:
        tube(a, [(cx - 2, ty + 2, 2.2), (cx - 2, ty + 7, 2.2)], COLORS["iron"])
        tube(a, [(cx + 2.5, ty + 2, 2.2), (cx + 2.5, ty + 7, 2.2)], COLORS["iron"])
        fill(a, cx - 3, ty, cx - 1, ty, COLORS["ochre"][4])
        fill(a, cx + 2, ty, cx + 4, ty, COLORS["ochre"][3])


@trait("pteryges")
def pteryges(a, cx, hip, seat, **_):
    if not seat:
        r = COLORS["leather"]
        for i, x in enumerate(range(cx - 5, cx + 6, 2)):
            fill(a, x, hip, x + 1, hip + 3, r[4 if i % 2 else 3])
            pixel(a, x, hip + 3, COLORS["ochre"][4])
            pixel(a, x + 1, hip + 3, COLORS["ochre"][2])


@trait("round_shield", "long_shield")
def back_shield(a, cx, ty, up, name, key, **_):
    r = COLORS[key]
    x = int(cx + 7) if not up else int(cx - 7)
    y = ty + 6
    b = np.zeros_like(a)
    if name == "round_shield":
        for yy in range(-6, 7):
            for xx in range(-6, 7):
                h = math.hypot(xx, yy)
                if h <= 6:
                    pixel(
                        b,
                        x + xx,
                        y + yy,
                        COLORS["ochre"][4 if xx + yy < 0 else 2] if h > 4.6 else r[4 if xx + yy < -3 else 3 if xx + yy < 4 else 2],
                    )
        fill(b, x - 1, y - 1, x + 1, y + 1, COLORS["ochre"][4])
        pixel(b, x - 1, y - 1, COLORS["ochre"][5])
    else:
        for i in range(17):
            hw = [3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 2, 1][i]
            bar(b, x - hw, y - 6 + i, x + hw, y - 6 + i, r, 3)
            pixel(b, x - hw, y - 6 + i, COLORS["silver"][5])
            pixel(b, x + hw, y - 6 + i, COLORS["silver"][2])
        fill(b, x, y - 5, x, y + 8, COLORS["silver"][4])
        fill(b, x - 2, y - 1, x + 2, y - 1, COLORS["silver"][4])
    lay(a, b, OUTLINE)


@trait("hood_collar")
def hood_collar(a, cx, ty, key, **_):
    r = COLORS[key]
    tube(a, [(cx - 4, ty + 0.5, 1.8), (cx, ty + 1.3, 1.8), (cx + 4, ty + 0.5, 2)], r)


@trait("armored_fist")
def armored_fist(a, cx, ty, q, broad, **_):
    for x in ((cx - 6, cx + 4) if q else (cx - 6, cx + 6)):
        x = int(x + (broad if x > cx else -broad))
        fill(a, x - 1, ty + 5, x + 2, ty + 8, COLORS["iron"][3])
        fill(a, x - 1, ty + 5, x, ty + 5, COLORS["iron"][5])
        fill(a, x + 2, ty + 6, x + 2, ty + 8, COLORS["iron"][1])


@trait("net")
def net(a, cx, hip, seat, up, **_):
    if not seat and not up:
        for x in range(cx + 1, cx + 6):
            for y in range(hip - 1, hip + 5):
                if (x + y) % 2 == 0:
                    pixel(a, x, y, COLORS["thatch"][4])


# Base bodies and their colours; a master class names them as "@main", "@second" and so on.
BASES = {
    "": dict(main="team", second="team2", metal="iron", cape="team2", pads="team", traits=()),
    "dardan_": dict(main="navy", second="blackarm", metal="silver", cape="navy", pads="silver", traits=("cape_hem:silver", "thread")),
    "hasan_": dict(main="iron", second="hblack", metal="hgray", cape="hblack", pads="hgray", traits=(), broad=1, fur=1),
    "tifa_": dict(main="crimson", second="hdbrown", metal="silver", cape="crimson", pads="crimson", traits=("sash_red", "gauntlet")),
    "aylin_": dict(main="crimson", second="blackarm", metal="blackarm", cape="crimson", pads="ochre", traits=("cape_hem:ochre",)),
}


def master(look, weapon, mount, title, traits=(), **parts):
    """look: coat, plate, robe, wild or light, the cut of the class. parts: what differs from that cut."""
    return dict(look=look, weapon=weapon, mount=mount, title=title, traits=traits, parts=parts)


MASTERS = {
    "sword-saint": master("coat", "sword", None, "Aetherblade", ("stole:cream",), pads="@pads"),
    "blade-dancer": master("wild", "sword", None, "Vortex Reaver", ("ribbons:aero", "coat_skirt:@main", "bandages"), pants="@second"),
    "astra-knight": master("plate", "sword", "horse", "Starforged", ("stars", "gorget:star_blue"), pads="star_blue", cape="star_blue"),
    "griffon-lord": master("plate", "sword", "griffon", "Grypharion", ("feathers:hbrown",), pads="@pads", cape="@cape"),
    "sentinel": master("plate", "lance", None, "Dragoon of Zoah", ("long_shield:green", "gorget:@metal"), pads="green", cape="@cape"),
    "armored-general": master(
        "plate", "lance", None, "Imperator", ("large_pads:@metal", "gorget:@metal", "plate:@metal"), broad=1, cape="red"
    ),
    "aegis-knight": master("plate", "lance", "horse", "Oathguard", ("long_shield:cold",), pads="cold", cape="white"),
    "pegasus-lord": master("plate", "lance", "pegasus", "Elyssar", ("feathers:wings",), pads="@pads", cape="white"),
    "warmonger": master("wild", "axe", None, "Ravager", ("tips:iron", "chest_strap:leather"), broad=1, pads="bloodred", cape="bloodred"),
    "spartan": master("wild", "axe", None, "Wolf of Sparta", ("plate:ochre", "pteryges", "round_shield:red"), cape="red", pants="leather"),
    "colossus-knight": master("plate", "axe", "horse", "Titanheart", ("large_pads:dark", "tips:silver", "plate:dark"), broad=1),
    "wyvern-lord": master("plate", "axe", "wyvern", "Drakoryn", ("horns", "plate:slate"), pads="slate", cape="membran"),
    "deadeye": master("coat", "bow", None, "Vigilant Outlaw", ("quiver", "hood_collar:red"), jacket="leather", coat="leather"),
    "hunterblade": master("light", "bow", None, "Dreadslayer", ("quiver", "fur_shoulder", "pouches"), jacket="forest", cape="forest"),
    "pavise-warden": master("plate", "bow", "horse", "Ironbulwark", ("long_shield:iron", "quiver"), pads="iron"),
    "kinshi-lord": master("light", "bow", "kinshi", "Zephyros", ("quiver", "feathers:kinshif"), jacket="cream", pads="@pads"),
    "nightveil": master(
        "light",
        "knife",
        None,
        "Nocturnal",
        ("hood_collar:purple", "pouches"),
        jacket="blackarm",
        cape="purple",
        pants="blackarm",
        boots="blackarm",
    ),
    "puppeteer": master("coat", "knife", None, "Whisperer of Varnel", ("wire", "high_collar:purple"), jacket="purple", coat="purple"),
    "enforcer": master(
        "wild", "gauntlet", None, "Punisher", ("armored_fist", "chain"), broad=1, pants="blackarm", boots="blackarm", pads="iron"
    ),
    "divine-monk": master(
        "light", "battle-staff", None, "Enlightened One", ("coat_skirt:cream", "beads", "stole:cream", "bandages"), pants="cream"
    ),
    "warfire-vanguard": master(
        "coat",
        "artillery",
        None,
        "Hellfire Bastion",
        ("cartridges", "canister", "gorget:fire"),
        jacket="hdbrown",
        coat="hdbrown",
        pads="fire",
    ),
    "siege-breaker": master(
        "plate", "artillery", None, "Living Fortress", ("large_pads:iron", "plate:iron", "canister", "cartridges"), broad=1
    ),
    "behemoth": master("wild", "chain", None, "Legiana", ("fur_collar", "horns", "chain"), broad=1, pads="fur", cape="fur"),
    "leviathan": master("wild", "chain", None, "Lagiacrus", ("fins:sea", "net", "plate:sea", "chain"), pants="sea", boots="sea"),
    "celestial-valkyrie": master("plate", "sword", "horse", "Valkyros", ("winglets:wings", "stole:lux"), pads="@pads", cape="white"),
    "arch-bishop": master(
        "robe", "staff", None, "Voice of Aurevia", ("stole:@main", "high_collar:cream"), top="white", trim="ochre", cape="cream"
    ),
    "arcanist": master("robe", "tome-pyro", None, "Avatar", ("runes", "high_collar:@cape", "beads"), trim="cream", cape="@cape"),
    "radiant-monarch": master("robe", "tome-lux", None, "Aurelius", ("rays", "large_pads:cream", "stole:lux"), trim="ochre", cape="white"),
    "shadow-monarch": master(
        "robe",
        "tome-umbra",
        None,
        "Ashborn",
        ("flames:umbra", "tips:umbra", "high_collar:umbra"),
        top="blackarm",
        trim="purple",
        cape="umbra",
    ),
}

BETWEEN = {
    "martial-monk": (
        layer_look(top="team", pants="cream", belt="team2", gloves="iron", traits=("bare", "sash", "beads")),
        dict(rank="intermediate", weapon="gauntlet", mount=None),
    ),
    "martial-saint": (
        layer_look(
            top="team",
            jacket="cream",
            pants="cream",
            belt="team2",
            gloves="iron",
            pads="team2",
            traits=("coat_skirt:cream", "sash", "beads"),
        ),
        dict(rank="advanced", weapon="battle-staff", mount=None),
    ),
    "valkyrie": (
        layer_look(top="team", arm="iron", pads="team", pants="team2", cape="team2", traits=("coat_skirt:team",)),
        dict(rank="advanced", weapon="sword", mount="horse"),
    ),
    "lance-cavalier": (
        layer_look(top="team", arm="iron", pads="team"),
        dict(rank="intermediate", weapon="lance", mount="horse"),
    ),
    "armored-knight": (
        layer_look(top="team", arm="iron", pads="team", pants="iron", boots="iron", broad=1, trim="team", shield="team"),
        dict(rank="advanced", weapon="lance", mount=None),
    ),
    "pegasus-knight": (
        layer_look(top="team", arm="team", pads="silver"),
        dict(rank="advanced", weapon="lance", mount="pegasus"),
    ),
    "griffon-knight": (
        layer_look(top="team", arm="iron", pads="team"),
        dict(rank="advanced", weapon="sword", mount="griffon"),
    ),
    "wyvern-knight": (
        layer_look(top="team", arm="iron", pads="team"),
        dict(rank="advanced", weapon="axe", mount="wyvern"),
    ),
}

# Figures whose class clothes have colours of their own, whatever side they are on.
RED_SOLDIER = dict(
    arm="bloodred", top="blackarm", pads="bloodred", pants="bloodred", boots="bloodred", broad=1, trim="blackarm", shield="bloodred"
)
OWN_HEADS = {"red_soldier": make_look(head="great_helm", **RED_SOLDIER)}


def worn_by(figure, entry):
    """The look of a master class c on the base body b."""
    base = BASES[figure]

    def resolve(v):
        return base.get(v[1:], v) if isinstance(v, str) and v[:1] == "@" else v

    parts = dict(top=base["main"], pants=base["second"], boots="blackarm", gloves="leather", belt="leather")
    look = entry["look"]
    x = []
    if figure == "tifa_":
        parts["gloves"] = "silver"
        parts["boots"] = "leather"
    if look == "coat":
        parts["jacket"] = base["second"]
        x.append("coat")
    if look == "plate":
        parts.update(arm=base["metal"], pads=base["pads"], boots=base["metal"], gloves=None)
    if look == "robe":
        parts.update(robe=1, gloves=None)
    if look == "wild":
        x.append("bare")
    if look == "light":
        parts["jacket"] = base["second"]
    if base.get("broad"):
        parts["broad"] = 1
    for part, v in entry["parts"].items():
        parts[part] = resolve(v)
    coat = parts.pop("coat", None) or parts.get("jacket")
    x = ["coat:" + coat if e == "coat" else e for e in x]
    # personal figures: the figure's colour leads, the class colour sits in the shoulders and traits
    if figure in ("dardan_", "hasan_"):
        if look in ("coat", "light") and parts.get("jacket") == "cream":
            parts["jacket"] = base["second"]
        if parts.get("cape") in ("red", "white", "cream", "forest"):
            parts["cape"] = base["cape"]
        if parts.get("top") == "white":
            parts["top"] = base["main"]
        if figure == "dardan_" and "cape" not in parts and look != "wild":
            parts["cape"] = "navy"
    if figure == "aylin_":
        parts["cape"] = "crimson"
        x.append("coat_skirt:crimson")
    x += [e.split(":")[0] + (":" + resolve(e.split(":")[1]) if ":" in e else "") for e in entry["traits"]]
    if base.get("fur"):
        if look not in ("plate", "robe") and not any(e.startswith("plate") for e in x):
            x.insert(0, "mail_shirt")
        if not any(e.split(":")[0] in ("large_pads", "feathers", "hood_collar", "fur_collar", "gorget", "rays") for e in x):
            x.append("fur_collar")
    if "cape" not in parts:
        x = [e for e in x if not e.startswith("cape_hem")]
    return layer_look(**parts, traits=tuple(x) + tuple(e for e in base["traits"] if not (e.startswith("cape_hem") and "cape" not in parts)))


MASTER_BODIES = {name: worn_by("", master) for name, master in MASTERS.items()}
UNIQUES = {
    **{figure: {name: f"{figure}_{name}" for name in MASTERS} for figure in ("dardan", "hasan")},
    "tifa": {"divine-monk": "tifa_divine-monk"},
    "aylin": {"celestial-valkyrie": "aylin_celestial-valkyrie"},
}
OWN_BODIES = {"red-soldier": {"armored-knight": layer_look(**RED_SOLDIER)}}


def clothes_of(figure):
    """What somebody wears, as a body: the look without the head and what is in the hand."""
    return layer_look(**{part: value for part, value in (PLAYABLE | RICH_CHILDREN)[figure].items() if part not in ("hair", "hair_color", "skin", "beard", "weapon", "ribbon")})


PATHS = {"tifa": ["martial-monk", "martial-saint", "divine-monk"], "aylin": ["valkyrie", "celestial-valkyrie"]}

# Every body beyond the base classes, and what the classes need to be listed.
BODIES = {name: look for name, (look, _) in BETWEEN.items()} | MASTER_BODIES
for figure, variants in UNIQUES.items():
    for name, torso in variants.items():
        BODIES[torso] = worn_by(f"{figure}_", MASTERS[name])
for figure, looks in OWN_BODIES.items():
    UNIQUES[figure] = {name: f"{figure}_{name}" for name in looks}
    BODIES |= {f"{figure}_{name}": look for name, look in looks.items()}
for figure in CITIZENS:
    UNIQUES.setdefault(figure, {})["citizen"] = f"{figure}_citizen"
    BODIES[f"{figure}_citizen"] = clothes_of(figure)
for child in RICH_CHILDREN:
    head = child.replace("_", "-")
    UNIQUES[head] = {"citizen": f"{head}_citizen"}
    BODIES[f"{head}_citizen"] = clothes_of(child)
for child in CHILDREN:
    UNIQUES[child.replace("_", "-")] = {"citizen": f"{child.removesuffix('_child')}_citizen"}
CLASS_LIST = {name: dict(entry, body=name) for name, (_, entry) in BETWEEN.items()} | {
    name: dict(rank="master", body=name, mount=master["mount"], weapon=master["weapon"], title=master["title"])
    for name, master in MASTERS.items()
}
