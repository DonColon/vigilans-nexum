"""Writes the atlas and the maps to src/assets, the Tiled files with a copy of the atlas to tiled/ and previews to output/.

Maps that exist already are kept, since they may have been edited by hand; they only get the field "lighting" when they
have none. --overwrite-maps generates them anew.
Run: python tools/art-generator/tileset/export_tiles.py [--overwrite-maps]  (needs numpy and Pillow, see README.md)
"""

import json
import os
import shutil
import sys
from xml.sax.saxutils import quoteattr

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # for lib.py, which the sprites share

from atlas import ANIMATIONS, ATLAS, COLUMNS, PLACES, ROWS, TERRAIN, tile_index  # noqa: E402
from chapters import CHAPTERS  # noqa: E402
from demos import SAMPLES, kala, velinor  # noqa: E402
from lib import TILE, over, scale  # noqa: E402
from maps import LAYERS  # noqa: E402
from registry import AUTOTILES, TILES  # noqa: E402

ASSETS = os.path.join(HERE, "..", "..", "..", "src", "assets")
TILED = os.path.join(HERE, "tiled")
PREVIEW = os.path.join(HERE, "output")
SCATTER = ("blaze", "campfire", "torch")  # a lone fire starts at a frame of its own in the game
TERRAIN_COLORS = ["#7fa653", "#b39570", "#c09d6d", "#4b7d8e", "#888b8c", "#8d3236", "#354d80", "#47306e", "#587d4b", "#dfcb9b"]
XML = '<?xml version="1.0" encoding="UTF-8"?>'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(text)


def save(image, path, **options):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path, **options)


def write_names():
    """The list of names with their indices."""
    names = {}
    for name, tile in TILES.items():
        if "~" not in name:
            _, _, w, h = PLACES[name]
            names[name] = dict(index=tile_index(name), width=w, height=h, terrain=tile["terrain"], group=tile["group"])
    write(f"{TILED}/vigilans-24.index.json", json.dumps(names, ensure_ascii=False, indent=1))


def tiles_by_index():
    """-> {index: the tile a cell of the atlas belongs to}"""
    return {tile_index(name, i, j): tile for name, tile in TILES.items() for j in range(PLACES[name][3]) for i in range(PLACES[name][2])}


def pace(tile):
    """Milliseconds per frame."""
    return 260 if any(word in tile["group"] for word in ("water", "sea", "wharf", "canal")) else 160


def write_animations(by_index):
    """One list of frames per tile, grouped by pace."""
    groups = {}
    for first in sorted(ANIMATIONS):
        tile = by_index[first]
        groups.setdefault((pace(tile), tile["name"] in SCATTER), []).append(ANIMATIONS[first])
    lines = ",\n".join(
        f'\t\t{{ "duration": {duration}, "scatter": {json.dumps(scatter)}, "tiles": {json.dumps(tiles)} }}'
        for (duration, scatter), tiles in sorted(groups.items())
    )
    write(
        f"{ASSETS}/data/tilesets/vigilans-24.animations.json",
        '{\n\t"format": "vigilans-tile-animations",\n\t"version": 1,\n\t"groups": [\n' + lines + "\n\t]\n}\n",
    )


def tiled_tile(index, tile):
    """A tile of the tileset file: its name, terrain and animation."""
    text = f'<properties><property name="name" value={quoteattr(tile["name"])}/>'
    if index in TERRAIN:
        text += f'<property name="terrain" value="{TERRAIN[index]}"/>'
    text += "</properties>"
    if index in ANIMATIONS:
        text += "<animation>" + "".join(f'<frame tileid="{i}" duration="{pace(tile)}"/>' for i in ANIMATIONS[index]) + "</animation>"
    return f' <tile id="{index}">{text}</tile>'


def tiled_terrain(name, tiles, color):
    """An autotile as a terrain, so that Tiled sets its edges."""
    whole = tile_index(tiles[255])
    lines = [
        f'  <wangset name={quoteattr(name)} type="mixed" tile="{whole}">'
        f'<wangcolor name={quoteattr(name)} color="{color}" tile="{whole}" probability="1"/>'
    ]
    for m, tile_name in tiles.items():
        sides = ",".join("1" if m >> bit & 1 else "0" for bit in range(8))
        lines.append(f'   <wangtile tileid="{tile_index(tile_name)}" wangid="{sides}"/>')
    return [*lines, "  </wangset>"]


def write_tiled_tileset(by_index):
    lines = [
        XML,
        f'<tileset version="1.10" tiledversion="1.10.2" name="vigilans-24" tilewidth="{TILE}" tileheight="{TILE}"'
        f' tilecount="{COLUMNS * ROWS}" columns="{COLUMNS}">',
        f' <image source="vigilans-24.png" width="{COLUMNS * TILE}" height="{ROWS * TILE}"/>',
        *(tiled_tile(index, by_index[index]) for index in sorted(by_index) if "~" not in by_index[index]["name"]),
        " <wangsets>",
    ]
    for i, (name, tiles) in enumerate(AUTOTILES.items()):
        lines += tiled_terrain(name, tiles, TERRAIN_COLORS[i % len(TERRAIN_COLORS)])
    write(f"{TILED}/vigilans-24.tsx", "\n".join([*lines, " </wangsets>", "</tileset>"]))


