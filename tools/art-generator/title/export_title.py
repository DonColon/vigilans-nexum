"""Puts the title screen together and writes it into src/assets: for each stage a sheet with all its parts (title/), and a
list that says where each part stands and how it moves (data/title/).

A part has one or more cells on the sheet, and is played back by src/game/campaign/view/TitlePicture.ts:

- play: the order of its cells, each shown for pace milliseconds, from the start again at the end
- drift: it moves to the side by so many pixels a second, and comes back in on the other side
- bob: it rises and sinks by so many pixels within so many milliseconds
- pulse: it fades to a share of its light and back within so many milliseconds
- since, fade: it appears after so many milliseconds, within so many

Run: python tools/art-generator/title/export_title.py [stages]  (needs numpy and Pillow, see ../README.md)
It also writes still pictures and a film of each stage to output/.
"""

import json
import math
import os
import sys

import numpy as np
from PIL import Image

import draw_title as title
from draw_title import HEIGHT, HORIZON, SUN, WIDTH
from lib import fill, over, pixel, rgb, rng, save_png

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "..", "..", "src", "assets")
PREVIEW = os.path.join(HERE, "output")
SHEET_WIDTH = 640
# When the parts of the logo appear, in milliseconds.
THREAD, SLIM, BROAD, LEAVE, LETTERS, SMALL, STAR = (500, 1900), (1900, 2450), (2500, 3100), (3050, 3600), 2500, 3300, 3100
WINDS = 6  # cells of one swing of the wind


def canvas():
    return np.zeros((HEIGHT, WIDTH, 4), np.uint8)


def drawn(draw, *args):
    """A picture with only this on it."""
    a = canvas()
    draw(a, *args)
    return a


class Parts:
    """The parts of one layer of the picture, from back to front."""

    def __init__(self, sheet):
        self.sheet, self.list = sheet, []

    def add(self, name, pictures, play=None, **how):
        """A part from pictures of the whole screen, one for each cell. They are cut to what is drawn on them."""
        solid = np.any([p[..., 3] > 0 for p in pictures], 0)
        rows, columns = np.flatnonzero(solid.any(1)), np.flatnonzero(solid.any(0))
        if not len(rows):
            return
        x0, y0, x1, y1 = (int(v) for v in (columns[0], rows[0], columns[-1] + 1, rows[-1] + 1))
        cells = [self.sheet.place(p[y0:y1, x0:x1]) for p in pictures]
        part = dict(name=name, at=[x0, y0], size=[x1 - x0, y1 - y0], cells=cells)
        if len(cells) > 1:
            part["play"] = play or list(range(len(cells)))
        part.update(how)
        self.list.append(part)


class Sheet:
    """One picture that holds all cells. The same cell is stored once."""

    def __init__(self):
        self.cells, self.places = {}, {}

    def place(self, a):
        """Room for a cell -> a list that is filled with its place on the sheet by pack()."""
        key = (a.shape, a.tobytes())
        self.cells.setdefault(key, a.copy())
        return self.places.setdefault(key, [])

    def pack(self):
        """Puts the cells in rows, the highest first."""
        shelves, height = [], 0
        for key in sorted(self.cells, key=lambda key: (-key[0][0], -key[0][1], key[1])):
            h, w = key[0][:2]
            shelf = next((shelf for shelf in shelves if shelf[1] + w <= SHEET_WIDTH and shelf[2] >= h), None)
            if shelf is None:
                shelf = [height, 0, h]
                shelves.append(shelf)
                height += h
            self.places[key][:] = [shelf[1], shelf[0]]
            shelf[1] += w
        a = np.zeros((height, SHEET_WIDTH, 4), np.uint8)
        for key, (x, y) in self.places.items():
            h, w = key[0][:2]
            a[y : y + h, x : x + w] = self.cells[key]
        return a


