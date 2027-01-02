---
name: add-content
description: "Adds or changes game content of Vigilans Nexum as JSON under src/assets/data: units, enemies, bosses, classes, weapons, staves, items, placements, objectives, conversations, houses, doors, chests, maps, scenarios, chapters. Use to add, move, rename or retune any of them in the game. New behaviour in code is create-game-feature; designing the content in the wiki is statcraft, levelcraft or storycraft."
argument-hint: <unit | class | weapon | item | placement | conversation | house | lock | scenario> <what>
---

# Add game content

Arguments: `$ARGUMENTS` - the first word is the kind of content, the rest says what it is (a name, a place, a purpose). If the kind is missing, work it out from the request; if what is being added is unclear, ask one question and proceed.

**Content is data, never code.** Everything the game plays is a JSON document under `src/assets/data`, fetched at runtime by the `AssetLoader` from the ids in `src/asset.manifest.ts` and parsed by a loader in `src/game/<feature>/content/`. A new character, weapon or house is a document plus its wiring - no TypeScript, unless the request is really a new *mechanic* (a new item effect, a new win condition, a new behaviour), in which case say so and use the `create-game-feature` skill for that part.

## Sources of truth

**What** the content is comes from the wiki, **how** it is written down from the loader. Read the page first and name it in the document's `wiki` field:

| Content | Page | When it is missing or silent |
|---|---|---|
| Unit sheet | `wiki/story/characters/` (person, stats, class path) | `charactercraft`, then `statcraft` |
| Class, weapon, item, tome | `wiki/design/catalog/` | *Systemarbeit* in `wiki/CLAUDE.md` |
| Deployment, objective, houses, locks, map | `wiki/design/levels/` | `levelcraft` |
| Conversation | the chapter in `wiki/story/chapters/` | `storycraft` |

A gap is reported, not filled: ask whether to settle it in the wiki first or to go on with provisional values. Shipped numbers that differ from the page have drifted; say so.

Every shape below is checked against a loader that throws a `GameError` with a plain-English message when a document is wrong. Read the loader for the kind you are adding before writing the document, and read [shapes.md](shapes.md) for the field-by-field reference:

| Kind | Document | Loader | Asset id |
|---|---|---|---|
| Unit sheet | `units/<id>.unit.json` | `src/game/units/content/UnitSheets.ts` (`buildUnit`) | `unit-<id>` |
| Class / weapon / item | `catalog/{classes,weapons,items}.json` | `src/game/units/content/UnitCatalog.ts` | `catalog-classes`, `catalog-weapons`, `catalog-items` |
| Deployment (placements + objective + capacity / slots) | `deployments/<scenario>.deployment.json` | `src/game/units/content/Deployments.ts`, `src/game/objective/content/Objectives.ts`, `src/game/ai/content/Behaviours.ts`, `src/game/prepare/rules/Preparation.ts` | `deployment-<scenario>` |
| Conversations | `conversations/<scenario>.conversations.json` | `src/game/talk/content/Conversations.ts` | `conversations-<scenario>` |
| Cutscenes (optional) | `cutscenes/<scenario>.cutscenes.json` | `src/game/cutscene/content/Cutscenes.ts` | `cutscenes-<scenario>` |
| Houses | `houses/<scenario>.houses.json` | `src/game/visit/content/Houses.ts` | `houses-<scenario>` |
| Doors + chests | `locks/<scenario>.locks.json` | `src/game/locks/content/Locks.ts` | `locks-<scenario>` |
| Tile map | `maps/<name>.tilemap.json` | `src/game/map/content/TileMapFormat.ts` | `map-<name>` |
| Campaign (chapters in order) | `campaign/campaign.json` | `src/game/campaign/content/Campaigns.ts` | `campaign` |

Everything a document refers to by id must exist where the loader looks it up - see *Cross-references* below. The loaders check most of these at startup; a few (a deployment naming a unit with no sheet, a reward naming no item) only fail when that unit or house is reached, so check them yourself.

## Procedure

1. **Read the loader and the shipped example.** Open the loader from the table and one existing document of the kind (`dardan-niveli.unit.json`, `bellum-duel.deployment.json`, ...). Note every `throw new GameError` - each is a rule the document must satisfy. Copy the shipped document's key order and formatting (tabs, one field per line, `format` and `version` first).

