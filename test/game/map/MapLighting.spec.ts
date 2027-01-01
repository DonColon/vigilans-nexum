import { expect, suite, test } from "vitest";
import { GameError } from "@/core/GameError";
import { parseMapLighting } from "@/game/map/content/MapLighting";

/** The `lighting` field of a tile map: what it may say, and what it is refused for. */
suite("Map Lighting Test Suite", () => {
	const torch = { column: 4.5, row: -0.25, radius: 3, color: "#ffc46e", strength: 0.55 };
	const lit = (light: object) => ({ ambient: "#d6b0b2", lights: [{ ...torch, ...light }] });

	test("A map without the field has no light of its own", () => {
		expect(parseMapLighting(undefined)).toBeNull();
	});

	test("Lights keep fractions of a tile, and burn steadily unless told to flicker", () => {
		expect(parseMapLighting(lit({}))).toStrictEqual({ ambient: "#d6b0b2", lights: [{ ...torch, flicker: 0 }] });
		expect(parseMapLighting(lit({ flicker: 0.4 }))?.lights[0].flicker).toBe(0.4);
		expect(parseMapLighting({ ambient: "#ffffff", lights: [] })?.lights).toStrictEqual([]);
	});

	test.each([
		["a column that is no number", { column: "4" }],
		["a row that is not finite", { row: Number.NaN }],
		["a missing radius", { radius: undefined }],
		["a radius of nothing", { radius: 0 }],
		["a negative strength", { strength: -0.1 }],
		["a short colour", { color: "#fc6" }],
		["a flicker beyond its strength", { flicker: 1.2 }]
	])("Refuses %s", (_, light) => {
		expect(() => parseMapLighting(lit(light))).toThrowError(GameError);
	});

	test("Refuses a field of another shape", () => {
		expect(() => parseMapLighting(null)).toThrowError(/not an object/);
		expect(() => parseMapLighting({ ambient: "#ffffff" })).toThrowError(/lights/);
		expect(() => parseMapLighting({ lights: [] })).toThrowError(/ambient/);
		expect(() => parseMapLighting({ ambient: "#ffffff", lights: ["torch"] })).toThrowError(/Light 0/);
	});
});
