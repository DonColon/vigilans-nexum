# Sound generator

Python scripts that compute the sound effects of the game and write them into `src/assets/audio`.

```bash
py -3.13 -m venv tools/sound-generator/.venv   # once, on Windows
tools/sound-generator/.venv/Scripts/python -m pip install -r tools/sound-generator/requirements.txt
tools/sound-generator/.venv/Scripts/python tools/sound-generator/export_sounds.py
```

With ids behind it, the script exports only those sounds: `export_sounds.py hit/normal ui/confirm`.

| File | Content |
|---|---|
| `lib.py` | building blocks: signals, instruments, materials, `finish()` for reverb and level |
| `interface.py`, `combat.py`, `magic.py`, `reactions.py`, `nexus.py` | the recipes, one function per sound |
| `export_sounds.py` | writes the files and `sounds.json` |
| `recordings/` | the punches in `hit/normal`, by Kenney (CC0) |
| `output/` | WAV masters, not in the repository |

`sounds.json` lists every sound with its files, its length and the second of its loudest moment (`peak`). Start an impact that much earlier than the picture shows it. A sound that repeats a lot is a set of files, `hit/normal-1` to `hit/normal-4`, to be played in turn.

To add a sound, write a recipe:

```python
@sound("ui/example", "What it sounds like", seeds=[1, 2])
def ui_example():
    return finish(chime(880), -9, 0.1, 0.5)
```

Each seed makes one file of the set; most sounds have only one. A recipe sounds the same in every run, so a changed file means a changed recipe. Only on another computer the MP3s may differ in rounding, which nobody hears; do not commit those. A sound taken out of the recipes has to be deleted from `src/assets/audio` by hand.

To listen, run `npm run soundboard` ([soundboard](../soundboard/README.md)).
