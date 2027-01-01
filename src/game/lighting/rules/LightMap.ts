import { hex2rgb } from "@/core/graphics/color/ColorSpaces";
import { MapLight, MapLighting } from "@/game/map/content/MapLighting";

/** Brightest a pixel gets: 1 is the art as it is painted, above that it glows. */
export const LIGHT_MAXIMUM = 1.35;

/** Prepared versions of a map with flickering lights; each light is at another point of its flicker in each. */
export const FLICKER_VARIANTS = 3;

/** Rings a light falls off in. Hard steps rather than a gradient, to sit with the pixel art. */
const LIGHT_STEPS = 7;

/** Edge length of a dither dot, in tileset pixels. */
const DOT = 2;

/** How far into a ring it takes over from the next darker one, on the even and on the odd dots of the checkerboard. */
const DITHER_EVEN = 0.42;
const DITHER_ODD = 0.72;

/** Lights are seen at a slant like everything on the map, so their pools are a little flat. */
const SLANT = 1.15;

/** The size a light map is computed for: the map's tiles at the tileset's resolution. */
export interface LightMapSize {
	columns: number;
	rows: number;
	/** Edge length of a tile, in pixels. */
	tileSize: number;
}

/**
 * How bright each dot of the map is, as factors for red, green and blue in a
 * row, row major. A dot is `DOT` x `DOT` pixels of the tileset, the grain of
 * the dither.
 */
export interface LightLevels {
	columns: number;
	rows: number;
	levels: Float64Array;
}

/** What is left of a light's strength in one variant: full, half way down or at its low point. */
function flickerFactor(light: MapLight, index: number, variant: number): number {
	return 1 - light.flicker * (((index + variant) % FLICKER_VARIANTS) / (FLICKER_VARIANTS - 1));
}

/** Adds the pool of one light onto the levels, in dithered rings. */
function addLight(target: LightLevels, light: MapLight, tileSize: number, factor: number): void {
	const reach = light.radius * tileSize;
	const centreX = (light.column + 0.5) * tileSize;
	const centreY = (light.row + 0.5) * tileSize;
	const { red, green, blue } = hex2rgb(light.color);
	const strength = light.strength * factor;

	const left = Math.max(0, Math.floor((centreX - reach) / DOT));
	const right = Math.min(target.columns - 1, Math.ceil((centreX + reach) / DOT));
	const top = Math.max(0, Math.floor((centreY - reach / SLANT) / DOT));
	const bottom = Math.min(target.rows - 1, Math.ceil((centreY + reach / SLANT) / DOT));

	for (let y = top; y <= bottom; y++) {
		for (let x = left; x <= right; x++) {
			const distance = Math.hypot(x * DOT - centreX, (y * DOT - centreY) * SLANT) / reach;

			if (distance >= 1) {
				continue;
			}

			const depth = (1 - distance) * LIGHT_STEPS;
			const ring = Math.floor(depth);
			const step = depth - ring > ((x + y) % 2 === 0 ? DITHER_EVEN : DITHER_ODD) ? ring + 1 : ring;
			const amount = (step / LIGHT_STEPS) * strength;
			const at = (y * target.columns + x) * 3;

			target.levels[at] += (amount * red) / 255;
			target.levels[at + 1] += (amount * green) / 255;
			target.levels[at + 2] += (amount * blue) / 255;
		}
	}
}

/**
 * The light of a map: its ambient colour with every light added, up to
 * `LIGHT_MAXIMUM`. One entry when all of them burn steadily, one per variant
 * of the flicker otherwise. `lightmap()` in tools/art-generator/tileset/maps.py
 * computes the same picture for the previews.
 */
export function lightLevels(lighting: MapLighting, size: LightMapSize): LightLevels[] {
	const columns = Math.ceil((size.columns * size.tileSize) / DOT);
	const rows = Math.ceil((size.rows * size.tileSize) / DOT);
	const ambient = hex2rgb(lighting.ambient);
	const steady: LightLevels = { columns, rows, levels: new Float64Array(columns * rows * 3) };

	for (let at = 0; at < steady.levels.length; at += 3) {
		steady.levels[at] = ambient.red / 255;
		steady.levels[at + 1] = ambient.green / 255;
		steady.levels[at + 2] = ambient.blue / 255;
	}

	const flickering = lighting.lights.filter((light) => light.flicker > 0);

	for (const light of lighting.lights) {
		if (light.flicker === 0) {
			addLight(steady, light, size.tileSize, 1);
		}
	}

	return Array.from({ length: flickering.length > 0 ? FLICKER_VARIANTS : 1 }, (_, variant) => {
		const map = { ...steady, levels: steady.levels.slice() };

		flickering.forEach((light, index) => addLight(map, light, size.tileSize, flickerFactor(light, index, variant)));

		return { ...map, levels: map.levels.map((level) => Math.min(level, LIGHT_MAXIMUM)) };
	});
}

/** The two pictures a light map is drawn as, RGBA and `width` x `height` pixels. */
export interface LightPixels {
	width: number;
	height: number;
	/** Multiplied with the map: everything up to full brightness. */
	shade: Uint8ClampedArray;
	/** Added on top: what goes beyond it. Null when nothing does. */
	glow: Uint8ClampedArray | null;
}

/**
 * How much of the excess is added. Multiplying would brighten a pixel by its
 * own colour, adding brightens all of them alike; half is what the two have
 * in common on a pixel of medium brightness, which the ground of the maps is.
 */
const GLOW_SHARE = 0.5;

/** Splits a light map into its two pictures, at the tileset's resolution. */
export function lightPixels(light: LightLevels, size: LightMapSize): LightPixels {
	const width = size.columns * size.tileSize;
	const height = size.rows * size.tileSize;
	const shade = new Uint8ClampedArray(width * height * 4);
	const glow = new Uint8ClampedArray(width * height * 4);
	let glows = false;

	for (let y = 0; y < height; y++) {
		for (let x = 0; x < width; x++) {
			const from = (Math.floor(y / DOT) * light.columns + Math.floor(x / DOT)) * 3;
			const to = (y * width + x) * 4;

			for (let channel = 0; channel < 3; channel++) {
				const level = light.levels[from + channel];

				shade[to + channel] = Math.min(level, 1) * 255;

				if (level > 1) {
					glow[to + channel] = (level - 1) * 255 * GLOW_SHARE;
					glows = true;
				}
			}

			shade[to + 3] = 255;
			glow[to + 3] = 255;
		}
	}

	return { width, height, shade, glow: glows ? glow : null };
}
