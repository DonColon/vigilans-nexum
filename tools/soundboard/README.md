# Soundboard

A page that plays every sound effect, on its own and in the sequences of the game. Useful to judge a new sound next to the others.

```bash
npm run soundboard
```

It loads the sounds and `sounds.json` straight from `src/assets/audio/`, where `tools/sound-generator/export_sounds.py` writes them. Reload the page after an export.

| File | Content |
|---|---|
| `sequences.ts` | the sequences, as seconds and sound ids, and the pace of the sets |
| `main.ts` | the page: playback, timeline, notes |
| `requests.ts` | the form and the list of what is missing, shared with the artboard |
| `page.ts` | small helpers for elements and canvases, shared with the artboard and the level editor |
| `theme.css` | colours and scrollbars, shared with both too |

A sound that repeats a lot, such as a step, is a set of files the game plays in turn. **Play** plays the whole set, so a note is about all of it.

**Change** marks a sound and takes a note. **Add sound** asks for one that is missing, by `category/name` and a description. **Copy feedback** copies both as a list. Everything stays in the browser until then.

To have the feedback carried out, paste the list behind `/soundboard` in Claude Code: the [skill](../../.claude/skills/soundboard/SKILL.md) changes and adds the recipes in the [sound generator](../sound-generator/README.md) and exports the sounds.

## Hosting

`npm run soundboard:build` writes the page with all its assets to `tools/soundboard/dist`. The folder is static and runs on any web server, in a subfolder too. Whoever opens it copies their feedback and sends it back.

The [artboard](../artboard/README.md) does the same for tiles and units.
