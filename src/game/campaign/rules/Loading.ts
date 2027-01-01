import type { World } from "@/core/ecs/World";
import { LoadingComponent, LoadingData } from "@/game/campaign/components/LoadingComponent";

/** How far the one of these bundles is that is still on its way, or null once they are all there. The bundles come one after another, so one that is not on its way any more has arrived. */
export function missingBundle(world: World, bundles: readonly string[]): LoadingData | null {
	const loading = world.entityWith(LoadingComponent)?.getComponent(LoadingComponent).read() ?? null;

	return loading !== null && bundles.includes(loading.bundle) ? loading : null;
}