def tiled_map(m, layers):
    lines = [
        XML,
        f'<map version="1.10" tiledversion="1.10.2" orientation="orthogonal" renderorder="right-down" width="{m.w}" height="{m.h}"'
        f' tilewidth="{TILE}" tileheight="{TILE}" infinite="0" nextlayerid="{len(LAYERS) + 1}" nextobjectid="1">',
        ' <tileset firstgid="1" source="../vigilans-24.tsx"/>',
    ]
    for number, layer in enumerate(layers, 1):
        rows = (m.layers[layer][row * m.w : (row + 1) * m.w] for row in range(m.h))
        lines += [
            f' <layer id="{number}" name="{layer}" width="{m.w}" height="{m.h}"><data encoding="csv">',
            ",\n".join(",".join(str(index + 1) for index in row) for row in rows),
            "</data></layer>",
        ]
    return "\n".join([*lines, "</map>"])


def game_map(m, layers):
    """The map in the engine's format."""
    used = {index for layer in layers for index in m.layers[layer]}
    lighting = m.lighting()
    return json.dumps(
        dict(
            format="vigilans-tilemap",
            version=1,
            **({"wiki": m.wiki} if m.wiki else {}),
            columns=m.w,
            rows=m.h,
            tileWidth=TILE,
            tileHeight=TILE,
            tileset="vigilans-24",
            background="#241b28",
            layers=[dict(name=layer, tiles=m.layers[layer]) for layer in layers],
            tileTerrain={str(index): TERRAIN[index] for index in sorted(used) if index in TERRAIN},
            defaultTerrain="wall",
            **({"lighting": lighting} if lighting else {}),
        )
    )


def add_lighting(path, lighting):
    """Adds the field at the end of a map that has none, the rest of the file stays as it is."""
    with open(path, encoding="utf-8", newline="") as file:
        text = file.read()
    if lighting is None or "lighting" in json.loads(text):
        return
    end = text.rstrip()
    body = end[:-1].rstrip()
    gap = end[len(body) : -1]
    write(path, body + ("," + gap + "\t" if gap else ", ") + '"lighting": ' + json.dumps(lighting) + end[len(body) :] + text[len(end) :])


def write_map(m, overwrite):
    """-> how many of its two files were kept."""
    map_id = m.name.replace("_", "-")
    layers = [layer for layer in LAYERS if any(index >= 0 for index in m.layers[layer])]
    game_path = f"{ASSETS}/data/maps/{map_id}.tilemap.json"
    kept = 0
    for path, text in ((f"{TILED}/maps/{map_id}.tmx", tiled_map(m, layers)), (game_path, game_map(m, layers))):
        if os.path.exists(path) and not overwrite:
            kept += 1
        else:
            write(path, text)
    add_lighting(game_path, m.lighting())
    return kept


def preview_maps(pictures, columns=3, width=720, height=480, gap=12):
    """All maps side by side, each cropped to its middle."""
    rows = -(-len(pictures) // columns)
    sheet = Image.new("RGB", (columns * (width + gap) + gap, rows * (height + gap) + gap), (28, 24, 36))
    for i, a in enumerate(pictures):
        image = Image.fromarray(a).convert("RGB")
        left, top = max(0, (image.width - width) // 2), max(0, (image.height - height) // 2)
        image = image.crop((left, top, left + min(width, image.width), top + min(height, image.height)))
        x, y = gap + i % columns * (width + gap), gap + i // columns * (height + gap)
        sheet.paste(image, (x + (width - image.width) // 2, y + (height - image.height) // 2))
    save(sheet, f"{PREVIEW}/all-maps.png")


def preview_atlas():
    a = np.zeros_like(ATLAS)
    a[...] = (58, 52, 68, 255)
    over(a, ATLAS)
    save(Image.fromarray(a), f"{PREVIEW}/atlas.png")


def preview_motion(m, name):
    frames = [scale(m.lit_picture(frame), 2).convert("RGB").quantize(255, dither=0) for frame in range(4)]
    frames[0].save(f"{PREVIEW}/{name}.gif", save_all=True, append_images=frames[1:], duration=220, loop=0)


def write_manifest_entry():
    """What src/asset.manifest.ts has to say about the atlas."""
    layout = {"type": "grid", "tileWidth": TILE, "tileHeight": TILE, "columns": COLUMNS, "rows": ROWS}
    entry = {"id": "vigilans-24", "type": "image", "subtype": "spritesheet", "url": "/tilesets/vigilans-24.webp", "layout": layout}
    write(f"{PREVIEW}/asset-manifest-entry.json", json.dumps([entry], indent=2))


def main():
    overwrite = "--overwrite-maps" in sys.argv[1:]
    shutil.rmtree(PREVIEW, ignore_errors=True)
    # Too many colours for a palette. WebP is less than half the size, but not every Tiled opens it.
    save(Image.fromarray(ATLAS), f"{ASSETS}/tilesets/vigilans-24.webp", lossless=True, quality=100, method=6)
    save(Image.fromarray(ATLAS), f"{TILED}/vigilans-24.png")
    by_index = tiles_by_index()
    write_names()
    write_animations(by_index)
    write_tiled_tileset(by_index)

    pictures = []
    kept = 0
    for lay_out in SAMPLES + CHAPTERS:
        m = lay_out()
        kept += write_map(m, overwrite)
        pictures.append(m.lit_picture())
        save(scale(pictures[-1], 2).convert("RGB"), f"{PREVIEW}/{m.name.replace('_', '-')}.png")
    preview_maps(pictures)
    preview_atlas()
    preview_motion(velinor(), "animated-velinor")
    preview_motion(kala(), "animated-kala")
    write_manifest_entry()

    print(sum("~" not in name for name in TILES), "tiles and objects,", len(AUTOTILES), "autotiles,", len(pictures), "maps")
    if kept:
        print("kept", kept, "existing map files, --overwrite-maps generates them anew")


if __name__ == "__main__":
    main()
