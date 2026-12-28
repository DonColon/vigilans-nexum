import { Query } from "@/core/ecs/Query";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { LightingComponent } from "@/game/lighting/components/LightingComponent";
import { drawLight, mapLight } from "@/game/lighting/view/MapLight";
import { GridComponent } from "@/game/map/components/GridComponent";
import { MapRenderSystem } from "@/game/map/systems/MapRenderSystem";

/**
 * Lays the light over the painted map. On the "background" layer right above
 * the tileset art (13) and below everything that marks tiles (15 to 17), so
 * the range overlays keep their colours in the dark. The figures stand on top
 * of those and are lit one by one as they are drawn, see `drawLit`.
 */
export class LightingRenderSystem extends MapRenderSystem {
	public initialize(): this {
		this.queries = {
			lights: new Query({ allowlist: [LightingComponent, GridComponent, TransformComponent] })
		};

		return this;
	}

	public execute(): void {
		const view = this.mapView(this.queries.lights.getSingleResult());
		const light = view === null ? null : mapLight(view);

		if (light !== null) {
			drawLight(this.display.getLayer("background"), light);
		}
	}
}