2. **Write the document** under `src/assets/data/<kind>/`. Ids are kebab-case and unique across their kind. Text the player reads (`name`, `description`, `ability`, conversation and house `text` / `speaker`) is content and stays in the document - localised text is a `{ "de": ..., "en": ... }` object with **both** locales; interface strings (menu rows, labels) are not content and go through `i18n` instead (`i18n-sync` skill).

3. **Wire it**, according to the kind:
   - **A new file** (unit sheet, scenario document, map) needs an entry in the `BattleMap` bundle of `src/asset.manifest.ts` (`{ id, type: "json", url: "/data/<kind>/<file>" }` - the url is rooted at `src/assets`) **and** the same document imported and seeded under the same id in `vitest.setup.ts`, or the running game and the specs disagree.
   - **A catalog entry** (class, weapon, item) is a key in the existing catalog file; nothing to wire.
   - **A placement, conversation, house or lock** is an entry in the scenario's existing document; nothing to wire.
   - **A new scenario / chapter** means one document of each scenario kind (deployment, conversations, houses, locks - the latter three may hold empty lists), each listed in the manifest as `<kind>-<scenario>`, plus a chapter entry in `campaign/campaign.json` - `{ "id": "<scenario>", "title": { "de", "en" }, "map": "<name>" }` - at its place in the order. The chapter's `map` is what picks the tile map (`map-<name>` must be in the manifest); the deployment's own `map` field is informational. Which scenario a battle reads comes with `map:ready` (see `src/game/map/content/Scenario.ts`); nothing is hard-coded. A chapter entry may add `"continues": true` (another battle of the chapter before it, under its number) and `"prologue": true` (nobody falls for good, each battle hands out its own packs, nothing reaches the first entry that is not a prologue). The shipped chapters are `bellum-duel` and `bellum-brawl` on `market-square` and `bellum-soldier` on `bellum-orphanage-war` (all chapter 1, the prologue), and the bare map builds `bellum-duel`. The specs fight on their own content, `test/support/SpecContent.ts` (scenarios `spec`, `chapter-one`, `chapter-two` on plain maps), so a change to `campaign.json` or a shipped deployment is checked in `test/game/campaign/Level01.spec.ts`, not by every flow spec.

4. **Check the cross-references** yourself, in both directions:
   - A unit's `class` is in `classes.json`; its `weapon` is in `weapons.json` **and** of a `type` the class's `weaponTypes` lists (a cleric wields a `staff`, not a sword); every `inventory` id is a weapon or an item; the pack (the equipped weapon plus the inventory) holds at most 8.
   - A placement's `unit` has a sheet **and** a manifest / setup entry; its `column`, `row` lie inside the map and on a passable tile; no two placements share a tile; a `behaviour` is `charge` or `hold` (an unknown one is logged and falls back to the default: `hold` for a `boss`, `charge` otherwise).
   - The objective's `win` is `rout` or `seize`; a seize names a `column` and `row` (without them it falls back to a rout and logs why).
   - A conversation's `between` names two distinct unit ids, and each page's `speaker` is one of them; the `talk` feature only offers the row when both stand adjacent and the pair has not talked yet.
   - A house's / chest's `reward` is a weapon or item id; a house's `column`, `row` is the door tile, knocked from a tile beside it; a door's or chest's tile is the lock itself (a door is opened from beside, a chest from on top). Two houses or two locks may not share a tile.
   - `openDoor` / `openFrame` are frame indices into the map's own tileset (`vigilans-24`: 48 columns, the names with their indices are in `tools/art-generator/tileset/tiled/vigilans-24.index.json`) - the closed art is whatever the map layer already shows at that tile.
   - A tile map's `tileTerrain` maps every frame the terrain layer uses to a terrain; anything unmapped is `defaultTerrain`. A house, lock or objective tile should be passable (`plain`, `forest`, `bush`, `mountain`, `fort`); a door tile is a `wall` until opened.

