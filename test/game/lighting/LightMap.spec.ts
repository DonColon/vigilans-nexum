import { expect, suite, test } from "vitest";
import { MapLight } from "@/game/map/content/MapLighting";
import { FLICKER_VARIANTS, LIGHT_MAXIMUM, LightLevels, lightLevels, lightPixels } from "@/game/lighting/rules/LightMap";

/**
 * The light computed from a map's data. Tiles are 24 pixels here as in the
 * game's tileset, so 12 dots of the dither to a tile; the numbers follow
 * `lightmap()` in tools/art-generator/tileset/maps.py.
 */
suite("Light Map Test Suite", () => {
	const size = { columns: 5, rows: 3, tileSize: 24 };
	const white = (light: Partial<MapLight> = {}): MapLight => ({ column: 2, row: 1, radius: 2, color: "#ffffff", strength: 0.7, flicker: 0, ...light });
	const at = (light: LightLevels, x: number, y: number) => [0, 1, 2].map((channel) => light.levels[(y * light.columns + x) * 3 + channel]);

	test("Without lights every dot has the ambient colour", () => {
		const [light, ...others] = lightLevels({ ambient: "#ff8000", lights: [] }, size);

		expect(others).toStrictEqual([]);
		expect([light.columns, light.rows]).toStrictEqual([60, 36]);
		expect(at(light, 0, 0)).toStrictEqual([1, 128 / 255, 0]);
		expect(at(light, 59, 35)).toStrictEqual([1, 128 / 255, 0]);
	});

	test("A light is strongest at the centre of its tile and falls off in seven rings", () => {
		const [light] = lightLevels({ ambient: "#000000", lights: [white()] }, size);
		const seen = new Set<number>();

		for (let dot = 0; dot < light.levels.length; dot += 3) {
			seen.add(Math.round((light.levels[dot] / 0.7) * 7 * 1000) / 1000);
		}

		// Tile 2,1 has its centre at pixel 60,36, which is dot 30,18
		expect(at(light, 30, 18)[0]).toBeCloseTo(0.7);
		expect([...seen].sort()).toStrictEqual([0, 1, 2, 3, 4, 5, 6, 7]);
		// radius 2 tiles = 48 pixels = 24 dots: dot 6 is where it ends
		expect(at(light, 6, 18)[0]).toBe(0);
	});

	test("Between two rings the dots alternate", () => {
		const [light] = lightLevels({ ambient: "#000000", lights: [white()] }, size);
		// Dot 20 lies 20 pixels off, 1 - 20/48 = 0.583 of 7 rings = 4.08: ring 4 on both.
		expect(at(light, 20, 18)[0]).toBeCloseTo(0.4);
		// Dot 21 lies 18 off: 4.375, odd (21 + 18) and below .72, so ring 4. Dot 22, 16 off: 4.67, even and over .42, so ring 5.
		expect(at(light, 21, 18)[0]).toBeCloseTo(0.4);
		expect(at(light, 22, 18)[0]).toBeCloseTo(0.5);
	});

	test("A fraction of a tile moves the light", () => {
		const [light] = lightLevels({ ambient: "#000000", lights: [white({ column: 1.5 })] }, size);

		expect(at(light, 24, 18)[0]).toBeCloseTo(0.7);
	});

	test("Lights add up to the maximum and no further", () => {
		const [light] = lightLevels({ ambient: "#ffffff", lights: [white(), white()] }, size);

		expect(at(light, 30, 18)).toStrictEqual([LIGHT_MAXIMUM, LIGHT_MAXIMUM, LIGHT_MAXIMUM]);
	});

	test("A flickering light is full, half way and low in the three variants, and its neighbour is one step on", () => {
		const lights = [white({ flicker: 0.5 }), white({ column: 100, flicker: 0.5 })];
		const variants = lightLevels({ ambient: "#000000", lights }, size);

		expect(variants).toHaveLength(FLICKER_VARIANTS);
		// 0.7 times 1, 0.75 and 0.5
		expect(variants.map((light) => Math.round(at(light, 30, 18)[0] * 1000) / 1000)).toStrictEqual([0.7, 0.525, 0.35]);

		const second = lightLevels({ ambient: "#000000", lights: [lights[1], lights[0]] }, size);
		expect(second.map((light) => Math.round(at(light, 30, 18)[0] * 1000) / 1000)).toStrictEqual([0.525, 0.35, 0.7]);
	});

	test("Up to full brightness is multiplied, the rest is glow", () => {
		const [bright] = lightLevels({ ambient: "#ffffff", lights: [white({ strength: 0.2 })] }, size);
		const { width, height, shade, glow } = lightPixels(bright, size);
		const centre = (36 * width + 60) * 4;

		expect([width, height]).toStrictEqual([120, 72]);
		expect([...shade.slice(centre, centre + 4)]).toStrictEqual([255, 255, 255, 255]);
		// 0.2 over, half of it added: 0.2 * 255 * 0.5 = 25.5
		expect(glow?.[centre]).toBeGreaterThanOrEqual(25);
		expect(glow?.[centre]).toBeLessThanOrEqual(26);
		expect(glow?.[0]).toBe(0);

		const [dim] = lightLevels({ ambient: "#808080", lights: [] }, size);
		expect(lightPixels(dim, size).glow).toBeNull();
		expect([...lightPixels(dim, size).shade.slice(0, 4)]).toStrictEqual([128, 128, 128, 255]);
	});
});
