import { AssetStorage } from "@/core/assets/AssetStorage";
import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { GameCoreService } from "@/core/service/GameCoreService";
import { EnemyPhaseState } from "@/game/ai/states/EnemyPhaseState";
import { SceneKind, sceneOf } from "@/game/cutscene/content/Cutscenes";
import { MapState } from "@/game/map/states/MapState";
import { ObjectiveComponent, Outcome } from "@/game/objective/components/ObjectiveComponent";

/**
 * Watches for the end of a battle that is told by a scene instead of the
 * outcome banner. It waits for the map to be quiet, as the banner does, and
 * runs just ahead of [[ObjectiveSystem]], so the banner never goes up.
 */
export class CutsceneCueSystem extends UpdateSystem {
	@GameCoreService(AssetStorage)
	private readonly assets!: AssetStorage;

	@GameCoreService(EventBus)
	private readonly events!: EventBus;

	@GameCoreService(GameStateManager)
	private readonly stateManager!: GameStateManager;

	@GameCoreService(World)
	private readonly world!: World;

	public initialize(): this {
		return this;
	}

	public execute(): void {
		const component = this.world.entityWith(ObjectiveComponent)?.getComponent(ObjectiveComponent);
		const objective = component?.read();
		const top = this.stateManager.peek();

		if (component === undefined || objective === undefined || objective.outcome === "" || objective.acknowledged || !(top instanceof MapState || top instanceof EnemyPhaseState)) {
			return;
		}

		const scene = objective.outcome === Outcome.VICTORY ? SceneKind.TAKEOVER : SceneKind.DEFEAT;

		if (sceneOf(this.assets, this.stateManager.getState(MapState).getBattle().scenario, scene) === null) {
			return;
		}

		component.update({ ...objective, acknowledged: true });
		this.events.dispatch("cutscene:requested", { scene });
	}
}