5. **Tune, not just fill.** Stats follow the Radiant Dawn formulas in `src/game/combat/rules/CombatMath.ts`: hit = weapon hit + dex×2 + luck/2 (+ triangle), avoid = attack speed×2 + luck, damage = str + might − def (+ terrain). When adding an enemy or weapon, work one matchup against the shipped units by hand and say what it comes to - an enemy that cannot hit or cannot be hurt is a content bug. Growths are percentages (0-100 per stat); caps are what a promoted unit tops out at; a base-class level is 1-20.

6. **Verify**, and fix what fails:
   - `npx vitest run test/game/units test/game/<feature of the kind>` - the shipped documents are what those specs build from, so a broken one fails here first.
   - `npx vitest run` - a new unit in the deployment changes what every flow spec sees on the map (who stands where, who the enemy phase attacks), so the whole suite is the real check.
   - `npm start` and see it in the game (`verify-in-browser` skill): the unit on its tile, the door open, the conversation offered.

7. **Report**: the files written, every id introduced, the matchup numbers from step 5, and anything left open (art frames chosen by eye, German text to check).

To make a level, move units or change tiles and lights by hand, the user has `npm run level-editor` ([README](../../../tools/level-editor/README.md)); it saves into the same documents.

## A sketch from the level editor

A message that begins with `Level sketch: <level>` was copied from there. It is what the user means, not a finished level: the drawing says where forest or water is, not which tiles; units stand about where they should.

1. Read the text; where it says that not everything is saved, it is newer than the files.
2. The level is design, so its page in `wiki/design/levels/` comes first, with `levelcraft`: ask what the sketch leaves open, then write the page.
3. Build the level from the page by the procedure above. Keep the places and the shape of the sketch; say where you left it and why.
4. The sketch in `tools/level-editor/sketches/` stays until the user has seen the level.

## Definition of done

- [ ] Document parses: `format` and `version` right, every required field present, ids unique
- [ ] Every id it names resolves (class, weapon type vs class, items, units, rewards, tiles)
- [ ] New files listed in `src/asset.manifest.ts` **and** seeded in `vitest.setup.ts` under the same id
- [ ] Localised text carries both `de` and `en`
- [ ] Names, numbers and text match the wiki page, `wiki` names it; gaps and provisional values reported
- [ ] Full suite green against the baseline taken before the change
- [ ] Seen in the running game

## Pitfalls that have bitten

- A unit sheet may leave out `stats.movement`; the class fills it in. `growths.movement` and `maxStats.movement` are all but never written (movement does not grow).
- `experience` on a sheet is 0-99; 100 is a level-up and the loader rejects it.
- A `staff` is a weapon: it lives in `weapons.json` with `type: "staff"`, `might` is the HP it restores on top of the healer's magic, and `experience` is what one use earns (0 on anything swung).
- An item has exactly one effect: `heal` (a number or `"full"`), `boost` (a partial stat record), or `unlocks` (`"door"` or `"chest"`). Do not combine them.
- Map coordinates are `column`, `row`, zero-based, row-major.
- Placements are read at `map:ready`; edit the deployment and reload the page, no build step.
- A placement may carry an `id` - what the unit goes by on the map - so one generic sheet (`older-child`) stands several times as `older-child-1`, `older-child-2`; ids must be unique within a sheet. A player placement may be `required: true` (the preparations screen keeps it on the map); the sheet may name a `capacity` and extra deploy `slots` for units the roster brings that it does not name.
- The eight Vigilant Knights are `units/<wiki-slug>.unit.json` (`dardan-niveli`, `hasan-eyletmez`, `maksimo-auditore`, `ivan-grussinskin`, `leona-kaori`, `lina-yukari`, `mikael-flaco`, `marven-camini`), all Citizens (sword / lance / axe / bow / staff). The short-id sheets in `test/support/units` (`dardan`, `hasan`, `bandit`, ...) are fixtures the specs are written against - they are not in the game, so do not place or retune them for the campaign.
- The screen shows about 27×15 tiles (1280×720 at 48 px). A smaller map is centred with bands around it; a bigger one (`market-square`, 31×31) scrolls with the cursor (`MapCameraSystem`), so no display change is needed. An empty cell (`-1`) takes `defaultTerrain`, and frame 0 is the sheet's one blank tile - which is how a Tiled map tells empty walkable ground (0, mapped `plain`) from an empty roof (-1, default `wall`).
