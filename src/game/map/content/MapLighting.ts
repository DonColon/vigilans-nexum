import { JsonSchema } from "@/core/ecs/JsonSchema";
import { GameError } from "@/core/GameError";

/** One light on a map - a lantern, a fire - as a tile map's `lighting` lists it. */
export interface MapLight extends JsonSchema {
	/** The tile it burns on; the light sits at the tile's centre. Fractions shift it off centre. */
	column: number;
	row: number;
	/** How far it reaches, in tiles. */
	radius: number;
	/** `#rrggbb`. */
	color: string;
	/** What it adds at its centre: 1 is the full colour. */
	strength: number;
	/** How much of its strength it loses at the low point of its flicker, 0 to 1. A document may leave it out: 0, it burns steadily. */
	flicker: number;
}

/** The `lighting` field of a tile map: the light everything stands in, and the lights on top of it. */
export interface MapLighting extends JsonSchema {
	/** Colour the whole map is darkened to, `#rrggbb`; white leaves it alone. */
	ambient: string;
	lights: MapLight[];
}

const LIGHT_COLOUR = /^#[0-9a-fA-F]{6}$/;

/** Reads a finite number off a light, within bounds. */
function numberOf(light: Record<string, unknown>, field: string, where: string, minimum: number, maximum = Number.POSITIVE_INFINITY): number {
	const value = light[field];

	if (typeof value !== "number" || !Number.isFinite(value) || value < minimum || value > maximum) {
		throw new GameError(`${where} has an invalid ${field} ${JSON.stringify(value)}`);
	}

	return value;
}

function colourOf(value: unknown, where: string): string {
	if (typeof value !== "string" || !LIGHT_COLOUR.test(value)) {
		throw new GameError(`${where} ${JSON.stringify(value)} is not a #rrggbb colour`);
	}

	return value;
}

/** Checks the `lighting` field of a tile map. Throws a `GameError` naming what is wrong; null when the map has none. */
export function parseMapLighting(value: unknown): MapLighting | null {
	if (value === undefined) {
		return null;
	}

	if (typeof value !== "object" || value === null) {
		throw new GameError("Tile map lighting is not an object");
	}

	const { ambient, lights } = value as Record<string, unknown>;

	if (!Array.isArray(lights)) {
		throw new GameError("Tile map lighting is missing its lights");
	}

	return {
		ambient: colourOf(ambient, "Tile map ambient light"),
		lights: lights.map((entry: unknown, index) => {
			const where = `Light ${index} of the tile map`;

			if (typeof entry !== "object" || entry === null) {
				throw new GameError(`${where} is not an object`);
			}

			const light = entry as Record<string, unknown>;

			return {
				column: numberOf(light, "column", where, Number.NEGATIVE_INFINITY),
				row: numberOf(light, "row", where, Number.NEGATIVE_INFINITY),
				radius: numberOf(light, "radius", where, Number.MIN_VALUE),
				color: colourOf(light.color, `${where}: color`),
				strength: numberOf(light, "strength", where, 0),
				flicker: light.flicker === undefined ? 0 : numberOf(light, "flicker", where, 0, 1)
			};
		})
	};
}
