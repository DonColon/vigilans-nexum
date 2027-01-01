# Art generator

Python scripts that draw the art of the game and write it into `src/assets`.

| Folder | Draws |
|---|---|
| [sprites](sprites/README.md) | unit sprites, finished and as layers |
| [tileset](tileset/README.md) | the tileset, sample maps, light layers, files for Tiled |
| `logo/` | a logo for the title screen, 16 frames, not shown in the game at the moment: `letters.py` holds the letters as polygons, `export_logo.py` the gold, the swords, the thread and the light |
| `title/` | `emblem.py` draws the golden chi, the emblem of the game, and `export_icons.py` makes the icons of the tab and the installed game from it, `export_start.py` the sheet of the start screen. `draw_title.py` draws the parts of the title screen in its stages, and `export_title.py` puts them on one sheet per stage with a list of how they move. When the size of a sheet changes, change it in `src/asset.manifest.ts` too |

All draw with the tools and colours of `lib.py`; its docstring explains the short letters the drawing code uses.

```bash
py -3.13 -m venv tools/art-generator/.venv   # once, on Windows
tools/art-generator/.venv/Scripts/python -m pip install -r tools/art-generator/requirements.txt
tools/art-generator/.venv/Scripts/python tools/art-generator/sprites/export_sprites.py
tools/art-generator/.venv/Scripts/python tools/art-generator/tileset/export_tiles.py
tools/art-generator/.venv/Scripts/python tools/art-generator/logo/export_logo.py
tools/art-generator/.venv/Scripts/python tools/art-generator/title/export_icons.py
tools/art-generator/.venv/Scripts/python tools/art-generator/title/export_start.py
tools/art-generator/.venv/Scripts/python tools/art-generator/title/export_title.py
```

To try the unit layers out, run `npm run unit-builder` ([unit builder](../unit-builder/README.md)).

To look at everything and collect feedback on it, run `npm run artboard` ([artboard](../artboard/README.md)).
