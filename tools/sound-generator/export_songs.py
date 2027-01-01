"""Plays the songs of tools/soundboard/songs and writes them to src/assets/audio/music, listed in music.json.

Run: python tools/sound-generator/export_songs.py [id ...]  (see README.md)
"""

import glob
import json
import math
import os
import sys
import zlib

import numpy as np
from scipy.io import wavfile

import lib
from export_sounds import ASSETS, HERE, MASTERS, write_mp3
from instruments import INSTRUMENTS
from lib import SAMPLE_RATE, finish_stereo, pitch

SONGS = os.path.join(HERE, "..", "soundboard", "songs")
STEPS = 4  # steps of a beat, as in tools/soundboard/song.ts
USUAL_LEVEL = 0.7
OVERLAP = 5.0  # seconds after which nothing of a note or its reverb is heard any more
PEAK = -7.0


def read_songs():
    songs = {}
    for path in sorted(glob.glob(os.path.join(SONGS, "*.song.json"))):
        with open(path, encoding="utf-8") as file:
            songs[os.path.basename(path)[: -len(".song.json")]] = json.load(file)
    return songs


def timing(song):
    """Seconds of a step, of the bar the loop goes back to, and of the end."""
    step = 60 / song["tempo"] / STEPS
    bar = song["beats"] * STEPS * step
    return step, (song["loopFrom"] - 1) * bar, song["bars"] * bar


def play(song):
    """Mixes a song in stereo, followed by its loop from the start, for as long as anything of the end still rings.

    That way the loop closes without a gap: it goes from one moment to the same moment one round earlier."""
    step, loop_from, end = timing(song)
    bar = song["beats"] * STEPS
    length = end + OVERLAP + 1
    out = np.zeros((int((length + 12) * SAMPLE_RATE), 2))

    for track in song["tracks"]:
        instrument, place = INSTRUMENTS[track["instrument"]]
        for start, steps, tone, *level in track["notes"]:
            until = start + steps
            if track.get("pedal"):
                until = max(until, (start // bar + 1) * bar)
            level = level[0] if level else USUAL_LEVEL
            f = pitch(tone)
            signal = instrument(f, (until - start) * step, level) * track["volume"] / 100
            # No player is exact: up to 8 ms late.
            at = start * step + lib.rng.uniform(0, 0.008)
            side = np.clip(place + 0.22 * math.log2(f / 330), -0.8, 0.8)
            angle = (side + 1) * math.pi / 4
            stereo = np.stack([signal * math.cos(angle), signal * math.sin(angle)], 1)
            again = at + end - loop_from
            for moment in [at] + ([again] if at >= loop_from - 0.001 and again < length else []):
                i = int(moment * SAMPLE_RATE)
                part = stereo[: len(out) - i]
                out[i : i + len(part)] += part
    return out


def export(song_id, song):
    lib.rng = np.random.default_rng(zlib.crc32(song_id.encode()))
    _, loop_from, end = timing(song)
    signal = finish_stereo(play(song), PEAK, reverb=0.42, reverb_time=3.0, low=0.9)
    signal = signal[: int((end + OVERLAP + 1) * SAMPLE_RATE)]
    fade = int(0.5 * SAMPLE_RATE)
    signal[-fade:] *= np.linspace(1, 0, fade)[:, None]

    samples = (np.clip(signal, -1, 1) * 32767).astype(np.int16)
    for folder in (ASSETS, MASTERS):
        os.makedirs(os.path.join(folder, "music"), exist_ok=True)
    wavfile.write(os.path.join(MASTERS, "music", f"{song_id}.wav"), SAMPLE_RATE, samples)
    write_mp3(os.path.join(ASSETS, "music", f"{song_id}.mp3"), samples)
    return dict(id=song_id, title=song["title"], loopStart=round(loop_from + OVERLAP, 4), loopEnd=round(end + OVERLAP, 4))


def main(chosen):
    songs = read_songs()
    unknown = [song_id for song_id in chosen if song_id not in songs]
    if unknown:
        sys.exit(f"Unknown songs: {', '.join(unknown)}")

    path = os.path.join(ASSETS, "music.json")
    entries = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as file:
            entries = {entry["id"]: entry for entry in json.load(file)["songs"]}
    for song_id in chosen or songs:
        entries[song_id] = export(song_id, songs[song_id])
        print(song_id)

    with open(path, "w", encoding="utf-8", newline="\n") as file:
        json.dump(dict(songs=[entries[song_id] for song_id in songs if song_id in entries]), file, ensure_ascii=False, indent=1)
        file.write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
