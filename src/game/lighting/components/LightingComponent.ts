import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";
import { MapLighting } from "@/game/map/content/MapLighting";

/**
 * Which of the prepared light maps is on screen, step by step. Uneven on
 * purpose: walked in order, three variants would read as a pulse.
 */
const FLICKER_STEPS: readonly number[] = [0, 1, 0, 2, 1, 2];

/** Milliseconds a flickering light stays as it is before the next step. */
export const FLICKER_STEP_MS = 140;

export interface LightingData extends JsonSchema {
	/** The map's lights as authored. Never replaced during a battle: the prepared light maps are kept by it. */
	lighting: MapLighting;
	columns: number;
	rows: number;
	/** Edge length of a tile in the tileset, in pixels - the resolution of the light map. */
	tileSize: number;
	/** Milliseconds the lights have burned, the flicker's clock. */
	elapsed: number;
}

/**
 * The light of the battle map, on the same entity as its grid. A map without
 * a `lighting` field has none, and is drawn the way it is painted.
 */
export class LightingComponent extends Component<LightingData> {
	public static readonly type = "lighting";

	/** True when any light flickers, so there is a clock to run. */
	public static flickers(data: LightingData): boolean {
		return data.lighting.lights.some((light) => light.flicker > 0);
	}

	/** The variant of the light map shown at this moment of the flicker. */
	public static variant(data: LightingData): number {
		return FLICKER_STEPS[Math.floor(data.elapsed / FLICKER_STEP_MS) % FLICKER_STEPS.length];
	}
}
