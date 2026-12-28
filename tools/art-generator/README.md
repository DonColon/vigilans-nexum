# Art generator

Python scripts that draw the art of the game and write it into `src/assets`.

| Folder | Draws |
|---|---|
| [sprites](sprites/README.md) | unit sprites, finished and as layers |
| [tileset](tileset/README.md) | the tileset, sample maps, light layers, files for Tiled |

```bash
pip install -r tools/art-generator/requirements.txt
python tools/art-generator/sprites/export_sprites.py
python tools/art-generator/tileset/export_tiles.py
```

To try the unit layers out, run `npm run unit-builder` ([unit builder](../unit-builder/README.md)).
