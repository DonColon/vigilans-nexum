import { Entity } from "@/core/ecs/Entity";
import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { I18nService } from "@/core/i18n/I18n";
import { GameCoreService } from "@/core/service/GameCoreService";
import { CutsceneCommand } from "@/game/cutscene/commands/CutsceneCommands";
import { CurtainComponent } from "@/game/cutscene/components/CurtainComponent";
import { CutsceneComponent } from "@/game/cutscene/components/CutsceneComponent";
import { CutsceneStep } from "@/game/cutscene/content/Cutscenes";
import { aged, begun, CURTAIN_MS, durationOf, linesFrom, opensDark, SKIP_HOLD_MS } from "@/game/cutscene/rules/Staging";
import { CutsceneState } from "@/game/cutscene/states/CutsceneState";
import { sceneDialog } from "@/game/cutscene/view/CutsceneView";
import { StageComponent } from "@/game/map/components/StageComponent";
import { activeMap } from "@/game/map/rules/ActiveMap";
import { DialogState } from "@/game/ui/states/DialogState";

/**
 * Plays the scene that is up: its figures and its curtain go on by the clock,
 * and its steps one after another. Lines that follow each other open one
 * textbox, and the next step waits until the player has read them. Skip is
 * asked for under the textbox too, and ends the whole scene.
 */
export class CutsceneSystem extends UpdateSystem {
	@GameCoreService(GameStateManager)
	private readonly stateManager!: GameStateManager;

	@GameCoreService(EventBus)
	private readonly events!: EventBus;

	@GameCoreService(World)
	private readonly world!: World;

	@GameCoreService(Display)
	private readonly display!: Display;

	@GameCoreService(I18nService)
	private readonly i18n!: I18nService;

	public initialize(): this {
		return this;
	}

	public execute(elapsed: number, frame: number): void {
		const state = this.stateManager.getState(CutsceneState);
		const scene = state.getScene();

		if (scene === null) {
			this.liftCurtain(elapsed);
			return;
		}

		if (scene.getComponent(CutsceneComponent).read().over) {
			return;
		}

		const component = scene.getComponent(CutsceneComponent);
		component.update(aged(component.read(), elapsed));

		if (component.read().leaving) {
			if (component.read().dark >= 1) {
				this.finish(component);
			}
			return;
		}

		if (this.isSkipped(state, scene, elapsed, frame)) {
			this.leave(component);
			return;
		}

		if (component.read().entering) {
			this.enter(state, component);
			return;
		}

		// The textbox is open.
		if (this.stateManager.peek() !== state) {
			return;
		}

		component.update({ ...component.read(), talking: false });
		this.advance(scene, state.getSteps());
	}

	/** The curtain the last scene left down goes up, as soon as there is something behind it. */
	private liftCurtain(elapsed: number): void {
		const entity = this.world.entityWith(CurtainComponent);

		if (entity === null || activeMap(this.world) === null) {
			return;
		}

		const curtain = entity.getComponent(CurtainComponent);
		const { dark: before, hold } = curtain.read();

		if (hold > 0) {
			curtain.update({ dark: before, hold: hold - elapsed });
			return;
		}

		const dark = before - elapsed / CURTAIN_MS;

		if (dark > 0) {
			curtain.update({ dark, hold });
		} else {
			this.world.unregisterEntity(entity);
		}
	}

	/** The battle is behind the curtain: the scene takes its place, and the curtain goes up again. */
	private enter(state: CutsceneState, component: CutsceneComponent): void {
		const data = component.read();

		if (data.dark < 1) {
			return;
		}

		const dark = opensDark(state.getSteps());

		state.takeStage();
		component.update({ ...data, entering: false, darkTarget: dark ? 1 : 0, pause: dark ? 0 : CURTAIN_MS });
	}

	/** The curtain comes down on the scene, unless it is down already, and the textbox goes. */
	private leave(component: CutsceneComponent): void {
		if (this.stateManager.peek() instanceof DialogState) {
			this.stateManager.pop();
		}

		component.update({ ...component.read(), skipHeld: 0, leaving: true, darkTarget: 1, darkSpeed: 1 / CURTAIN_MS });

		if (component.read().dark >= 1) {
			this.finish(component);
		}
	}

	/** Runs the skip command, and forgets a button that was let go before its time. */
	private isSkipped(state: CutsceneState, scene: Entity, elapsed: number, frame: number): boolean {
		const component = scene.getComponent(CutsceneComponent);
		const before = component.read().skipHeld;

		for (const command of state.getCommands(CutsceneCommand)) {
			command.execute(elapsed, frame, { scene });
		}

		const held = component.read().skipHeld;

		if (held === before && held > 0) {
			component.update({ ...component.read(), skipHeld: 0 });
		}

		return held >= SKIP_HOLD_MS;
	}

	/** Begins steps until one takes time or is spoken. */
	private advance(scene: Entity, steps: readonly CutsceneStep[]): void {
		const component = scene.getComponent(CutsceneComponent);

		for (let data = component.read(); data.pause <= 0 && !data.talking; data = component.read()) {
			if (data.index >= steps.length) {
				this.leave(component);
				return;
			}

			const lines = linesFrom(steps, data.index);

			if (lines.length > 0) {
				const { row } = scene.getComponent(StageComponent).read();

				component.update({ ...data, index: data.index + lines.length, talking: true });
				this.stateManager.getState(DialogState).request(sceneDialog(lines, data.actors, row, this.display.getViewportDimension(), this.i18n.getLocale(), this.i18n.getFallbackLocale()));
				this.stateManager.push(DialogState);
				return;
			}

			const step = steps[data.index];

			component.update({ ...begun(data, step), index: data.index + 1, pause: durationOf(step, data.actors) });
			this.cue(scene, step);
		}
	}

	/** What a step does outside the scene: the view, the music, a sound. */
	private cue(scene: Entity, step: CutsceneStep): void {
		switch (step.type) {
			case "camera":
				scene.getComponent(StageComponent).update({ ...scene.getComponent(StageComponent).read(), column: step.at[0], row: step.at[1], cut: step.cut === true });
				return;
			case "map":
				this.stateManager.getState(CutsceneState).showMap(step.map);
				scene.getComponent(StageComponent).update({ ...scene.getComponent(StageComponent).read(), column: step.at[0], row: step.at[1], cut: true });
				return;
			case "shake":
				scene.getComponent(StageComponent).update({ ...scene.getComponent(StageComponent).read(), shake: step.duration });
				return;
			case "music":
				this.events.dispatch("music:requested", { song: step.song, from: step.from });
				return;
			case "sound":
				this.events.dispatch("sound:requested", { sound: step.sound });
				return;
			case "together":
				step.steps.forEach((inner) => this.cue(scene, inner));
				return;
			default:
				return;
		}
	}

	/** The scene is over. It goes as soon as what follows it takes over. */
	private finish(component: CutsceneComponent): void {
		const data = component.read();

		component.update({ ...data, skipHeld: 0, over: true });
		this.events.dispatch("cutscene:finished", { scenario: data.scenario, scene: data.scene });
	}
}
