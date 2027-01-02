import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { LightingComponent } from "@/game/lighting/components/LightingComponent";
import { prepareLight } from "@/game/lighting/view/MapLight";
import { TileMapComponent } from "@/game/map/components/TileMapComponent";

/**
 * Lights a battle map when it opens: takes the lights off the tile map, puts
 * them on the map's entity and computes the light maps there and then, so no
 * frame of the battle has to. A map without lights is left alone. A scene that
 * shows another place (`map:changed`) has the light of that place. There is
 * nothing to clean up - the component goes with the map.
 */
export class LightingFlowSystem extends ReactiveSystem {
	public initialize(): this {
		this.subscribe("map:ready", () => this.light());
		this.subscribe("map:changed", () => this.light());

		return this;
	}

	private light(): void {
		const map = this.world.entityWith(TileMapComponent);
		const tilemap = map?.getComponent(TileMapComponent).read();

		if (map?.hasComponent(LightingComponent)) {
			map.removeComponent(LightingComponent);
		}

		if (!map || !tilemap?.lighting) {
			return;
		}

		map.addComponent(LightingComponent, { lighting: tilemap.lighting, columns: tilemap.columns, rows: tilemap.rows, tileSize: tilemap.tileWidth, elapsed: 0 });
		prepareLight(map.getComponent(LightingComponent).read());
	}
}
