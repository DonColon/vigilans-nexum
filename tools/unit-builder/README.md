# Unit Builder

A page that puts a unit together from body, head, weapon and mount, and shows it animated in all four views. Useful to judge a new class, head or team colour before it goes into the game.

```bash
npm run unit-builder
```

It loads the layers and `modular.json` straight from `src/assets/sprites/modular/`, where `tools/art-generator/sprites/export_sprites.py` writes them. Reload the page after an export.

| File | Content |
|---|---|
| `compose.js` | the assembly: `bodyFor()` picks the body, `compose()` draws one frame. The game does the same in `src/game/units`, for units on foot; keep both alike. |
| `main.js` | the page: choices, tiles, animation |
| `grass.png` | background of the preview |

The page has to run through this command: opened as a file, the browser refuses to read the pixels it needs for the team colours.
