"""A map of tiles: layers, autotiles that find their edges, houses, light, and how it looks."""

import numpy as np
from atlas import ANIMATIONS, ATLAS, COLUMNS, PLACES, tile_index
from autotile import NEIGHBOURS, canon
from lib import TILE, over, rng
from registry import AUTOTILES, TILES

LAYERS = ["ground", "details", "objects1", "objects2", "objects3", "objects4"]
WHITE = (255, 255, 255)


def hex_color(color):
    return "#%02x%02x%02x" % tuple(color)


class Map:
    """Columns and rows start at 0 in the upper left. Where a method takes a list of tile names, it picks one at random."""

    def __init__(self, name, w, h, base, title, tint=None, wiki=None):
        self.name, self.w, self.h, self.title, self.tint, self.wiki = name, w, h, title, tint, wiki
        self.random = rng("map", name)
        self.lights = []  # x, y, radius, colour, strength, flicker
        self.layers = {layer: [-1] * (w * h) for layer in LAYERS}
        self.ground(0, 0, w - 1, h - 1, base)

    def pick(self, names):
        return names if isinstance(names, str) else self.random.choice(names)

    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def topmost(self, k):
        return max(i for i, layer in enumerate(LAYERS) if self.layers[layer][k] >= 0)

    def ground(self, x0, y0, x1, y1, names):
        """Replaces the ground of a rectangle, both corners included."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.inside(x, y):
                    self.layers["ground"][y * self.w + x] = tile_index(self.pick(names))

    def cells(self, *rects):
        """The cells of rectangles (x0, y0, x1, y1), both corners included."""
        cells = set()
        for x0, y0, x1, y1 in rects:
            # one rectangle at a time: the order of the set decides which cell gets which random tile
            cells |= {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        return cells

    def put(self, x, y, index, layer=None):
        """Puts a tile on top of what lies there, or into the layer named."""
        if self.inside(x, y):
            k = y * self.w + x
            self.layers[layer or LAYERS[min(len(LAYERS) - 1, self.topmost(k) + 1)]][k] = index

    def autotile(self, name, cells, layer=None, link=()):
        """Paints cells with an autotile. link: neighbouring cells it joins without an edge (bridge, shore)."""
        cells = set(cells)
        joined = cells | set(link)
        for x, y in cells:
            m = sum(bit for bit, dx, dy in NEIGHBOURS if (x + dx, y + dy) in joined or not self.inside(x + dx, y + dy))
            self.put(x, y, tile_index(AUTOTILES[name][canon(m)]), layer)

    def line(self, name, cells):
        """Paints cells with a fence or wall."""
        cells = set(cells)
        for x, y in cells:
            m = sum(bit for bit, dx, dy in ((1, 0, -1), (2, 1, 0), (4, 0, 1), (8, -1, 0)) if (x + dx, y + dy) in cells)
            self.put(x, y, tile_index(f"{name}_{m}"))

    def obj(self, names, x, y):
        """Places an object, x and y are its upper left cell. All its cells lie on the same layer."""
        name = self.pick(names)
        _, _, w, h = PLACES[name]
        cells = [(i, j) for j in range(h) for i in range(w) if self.inside(x + i, y + j)]
        level = max((self.topmost((y + j) * self.w + x + i) for i, j in cells), default=0)
        layer = LAYERS[min(len(LAYERS) - 1, level + 1)]
        img = TILES[name]["img"]
        for i, j in cells:
            if img[j * TILE : (j + 1) * TILE, i * TILE : (i + 1) * TILE, 3].any():
                self.put(x + i, y + j, tile_index(name, i, j), layer)

    def tree(self, names, x, y):
        """Places an object by the cell its trunk stands on."""
        name = self.pick(names)
        _, _, w, h = PLACES[name]
        self.obj(name, x - (w - 1) // 2, y - h + 1)

    def light(self, x, y, r=3.2, c=(255, 196, 110), p=0.55, flicker=0):
        """A light in the middle of a cell: r radius in cells, c colour, p strength."""
        self.lights.append((x + 0.5, y + 0.5, r, c, p, flicker))

    def lighting(self):
        """The light as data, for the map's JSON; None when the map is seen as it is painted."""
        if not self.lights and tuple(self.tint or WHITE) == WHITE:
            return None
        lights = [
            dict(column=round(x - 0.5, 3), row=round(y - 0.5, 3), radius=r, color=hex_color(c), strength=p)
            | ({"flicker": flicker} if flicker else {})
            for x, y, r, c, p, flicker in self.lights
        ]
        return dict(ambient=hex_color(self.tint or WHITE), lights=lights)

    def house(self, style, x, y, w, roof=2, storeys=2, door=None, arcade=(), extras=()):
        """A house of w columns, y is its topmost roof row; below the roof one row per storey.
        door and arcade are columns, extras are (object, column, row) counted from the upper left."""

        def edge(i):
            return "l" if i == 0 else "r" if i == w - 1 else "m"

        for j in range(roof):
            row = "t" if j == 0 else "b" if j == roof - 1 else "m"
            for i in range(w):
                self.put(x + i, y + j, tile_index(f"{style}_roof_{row}{edge(i)}"))
        for storey in range(storeys):
            for i in range(w):
                part = self.ground_floor(i, w, door, arcade) if storey == storeys - 1 else self.upper_floor(i, w, style)
                self.put(x + i, y + roof + storey, tile_index(f"{style}_{part}"))
        for name, i, j in extras:
            self.obj(name if name in TILES else f"{style}_{name}", x + i, y + j)
        for i in range(w):
            self.put(x + i, y + roof + storeys, tile_index("shadows_s"))

    @staticmethod
    def ground_floor(i, w, door, arcade):
        if i == door:
            return "doorway"
        if i in arcade:
            return "arcade"
        if 0 < i < w - 1 and door is not None and abs(i - door) > 1 and not arcade:
            return "window_lower"
        return f"wall_lower_{'l' if i == 0 else 'r' if i == w - 1 else 'm'}"

    @staticmethod
    def upper_floor(i, w, style):
        if w <= 3 and i == 1:
            return "window_flowers" if style in ("bellum", "thysia") else "window_upper"
        if min(i, w - 1 - i) % 2 == 1:
            return "window_upper"
        return f"wall_upper_{'l' if i == 0 else 'r' if i == w - 1 else 'm'}"

    def picture(self, frame=0):
        """The map as it is painted, without its light."""
        a = np.zeros((self.h * TILE, self.w * TILE, 4), np.uint8)
        for layer in LAYERS:
            for k, index in enumerate(self.layers[layer]):
                if index >= 0:
                    index = ANIMATIONS.get(index, [index] * 4)[frame % 4]
                    x, y = index % COLUMNS * TILE, index // COLUMNS * TILE
                    over(a, ATLAS[y : y + TILE, x : x + TILE], (k % self.w) * TILE, (k // self.w) * TILE)
        return a

    def lightmap(self):
        """The light for the previews. The game computes the same from lighting(): src/game/lighting/rules/LightMap.ts"""
        height, width = self.h * TILE, self.w * TILE
        total = np.ones((height, width, 3), float) * (np.array(self.tint) / 255 if self.tint else 1)
        rows, columns = np.mgrid[0:height, 0:width]
        checker = (columns // 2 + rows // 2) % 2 == 0
        for x, y, r, c, p, _ in self.lights:
            distance = np.hypot((columns // 2 * 2) - x * TILE, ((rows // 2 * 2) - y * TILE) * 1.15) / (r * TILE)
            steps = np.clip(1 - distance, 0, 1) * 7
            rest = steps - np.floor(steps)
            strength = (np.floor(steps) + np.where(checker, rest > 0.42, rest > 0.72)) / 7
            total += (strength * p)[..., None] * (np.array(c) / 255)
        return np.clip(total, 0, 1.35)

    def lit_picture(self, frame=0):
        a = self.picture(frame)
        a[..., :3] = np.clip(a[..., :3].astype(float) * self.lightmap(), 0, 255)
        return a
