# Unit sprites

Python scripts that draw every unit sprite of the game.

```bash
py -3.13 -m venv tools/art-generator/.venv   # once, on Windows
tools/art-generator/.venv/Scripts/python -m pip install -r tools/art-generator/requirements.txt
tools/art-generator/.venv/Scripts/python tools/art-generator/sprites/export_sprites.py
```

| Output | Content |
|---|---|
| `src/assets/sprites/<group>/` | finished figures: people in clothes of their own, and creatures. One PNG each, listed in `sprites.json` |
| `src/assets/sprites/modular/` | body, head, weapon and mount as layers of their own, described in `modular.json` |
| `tools/art-generator/sprites/output/` | overview of all sprites, animated mounts. Not versioned, recreated by every run |

An export overwrites the files it writes and deletes nothing in `src/assets`: when a sprite is renamed or dropped, remove its old PNG by hand. `test/tools/GeneratedAssets.spec.ts` finds leftovers.

The game puts the layers together in `src/game/units` (`content/SpriteLayers.ts`, `view/UnitSprite.ts`): the field `sprite` of a unit sheet names its head or a finished figure. A figure with a body of its own in its class (`uniques`) wears that. It loads only the pictures listed at the top of `src/asset.manifest.ts`. Units on foot only so far.

## Files

| File | Content |
|---|---|
| `colors.py` | skin tones, outline and the colours of figures |
| `shapes.py` | shapes that figures and mounts are built from |
| `figure.py`, `diagonal.py` | the figure seen straight and diagonally |
| `traits.py`, `mancer.py` | what a class wears |
| `weapons.py`, `mounts.py`, `creatures.py` | weapons, mounts, and beast, golem and wraith |
| `masters.py` | the classes and which traits they have |
| `roster.py` | every finished figure with its look |
| `modular.py` | the layers for `modular.json` |
| `export_sprites.py` | writes everything |

## Format

32 × 32 on foot, 48 × 48 mounted, beast and golem. PNG with a palette (`save_png` in `../lib.py`). 4 frames in 4 rows: idle diagonal, walk down, walk diagonally left, walk up. Right is the mirrored left row.

## Rules

- Bright gold (`gold` in `../lib.py`) is reserved for Nexus symbols and the threads of the bond. Crests and flags use `ochre`.
- `rng(...)` seeds from the names it is given: renaming one changes the art.

## Modular units

Mount, body, head and weapon as separate layers (paper doll), all 48 × 48. The [unit builder](../../unit-builder/README.md) shows them assembled.

- The **body** and the **mount** come from the class, the **head** and skin tone from the figure, the **weapon** from the equipment.
- There are: citizen, 18 base classes, 29 master classes, plus the classes between them that are drawn so far (`BETWEEN` in `masters.py`). 28 heads of playable figures and 3 of them as children, 4 of the rich children of chapter 1 (`RICH_CHILDREN` in `roster.py`, each with clothes of its own), one of the red soldier, 8 heads for enemies, 20 weapons, 5 mounts.
- **Master bodies of their own** (`uniques` in `modular.json`): Dardan and Hasan have a variant for each of the 29 master classes, Tifa for Divine Monk, Aylin for Celestial Valkyrie. `paths` holds the fixed class paths of Tifa and Aylin.
- **Class clothes in fixed colours**, whatever the side: `OWN_BODIES` and `OWN_HEADS` in `masters.py`. The red soldier wears them as an Armored Knight.
- A class is drawn as layers only, never as a finished figure in every team colour.
- New traits or other colours for a master class: table `MASTERS` in `masters.py`, one function per trait in `traits.py`.
- `modular.json` holds the anchor points per frame, the draw order, team colours and skin tones. The foot point is at (24, 44).
- Compose each unit once and cache the result, not anew in every frame.
- **Mancer classes:** the element is in the cut, cloth and colour of the clothes, with a few small particles on foot. Both are in `mancer.py`, one function each per element. There are no particles in the saddle.
- **Mounts** are drawn stocky (`mounts.py`): horse 32, flying mounts 36 pixels wide, about 40 high. A unit occupies one tile and rises above it, so draw units row by row from top to bottom.
