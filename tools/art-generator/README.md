# Art generator

Python scripts that draw the art of the game and write it into `src/assets`.

| Folder | Draws |
|---|---|
| [sprites](sprites/README.md) | unit sprites, finished and as layers |
| [tileset](tileset/README.md) | the tileset, sample maps, light layers, files for Tiled |

Both draw with the tools and colours of `lib.py`; its docstring explains the short letters the drawing code uses.

```bash
py -3.13 -m venv tools/art-generator/.venv   # once, on Windows
tools/art-generator/.venv/Scripts/python -m pip install -r tools/art-generator/requirements.txt
tools/art-generator/.venv/Scripts/python tools/art-generator/sprites/export_sprites.py
tools/art-generator/.venv/Scripts/python tools/art-generator/tileset/export_tiles.py
```

To try the unit layers out, run `npm run unit-builder` ([unit builder](../unit-builder/README.md)).

To look at everything and collect feedback on it, run `npm run artboard` ([artboard](../artboard/README.md)).
