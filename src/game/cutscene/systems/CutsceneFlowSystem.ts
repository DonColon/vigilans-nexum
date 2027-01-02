import { AssetStorage } from "@/core/assets/AssetStorage";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { I18nService } from "@/core/i18n/I18n";
import { GameCoreService } from "@/core/service/GameCoreService";
import { CampaignChapterStartedEvent, CutsceneFinishedEvent, ObjectiveAcknowledgedEvent, TurnChangedEvent } from "@/game.events";
import { CutsceneComponent, CutsceneData } from "@/game/cutscene/components/CutsceneComponent";
import { SceneKind, sceneOf } from "@/game/cutscene/content/Cutscenes";
import { castOf } from "@/game/cutscene/rules/Cast";
import { CutsceneState } from "@/game/cutscene/states/CutsceneState";
import { EnemyPhaseState } from "@/game/ai/states/EnemyPhaseState";
import { MapState } from "@/game/map/states/MapState";
import { Outcome } from "@/game/objective/components/ObjectiveComponent";

/**
 * When a scene is played, and what follows it:
 *
 *  - **Opening**: a chapter of the campaign began (`campaign:chapterStarted`)
 *    and its battle stands. It goes up with the map, or after the preparations
 *    where there are any, and the first `turn:changed` is held until it is
 *    over. A battle that starts over after a defeat, or is taken up where it
 *    was suspended, has none.
 *  - **Closing**: a victory was acknowledged. `objective:acknowledged` is
 *    claimed ahead of the campaign and sent again once the scene is over.
 *  - **Takeover** and **defeat** stand in for the outcome banner:
 *    [[CutsceneCueSystem]] asks for them (`cutscene:requested`), and the
 *    outcome is acknowledged when they are over.
 *
 * A scene that is over (`cutscene:finished`) stays up until the event it held
 * back arrives again, so the battle's units are not seen for a moment in
 * between. [[CutsceneSystem]] plays it meanwhile. An opening comes with its
 * map; every other scene comes while the battle is on screen, and a curtain
 * falls between the two.
 */
export class CutsceneFlowSystem extends ReactiveSystem {
	@GameCoreService(AssetStorage)
	private readonly assets!: AssetStorage;

	@GameCoreService(I18nService)
	private readonly i18n!: I18nService;

	/** The scenario whose opening is still to be played, or "". */
	private awaited = "";

	/** The first turn of the battle, held while its opening is played. */
	private held: Pick<TurnChangedEvent, "number" | "phase"> | null = null;

	public initialize(): this {
		this.subscribe("campaign:chapterStarted", (event) => this.await(event));
		// Below the preparations (-3): they come first.
		this.subscribe("map:ready", () => this.openWithMap(), -4);
		this.subscribe("map:closed", () => (this.held = null));
		// Behind a resumed battle (11) and the preparations (10), ahead of the phase banner (0).
		this.subscribe("turn:changed", (event) => this.onTurnChanged(event), 9);
		// Ahead of the campaign (1), which leads on to the next battle.
		this.subscribe("objective:acknowledged", (event) => this.onAcknowledged(event), 2);
		this.subscribe("cutscene:requested", (event) => this.play(event.scene));
		this.subscribe("cutscene:finished", (event) => this.onFinished(event));

		return this;
	}

	private await(event: CampaignChapterStartedEvent): void {
		this.awaited = event.resumed ? "" : event.chapter;
	}

	private openWithMap(): void {
		if (this.stateManager.peek() instanceof MapState) {
			this.playOpening();
		}
	}

	private playOpening(): boolean {
		const due = this.awaited !== "" && this.awaited === this.scenario();
		this.awaited = "";

		return due && this.play(SceneKind.OPENING);
	}

	private onTurnChanged(event: TurnChangedEvent): void {
		if (this.scene()?.over === true) {
			this.takeDown();
			return;
		}

		if (this.scene() !== null || this.playOpening()) {
			this.held = { number: event.number, phase: event.phase };
			event.stopPropagation();
		}
	}

	private onAcknowledged(event: ObjectiveAcknowledgedEvent): void {
		if (this.scene()?.over === true) {
			this.takeDown();
			return;
		}

		if (event.outcome === Outcome.VICTORY && this.play(SceneKind.CLOSING)) {
			event.stopPropagation();
		}
	}

	/** What the scene stood in front of goes on. */
	private onFinished(event: CutsceneFinishedEvent): void {
		if (event.scene !== SceneKind.OPENING) {
			this.events.dispatch("objective:acknowledged", { outcome: event.scene === SceneKind.DEFEAT ? Outcome.DEFEAT : Outcome.VICTORY });
			return;
		}

		if (this.held !== null) {
			this.events.dispatch("turn:changed", this.held);
			this.held = null;
		}
	}

	/** Puts a scene of this battle up. False when it has none. */
	private play(kind: SceneKind): boolean {
		const scenario = this.scenario();
		const script = sceneOf(this.assets, scenario, kind);

		if (script === null) {
			return false;
		}

		// Only here, with the scene going up at once: taken off any sooner, the
		// enemy phase holds the map again before the turn knows the battle is over,
		// and starting over then leaves the old map and its cursor behind.
		if (this.stateManager.peek() instanceof EnemyPhaseState) {
			this.stateManager.pop();
		}

		const actors = castOf(this.assets, script.cast, this.i18n.getLocale(), this.i18n.getFallbackLocale());

		this.stateManager
			.getState(CutsceneState)
			.request({ data: { ...CutsceneComponent.opening(scenario, kind, actors), entering: kind !== SceneKind.OPENING }, camera: script.camera, steps: script.steps });
		this.stateManager.push(CutsceneState);

		return true;
	}

	private takeDown(): void {
		if (this.stateManager.peek() instanceof CutsceneState) {
			this.stateManager.pop();
		}
	}

	private scene(): CutsceneData | null {
		return this.world.entityWith(CutsceneComponent)?.getComponent(CutsceneComponent).read() ?? null;
	}

	private scenario(): string {
		return this.stateManager.getState(MapState).getBattle().scenario;
	}
}
