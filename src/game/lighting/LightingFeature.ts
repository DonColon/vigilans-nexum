import { GameFeature, GameFeatureConfig } from "@/core/GameFeature";
import { LightingComponent } from "@/game/lighting/components/LightingComponent";
import { LightingFlowSystem } from "@/game/lighting/systems/LightingFlowSystem";
import { LightingRenderSystem } from "@/game/lighting/systems/LightingRenderSystem";
import { LightingSystem } from "@/game/lighting/systems/LightingSystem";

/**
 * The light of a battle map: the colour of the hour over everything, and the
 * pools of lanterns and fires, some of them flickering. It is only a look -
 * no rule reads it - and comes from the `lighting` field of the tile map.
 *
 * The feature is the wiring: [[LightingFlowSystem]] computes the light maps
 * when a battle opens, [[LightingSystem]] runs the flicker and
 * [[LightingRenderSystem]] draws the light. The figures are lit by
 * [[UnitRenderSystem]] through `drawLit`.
 */
export class LightingFeature extends GameFeature {
	constructor(config: GameFeatureConfig = {}) {
		super({
			components: [LightingComponent],
			systems: [
				// Event-driven: lights the map when it opens.
				{ system: LightingFlowSystem },
				// One of the clocks; order among them does not matter.
				{ system: LightingSystem, priority: 8 },
				// Right above TileMapRenderSystem (13), below the first overlay (15).
				{ system: LightingRenderSystem, priority: 14 }
			],
			...config
		});
	}
}
