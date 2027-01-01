# Soundboard

A page with two halves. **Sounds** plays every sound effect, on its own and in the sequences of the game. **Songs** is for sketching music and listening to it.

```bash
npm run soundboard
```

It loads the sounds and `sounds.json` straight from `src/assets/audio/`, where `tools/sound-generator/export_sounds.py` writes them. Reload the page after an export.

| File | Content |
|---|---|
| `sequences.ts` | the sequences, as seconds and sound ids, and the pace of the sets |
| `main.ts` | the page: playback, timeline, notes |
| `songs.ts` | the songs page: list, tracks, the grid of notes |
| `song.ts` | what a song is, and the text for Claude |
| `synth.ts` | plays a song in the browser |
| `store.ts` | reads and writes `songs/` for the page, on the desk only |
| `songs/` | the songs, one `<id>.song.json` each |
| `requests.ts` | the form and the list of what is missing, shared with the artboard |
| `page.ts` | small helpers for elements and canvases, shared with the artboard and the level editor |
| `theme.css` | colours and scrollbars, shared with both too |

A sound that repeats a lot, such as a step, is a set of files the game plays in turn. **Play** plays the whole set, so a note is about all of it.

**Change** marks a sound and takes a note. **Add sound** asks for one that is missing, by `category/name` and a description. **Copy feedback** copies both as a list. Everything stays in the browser until then.

To have the feedback carried out, paste the list behind `/soundboard` in Claude Code: the [skill](../../.claude/skills/soundboard/SKILL.md) changes and adds the recipes in the [sound generator](../sound-generator/README.md) and exports the sounds.

## Songs

A song has an idea in words, tempo, key and length, and up to eight tracks with an instrument each. Click notes into the grid, pull them longer, drag them elsewhere; the right mouse button deletes. **Play** gives a simple preview. **Save** writes `songs/<id>.song.json`; what is not saved stays in the browser.

**Copy for Claude** copies the song as text. Paste it in Claude Code to have it worked out: harmonies, accompaniment and transitions. The same file is what the [sound generator](../sound-generator/README.md) plays on its better instruments:

```bash
tools/sound-generator/.venv/Scripts/python tools/sound-generator/export_songs.py title-screen
```

**Finished version** plays the result. It is as old as the last export.

A note is `[start, length, tone, loudness]`, counted in quarters of a beat; loudness goes from 0 to 1 and may be left out. Tones are written with flats only.

## Hosting

`npm run soundboard:build` writes the page with all its assets to `tools/soundboard/dist`. The folder is static and runs on any web server, in a subfolder too. Whoever opens it copies their feedback and sends it back. Songs can be changed and copied there, but not saved.

The [artboard](../artboard/README.md) does the same for tiles and units.
