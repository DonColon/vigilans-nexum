"""Writes every sound to src/assets/audio, lists them in sounds.json and keeps the WAV masters in output/.

Run: python tools/sound-generator/export_sounds.py [id ...]  (see README.md)
"""

import json
import os
import sys

import numpy as np
import soundfile
from scipy.io import wavfile

import combat, interface, magic, nexus, reactions, scenes  # noqa: E401, F401  (importing registers the sounds)
from lib import SAMPLE_RATE, SOUNDS, render

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "..", "src", "assets", "audio")
MASTERS = os.path.join(HERE, "output")


def peak_time(samples):
    """Second at which the sound is loudest, over windows of 20 ms."""
    level = np.abs(samples / 32768).max(1) ** 2
    window = int(0.02 * SAMPLE_RATE)
    return float(np.convolve(level, np.ones(window) / window, "same").argmax() / SAMPLE_RATE)


def write_mp3(path, samples):
    # As floats: libsndfile garbles an MP3 it is handed as int16.
    signal = (samples / 32768).astype(np.float32)
    soundfile.write(path, signal, SAMPLE_RATE, format="MP3", subtype="MPEG_LAYER_III", bitrate_mode="VARIABLE", compression_level=0.35)


def export(sound_id):
    """Writes all variants of a sound and returns its entry for sounds.json."""
    _, description, seeds = SOUNDS[sound_id]
    files, first = [], None
    for number, signal in enumerate(render(sound_id), 1):
        name = f"{sound_id}-{number}" if len(seeds) > 1 else sound_id
        samples = (np.clip(signal, -1, 1) * 32767).astype(np.int16)
        first = samples if first is None else first
        for folder in (ASSETS, MASTERS):
            os.makedirs(os.path.dirname(os.path.join(folder, name)), exist_ok=True)
        wavfile.write(os.path.join(MASTERS, f"{name}.wav"), SAMPLE_RATE, samples)
        write_mp3(os.path.join(ASSETS, f"{name}.mp3"), samples)
        files.append(name)
    return dict(
        id=sound_id, files=files, duration=round(len(first) / SAMPLE_RATE, 2), peak=round(peak_time(first), 2), description=description
    )


def main(chosen):
    unknown = [sound_id for sound_id in chosen if sound_id not in SOUNDS]
    if unknown:
        sys.exit(f"Unknown sounds: {', '.join(unknown)}")

    path = os.path.join(ASSETS, "sounds.json")
    entries = {}
    if chosen and os.path.exists(path):
        with open(path, encoding="utf-8") as file:
            entries = {entry["id"]: entry for entry in json.load(file)["sounds"]}
    for sound_id in chosen or SOUNDS:
        entries[sound_id] = export(sound_id)
        print(sound_id)

    listed = [entries[sound_id] for sound_id in SOUNDS if sound_id in entries]
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        json.dump(dict(sounds=listed), file, ensure_ascii=False, indent=1)
        file.write("\n")
    print(len(listed), "sounds,", sum(len(entry["files"]) for entry in listed), "files")


if __name__ == "__main__":
    main(sys.argv[1:])