def add_sky(parts):
    a = canvas()
    stars = title.draw_sky(a)
    parts.add("sky", [a])
    r = rng("title twinkle")
    for x, y, color in stars:
        parts.add("star", [drawn(pixel, x, y, color)], pulse=[r.randrange(2200, 5200, 100), r.choice((0.1, 0.25, 0.4))], offset=r.randrange(0, 5000, 100))
    for number, (cx, cy, length, height) in enumerate(title.CLOUDS):
        a = canvas()
        title.cloud(a, cx, cy, length, height, number)
        parts.add("cloud", [a])
        part = parts.list[-1]
        part["at"][0] += cx - (WIDTH // 2 + cx % 4)
        wide = part["size"][0]
        # What is higher is nearer, and passes by faster. The way is longer than the screen, so that it comes and goes unseen.
        part["drift"] = [round(0.7 + (190 - cy) / 45, 2), -wide - 20, WIDTH + 20]


def add_sea(parts):
    a = canvas()
    title.draw_sun(a)
    title.draw_sea(a)
    parts.add("sea", [a])
    parts.add("glitter", [drawn(title.draw_glitter, i / 8) for i in range(8)], pace=170)
    # These come out from behind the headland on one side and vanish behind the other one.
    for x, y, size, speed in ((470, 204, 6, -1.1), (210, 208, 8, 1.7), (404, 214, 10, -2.6)):
        parts.add("ship", [drawn(title.ship, x, y, size)], drift=[speed, -40, WIDTH + 40], bob=[1, 2600 + size * 110])
    for i, place in enumerate(title.MOORED):
        parts.add("moored ship", [drawn(title.ship, *place)], bob=[1, 3100 + 430 * i], offset=900 * i)


def add_city(parts):
    a = canvas()
    title.LIT.clear()
    for draw in (title.draw_coast, title.draw_temple, title.draw_city):
        draw(a)
    bare = a.copy()
    title.draw_woods(a)
    # A house may hide the window of another one behind it. Only windows that are still whole and dark get their lamp.
    r = rng("title lamps")
    seen, free = [], np.all(a == bare, -1)
    for x, y, w, h in title.LIT:
        window = a[y : y + h, x : x + w]
        if window.size and (window == window[0, 0]).all() and free[y : y + h, x : x + w].all() and window[0, 0, :3].sum() < 330:
            seen.append((x, y, w, h))
    r.shuffle(seen)
    early = len(seen) // 3 if title.STAGE == 1 else len(seen)
    for x, y, w, h in seen[:early]:
        fill(a, x, y, x + w - 1, y + h - 1, title.LAMP)
    parts.add("city", [a])
    for i, (x, y, w, h) in enumerate(seen[early:]):
        parts.add("lamp", [drawn(fill, x, y, x + w - 1, y + h - 1, title.LAMP)], since=2500 + 900 * i + r.randrange(0, 700, 50))
    for i, (x, y, _) in enumerate(title.banners()):
        parts.add("banner", [drawn(title.draw_banner, x, y, k / 6) for k in range(6)], pace=130, offset=210 * i)
    for i, place in enumerate(title.SMOKES):
        parts.add("smoke", [drawn(title.draw_smoke, *place, k, 16) for k in range(16)], pace=150 + 10 * i)
    for i, flock in enumerate(title.BIRDS):
        wings = [drawn(title.draw_birds, flock, w) for w in (1, 0, -1)]
        # A few strokes, then they glide.
        parts.add("birds", wings, play=[0, 1, 2, 1] * 3 + [0] * 9, pace=130, drift=[(5, -7)[i], -260, WIDTH + 260])


def add_ledge(parts):
    a = canvas()
    title.draw_ledge(a)
    title.draw_tree(a)
    parts.add("ledge", [a])
    for number, (name, look) in enumerate(title.CAST[title.STAGE]):
        cells, order = [], []
        side = 1 if look["turn"] > 0 else -1
        for turn in (0, 1, 2):
            for wind in range(WINDS):
                title.WIND = wind / WINDS
                a = canvas()
                title.knight(a, **look, look=turn * side)
                cells.append(a)
        # Most of the time everyone looks at the city. Each in their own rhythm they turn to their neighbour for a moment.
        swings = (7, 11, 9, 13, 8, 12, 10, 14)[number]
        for step in range(swings * WINDS):
            turned = step - (swings - 3 - number % 3) * WINDS
            order.append(step % WINDS + WINDS * (2 if 1 <= turned < 10 else 1 if 0 <= turned < 11 else 0))
        parts.add(name, cells, play=order, pace=190, offset=190 * WINDS * (number * 5 % 7))
    blades = []
    for wind in range(WINDS):
        title.WIND = wind / WINDS
        blades.append(drawn(title.draw_grass))
    parts.add("grass", blades, pace=190)


def written(picture, lines, times):
    """Cuts a picture into what appears at the same moment. Each line of points is written within its time, and each
    pixel belongs to the point that is nearest to it -> pairs of a moment and a picture."""
    points = np.array([p[:2] for line in lines for p in line])
    moments = np.concatenate([np.linspace(*time, len(line)) for line, time in zip(lines, times)])
    step = max(1, len(points) // 800)
    points, moments = points[::step], moments[::step]
    spots = np.argwhere(picture[..., 3] > 0)
    nearest = np.array([np.argmin(np.hypot(points[:, 0] - x, points[:, 1] - y)) for y, x in spots])
    slots = np.round(moments[nearest] / 50).astype(int) * 50
    for moment in sorted(set(slots)):
        cut = canvas()
        for y, x in spots[slots == moment]:
            cut[y, x] = picture[y, x]
        yield int(moment), cut


def add_logo(parts):
    logo = title.Logo()
    parts.add("letters", [drawn(logo.draw_large)], since=LETTERS, fade=900)
    parts.add("small letters", [drawn(logo.draw_small)], since=SMALL, fade=900)
    for draw, time in ((logo.draw_rising, THREAD), (logo.draw_leaving, LEAVE)):
        a = canvas()
        spots = draw(a)
        for moment, cut in written(a, [spots], [time]):
            parts.add("thread", [cut], since=moment)
    a = canvas()
    strokes = logo.draw_chi(a)
    for moment, cut in written(a, strokes, [SLIM, BROAD]):
        parts.add("chi", [cut], since=moment)
    # Now and then the star in the middle catches the light.
    shine = []
    for length in (0, 9, 17, 9):
        a = canvas()
        for i in range(length):
            for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
                pixel(a, SUN + dx, logo.middle + dy, rgb("fffbe0"), round(255 * (1 - i / length)))
        shine.append(a)
    parts.add("shine", shine, play=[1, 2, 3] + [0] * 70, pace=90, since=STAR)


def export(stage):
    title.enter(stage)
    sheet = Sheet()
    scene, logo = Parts(sheet), Parts(sheet)
    for add in (add_sky, add_sea, add_city, add_ledge):
        add(scene)
    add_logo(logo)
    atlas = sheet.pack()
    document = dict(format="vigilans-title", version=1, stage=stage, size=[WIDTH, HEIGHT], sheet=[atlas.shape[1], atlas.shape[0]], scene=scene.list, logo=logo.list)
    return atlas, document


def text_of(document):
    """The list as JSON with one line for each part."""
    head = ",\n".join(f'\t"{key}": {json.dumps(document[key])}' for key in ("format", "version", "stage", "size", "sheet"))
    lists = ",\n".join(f'\t"{key}": [\n' + ",\n".join("\t\t" + json.dumps(part) for part in document[key]) + "\n\t]" for key in ("scene", "logo"))
    return "{\n" + head + ",\n" + lists + "\n}\n"


def still(atlas, document, now, zoom=2):
    """The picture as the game shows it after so many milliseconds."""
    big = np.repeat(np.repeat(atlas, zoom, 0), zoom, 1)
    a = np.zeros((HEIGHT * zoom, WIDTH * zoom, 4), np.uint8)
    for part in (*document["scene"], *document["logo"]):
        since, clock = part.get("since", 0), now + part.get("offset", 0)
        if now < since:
            continue
        play = part.get("play", [0])
        x, y = part["cells"][play[int(clock // part.get("pace", 100)) % len(play)]]
        (left, top), (w, h) = part["at"], part["size"]
        if "drift" in part:
            speed, low, high = part["drift"]
            left = low + (left - low + speed * now / 1000) % (high - low)
        if "bob" in part:
            top += part["bob"][0] * round(0.5 + 0.5 * math.sin(2 * math.pi * clock / part["bob"][1]))
        alpha = min(1, (now - since) / part["fade"]) if "fade" in part else 1
        if "pulse" in part:
            period, low = part["pulse"]
            alpha *= low + (1 - low) * (0.5 + 0.5 * math.sin(2 * math.pi * clock / period))
        cell = big[y * zoom : (y + h) * zoom, x * zoom : (x + w) * zoom]
        if alpha < 1:
            cell = cell.copy()
            cell[..., 3] = cell[..., 3] * alpha
        over(a, cell, round(left * zoom), round(top * zoom))
    return Image.fromarray(a).convert("RGB")


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    for folder in ("title", "data/title"):
        os.makedirs(os.path.join(ASSETS, folder), exist_ok=True)
    for stage in [int(name) for name in sys.argv[1:]] or list(title.STAGES):
        atlas, document = export(stage)
        save_png(atlas, os.path.join(ASSETS, "title", f"title-{stage}.png"))
        with open(os.path.join(ASSETS, "data", "title", f"title-{stage}.json"), "w", encoding="utf8", newline="\n") as file:
            file.write(text_of(document))
        for now in (1400, 2600, 8000, 60000):
            still(atlas, document, now).save(os.path.join(PREVIEW, f"title-{stage}-{now}.png"))
        film = [still(atlas, document, now, 1) for now in range(0, 12000, 120)]
        film[0].save(os.path.join(PREVIEW, f"title-{stage}.gif"), save_all=True, append_images=film[1:], duration=120, loop=0)
        print(f"stage {stage}: {len(document['scene']) + len(document['logo'])} parts on a sheet of {atlas.shape[1]} by {atlas.shape[0]} pixels")


if __name__ == "__main__":
    main()
