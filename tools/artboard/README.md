# Artboard

A page that shows all the art of the game and collects feedback on it: the maps with their moving tiles, their light and units on them, every unit from all sides, and every tile. The counterpart of the [soundboard](../soundboard/README.md).

```bash
npm run artboard
```

It loads the pictures straight from `src/assets/`, where the scripts of the [art generator](../art-generator/README.md) write them, and the names of the tiles from `tools/art-generator/tileset/tiled/`. Reload the page after an export.

| File | Content |
|---|---|
| `scenes.ts` | the maps, the units that stand on them, the grounds to choose from |
| `catalog.ts` | the cards: which tiles belong together and how they are laid out, which layers make a unit |
| `drawing.ts` | loading pictures, putting units together, light; the level editor uses it too |
| `main.ts` | the page: drawing, animation, notes |

- **Change** marks a card and takes a note. **Add art** asks for something that is missing, by `category/name` and a description. **Copy feedback** copies both as a list. Everything stays in the browser until then.
- A click on a tile in a card adds its name to the note.
- A click on a map names everything that lies there; each name leads to its card.

Units made of layers are put together by `compose.ts` of the [unit builder](../unit-builder/README.md), which is also the page to try out combinations.

To have the feedback carried out, paste the list behind `/artboard` in Claude Code: the [skill](../../.claude/skills/artboard/SKILL.md) changes and adds the drawings in the art generator and exports them.

The form for missing art is `requests.ts` of the soundboard.

## Hosting

`npm run artboard:build` writes the page with all its assets to `tools/artboard/dist`. The folder is static and runs on any web server, in a subfolder too. Whoever opens it copies their feedback and sends it back.
