# Level editor

A page to sketch a level roughly, so that Claude can build it, and to look at the levels of the game and change them by hand: tiles, light, units, houses, doors, chests, the objective and the battle area. It works like [Tiled](https://www.mapeditor.org) and draws with the code and the art of the game.

```bash
npm run level-editor
```

On the left stand the battles of `campaign.json` by chapter, and below them the drafts. **Save** (Ctrl+S) writes the changed documents straight into `src/assets/data`. Nothing is written before that, and `git diff` shows what was. Reload the game to see it there.

| Tab | What it does |
|---|---|
| Sketch | the idea, rough areas, notes on the map, all of it to copy for Claude |
| Level | place in the campaign and title, size of the map, objective, battle, area |
| Tiles | layers, tileset and tools |
| Units and things | select, drag, add and delete units, deploy tiles, houses, doors and chests, from the map or the lists; fields for what is changed often, the whole entry as JSON for the rest |
| Lights | click to add a light, drag to move it; the colour of the whole map |

A click on the heading of a section folds it away.

## Sketches

Make a new level or open one, and say under **Sketch** what you mean:

- **Idea**: a few sentences on what happens.
- **Draw**: forest, water, path, wall, house, mountain, as areas. Which tiles that becomes is decided when the level is built. The right mouse button erases.
- **Notes**: click or drag on the map and write what belongs there.
- Units can be placed under **Units and things**; they are part of what is copied.

**Copy for Claude** puts all of it on the clipboard as text. Paste it in Claude Code. **Save** keeps the sketch in `tools/level-editor/sketches/`, where the game never sees it. **Sketch** at the top shows or hides it on the map.

## New levels

1. **New level** asks for a name, which its files get too, and for the map: a new one covered with one ground, a copy of another, or one that exists. A map that several levels share changes in all of them.
2. The level is a **draft**: it is saved to files, but the game does not load it and a build does not ship it. **Discard** forgets it as long as it was never saved; after that, delete its files.
3. **Add to the campaign** puts it behind the last battle, as a chapter of its own. There it gets its titles, and can be moved or taken out again. Saving writes `campaign.json` and enters the files in `src/asset.manifest.ts`.

Conversations are not written here; a new level gets an empty document for them.

## Tiles

- **Layers**: the topmost comes first in the list. Everything is painted on the chosen layer only. Layers can be added, renamed, moved up and down, and deleted. The box in front of a name hides a layer in the editor, not in the game; **Highlight** dims all others.
- **Tileset**: click a tile, drag over several to take them as one stamp, or double-click to take a whole object. **Find a tile** goes to a tile by its name.
- **Terrains** join their edges by themselves: water, paths, walls. **Houses** are built whole over the rectangle that is dragged on the map.
- Tools: **Stamp** (B), **Rectangle** (R), **Fill** (F), **Erase** (E). With **Random**, each tile is any one of the chosen ones, to mix the variants of a ground.
- The **right mouse button** takes tiles from the map, on the chosen layer; drag for more than one.
- The terrain follows from the tiles. **Terrain** at the top shows it.

The edge between map and panels can be dragged, for more room for the tileset. Below the map stands what is wrong with the level; what the game could not load is not saved. When a file was changed outside the editor in the meantime, saving asks before it overwrites it.

## Good to know

- The levels of the chapters are **game design**: the wiki leads (`wiki/design/levels/`), and `test/game/campaign/Level01.spec.ts` holds the first level tile by tile. A change to its layout changes the page and the spec too.
- The [art generator](../art-generator/tileset/README.md) keeps maps that exist, so it does not undo work done here. `--overwrite-maps` does. `chapters.py` and the `.tmx` files for Tiled do not learn of a change.
- The first save of a generated map writes it with one row of tiles per line, so that diff is long. The ones after it only show what changed.
- A new level belongs to a page in `wiki/design/levels/`; name it in the `wiki` field of the deployment.
- New units, items and conversations are not made here, see the skill `add-content`.

## Files

| File | Content |
|---|---|
| `store.ts` | the server's side: reads the documents and writes them back, and keeps the asset manifest complete |
| `sketch.ts` | the sketch and its text for Claude |
| `tiles.ts` | changes to a tile map |
| `level.ts` | what stands on a map, and what is wrong with a level |
| `main.ts`, `form.ts` | the page, and the parts its panels are made of |

`catalog.ts` and `drawing.ts` come from the [artboard](../artboard/README.md), the colours and scrollbars from `theme.css` of the [soundboard](../soundboard/README.md). The specs are in `test/tools/LevelEditor.spec.ts`.
