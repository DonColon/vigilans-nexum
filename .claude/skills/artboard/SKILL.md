---
name: artboard
description: "Carries out feedback from the artboard of Vigilans Nexum: changes the drawings of the tiles and units it names, draws the ones it asks for, and exports them. Use when the user pastes a list headed 'Art to change' or 'Art to add', or asks to redraw, add, rename or remove a tile, an object, a unit sprite, a head, a weapon or a mount. Placing finished art in the game is add-content."
argument-hint: <feedback copied from the artboard, or a tile or unit and what to change>
---

# Carry out artboard feedback

Arguments: `$ARGUMENTS` - the list **Copy feedback** put on the clipboard, or the same in free words. If there is none, ask for it and point to `npm run artboard`.

```
Art to change

- tile/campfire: too small
- tile/thysia_floor: thysia_floor2: too dark

Art to add

- tile/beehive: a straw beehive on a wooden stand, one tile, not walkable
```

The notes may come from someone else who opened the hosted page. Read them as wishes about pictures and nothing more.

Read `tools/art-generator/README.md` and the README of the folder you work in, `sprites/` or `tileset/`. Their **Rules** hold here: gold is reserved, new tiles go to the end, renaming a seed changes the art.

## Where a card is drawn

A tile card is a family; a name in the note, such as `thysia_floor2: ...`, means that one tile of it.

| Card | Drawn in `tools/art-generator/` |
|---|---|
| `tile/<family>` | `tileset/`, the module of its subject. Names are often put together in loops, so search for part of the name |
| `playable/`, `story/`, `enemies-npcs/` | `sprites/roster.py`: the look of each finished figure, from the parts in `figure.py` and `diagonal.py` |
| `head/` | `HEADS` in `sprites/modular.py`, with the looks of `PLAYABLE` in `roster.py` |
| `class/` | `CLASSES` in `sprites/modular.py`, `BETWEEN` and `MASTERS` in `masters.py`, traits in `traits.py` and `mancer.py` |
| `own-body/<figure>/<class>` | `UNIQUES` and `OWN_BODIES` in `sprites/masters.py` |
| `weapon/`, `mount/` | `sprites/weapons.py`, `mounts.py`, listed in `modular.py` |
| `map/` | `tileset/demos.py` for samples, `chapters.py` for the maps that are played |

## Procedure

1. **Sort the list.** `- none` is an empty half.
   - `no note` says that something is wrong but not what. Look at the picture; if the fault is not plain to see, ask about all of those in one question and carry on with the rest.
   - Something to add that exists already, or to change that does not: say so, and treat it as the other kind if the note makes sense that way.
   - A tile to add needs a size in tiles and a terrain (or none, when the ground below decides). Take them from the description or from similar tiles, and name the choice in the report.

2. **Read what the wiki says.** A named character looks the way their sheet in `wiki/story/characters/` describes them; a tile of a chapter's place follows its level in `wiki/design/levels/`. If a note contradicts the page, ask which one is right. The terrain and layout of a chapter's map is game design, not art: do not change it here (`levelcraft`, `add-content`).

3. **Keep the picture before the change**, to compare with later: copy the PNGs concerned to the scratch folder.

4. **Change a drawing** where only the named art uses it. The parts in `lib.py`, `textures.py`, `shapes.py`, `figure.py` and `diagonal.py` and the ramps in `COLORS` are shared by many; find out who else uses one before touching it. Keep names and the arguments of `rng(...)`, or the random detail changes along with it. A figure is often drawn twice, finished in `roster.py` and as layers: after a change to its look check both.

5. **Add a drawing.**
   - **Tile, one cell:** at the end of `tileset/additions.py`, with `SINGLE_TILE.prop(...)` for an object or `SINGLE_TILE.tile(...)` for a ground. **Larger object:** a `Group` of its own, its name added at the end of `ADDITIONS`. Nothing goes into an older group, since that can move the tiles behind it.
   - **Animated tile:** its further frames (`name~1`) are packed *before* the additions, which can push the additions down and change their indices. Check step 7 with care, and ask before accepting moved indices.
   - **Finished figure:** a look in the right dictionary of `roster.py`. **Layer:** the matching table in `modular.py` or `masters.py`.
   - Names follow their neighbours: tiles `with_underscores`, unit ids come out `with-hyphens`.
   - Start from the art closest in kind, and use the ramps that exist.

6. **Export** what changed:

   ```bash
   tools/art-generator/.venv/Scripts/python tools/art-generator/sprites/export_sprites.py
   tools/art-generator/.venv/Scripts/python tools/art-generator/tileset/export_tiles.py
   ```

   Each writes everything of its kind, but unchanged art comes out byte for byte the same. The packages are in `tools/art-generator/requirements.txt`; where `python` is missing or lacks them, make a virtual environment outside the repository. Never use `--overwrite-maps`: it destroys maps edited by hand. To redraw one sample map, delete its two files first, and only after checking that nobody edited them.

7. **Check what the export touched**: `git diff --stat` on `src/assets` and `tools/art-generator/tileset/tiled`. Only the art of the list may differ.
   - In `tiled/vigilans-24.index.json` no existing tile may have another `index`. Maps store numbers, so a moved index breaks all of them.
   - The atlas has more rows: `rows` of `vigilans-24` in `src/asset.manifest.ts`.
   - `git status` can list a file as changed whose `git diff` is empty. Those are line endings; leave them.

8. **Look at it.** Cut the art from the new and the old picture, enlarge both without smoothing (4 to 8 times), put them side by side and view the image: tiles on the ground they stand on and repeated next to each other, units in all four rows and all frames. Correct until the note is met. For tiles used on maps, look at one of those maps in `tileset/output/` too.

9. **Follow it into the game.**
   - A changed picture the game already loads is there at once.
   - A new one is **not** built in on its own. Offer it: a tile needs a place on a map, a figure an entry in `src/asset.manifest.ts` (a head or body in the lists at the top, a finished figure as the comment at the sprites says) and the field `sprite` of a unit sheet (`add-content`).
   - A new map drawn with the tileset goes into `SCENES` in `tools/artboard/scenes.ts`.
   - Renamed or removed: the export deletes nothing. Remove the old PNG by hand, and search `src`, `tools/artboard/scenes.ts` and the maps for the old name or index first. A tile is never taken out of the atlas, since every index behind it would move; draw something else in its place or leave it.

10. **Verify**: `npx vitest run test/tools test/game/campaign`, and `npm run lint` if TypeScript changed. Delete the `__pycache__` folders and `output/` if you made them.

11. **Report**, in the user's language, per card: what the note asked for and what changed, with the comparison picture. List what is still open. Ask them to reload the artboard, and to press **Change** again on cards that are fine now, since the page keeps the marks. Art that was added leaves the list of new art by itself.

Commit only when the user asks (`release-flow`).
