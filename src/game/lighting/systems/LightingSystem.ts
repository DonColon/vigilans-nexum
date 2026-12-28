import { Query } from "@/core/ecs/Query";
import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { LightingComponent } from "@/game/lighting/components/LightingComponent";

/** Runs the flicker's clock, menus open or not: a fire does not wait for the player. */
export class LightingSystem extends UpdateSystem {
	public initialize(): this {
		this.queries = {
			lights: new Query({ allowlist: [LightingComponent] })
		};

		return this;
	}

	public execute(elapsed: number): void {
		const component = this.queries.lights.getSingleResult()?.getComponent(LightingComponent);

		if (component && LightingComponent.flickers(component.read())) {
			const data = component.read();
			component.update({ ...data, elapsed: data.elapsed + elapsed });
		}
	}
}
