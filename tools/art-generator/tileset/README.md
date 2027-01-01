# Tileset

Python scripts that draw the tileset and lay out the maps of the chapters and twelve sample maps.

```bash
py -3.13 -m venv tools/art-generator/.venv   # once, on Windows
tools/art-generator/.venv/Scripts/python -m pip install -r tools/art-generator/requirements.txt
tools/art-generator/.venv/Scripts/python tools/art-generator/tileset/export_tiles.py
```

| Output | Content |
|---|---|
| `src/assets/tilesets/vigilans-24.webp` | the atlas: 24 × 24 pixels per tile, 48 columns, `index = row × 48 + column` from 0. Lossless; it has too many colours for a PNG with a palette |
| `src/assets/data/maps/*.tilemap.json` | the maps in the engine's format, their light in the field `lighting` |
| `src/assets/data/tilesets/vigilans-24.animations.json` | which tiles move: their frames, their pace, and whether each starts at a frame of its own (`SCATTER` in `export_tiles.py`, for fires) |
| `tools/art-generator/tileset/tiled/` | the tileset for Tiled with a copy of the atlas as PNG, autotiles, animations and terrain ids, the list of names with their indices, the same maps as `.tmx` |
| `tools/art-generator/tileset/output/` | previews and the entry for the asset manifest. Not versioned, recreated by every run |

**Existing maps are kept**, in `src/assets/data/maps` as well as in `tiled/maps`, so an export never destroys work done by hand. A map that has no field `lighting` yet gets it added, everything else in the file stays. `--overwrite-maps` generates all of them anew. To redraw a single map, delete its two files and run the export.

## Files

| File | Content |
|---|---|
| `textures.py`, `autotile.py` | textures without a seam, and how the edges of an autotile find themselves |
| `registry.py` | the list of all tiles; every module below adds its own |
| `grounds.py`, `transitions.py`, `nature.py`, `ways.py`, `houses.py`, `interiors.py`, `monuments.py`, `objects.py`, `ships.py`, `mechanisms.py`, `effects.py`, `nexus.py`, `interface.py`, `additions.py` | the tiles by subject |
| `atlas.py` | puts all tiles into one picture, in the order it imports the modules: the order decides the indices |
| `maps.py` | `Map`: lays tiles, houses and light on a map |
| `chapters.py`, `demos.py` | the maps of the chapters, the samples |
| `export_tiles.py` | writes everything |

To add an object of one tile, draw it in `additions.py`:

```python
@SINGLE_TILE.prop("example", "wall")
def example(a):
    fill(a, 4, 8, 19, 20, COLORS["wood"][3])
```

## In Tiled

Open the `.tmx` files in `tiled/maps/` directly. Paint paths, water, cliffs, forest, walls and carpets with the terrain tool, the transitions set themselves. There is no converter from `.tmx` to the engine's `.tilemap.json` yet: a map changed in Tiled does not reach the game by itself.

## In the game

The tileset is registered as `vigilans-24` in `src/asset.manifest.ts`; when the atlas grows, its number of rows changes there too (`output/asset-manifest-entry.json`). A tile is drawn at exactly twice its size.

The maps the chapters are fought on are in `chapters.py`, the samples in `demos.py`. The samples are not in the manifest. **The terrain of a chapter's map is game design**: `test/game/campaign/Level01.spec.ts` holds it tile by tile.

`tint` and `light(...)` of a map become its field `lighting`; the game computes the light from it (`src/game/lighting`). `lightmap()` in `maps.py` draws the same light for the previews, so a change to the steps or the dither belongs in both.

A map names the first frame of an animated tile; the game does the rest (`src/game/map/content/TileAnimations.ts`).

## Rules

- Bright gold (`gold` in `../lib.py`) is reserved for Nexus symbols and the threads of the bond. Crests and flags use `ochre`.
- New tiles always go to the end of the atlas (`additions.py`), so existing indices stay valid.
- `rng(...)` seeds from the names it is given: renaming one changes the art. `SEEDS` in `../lib.py` keeps the seeds of names that were translated.

## Notes on single tiles

- **Thysia:** limewashed houses on sandstone floor (`thysia_floor0` to `5`, trims `thysia_trim_h` and `_v`).
- **Jetties:** autotiles `jetty` and `jetty_lengthwise`, `jetty_threshold_*` for the step onto the shore. On cells next to the shore, choose the variant without an edge on the land side.
- **Ships:** autotile `ship` for decks of any size, below it a row of `hull_side_l`, `_m` or `_porthole`, `_r`. Boarding planks: `plank_v_*`, `plank_h_*`.
- **Bow and stern** taper tile by tile. Either paint the deck in that shape with the autotile `ship` and put a `hull_side_*` below every lower edge, or take the finished pieces `ship_tip_left_*` and `_right_*` for 3, 4 or 5 rows of deck.
