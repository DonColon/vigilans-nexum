import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { World } from "@/core/ecs/World";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { TransformSystem } from "@/core/ecs/systems/TransformSystem";
import { EventBus } from "@/core/events/EventBus";
import { GameState } from "@/core/GameState";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { getI18n } from "@/core/i18n/I18n";
import { InputDevice } from "@/core/input/InputDevice";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { CutsceneFinishedEvent, MusicRequestedEvent, ObjectiveAcknowledgedEvent } from "@/game.events";
import { AIFeature } from "@/game/ai/AIFeature";
import { EnemyPhaseState } from "@/game/ai/states/EnemyPhaseState";
import { CombatFeature } from "@/game/combat/CombatFeature";
import { CurtainComponent } from "@/game/cutscene/components/CurtainComponent";
import { CutsceneComponent } from "@/game/cutscene/components/CutsceneComponent";
import { SceneKind } from "@/game/cutscene/content/Cutscenes";
import { CutsceneFeature } from "@/game/cutscene/CutsceneFeature";
import { CURTAIN_HOLD_MS, CURTAIN_MS, SKIP_HOLD_MS } from "@/game/cutscene/rules/Staging";
import { CutsceneState } from "@/game/cutscene/states/CutsceneState";
import { CutsceneCueSystem } from "@/game/cutscene/systems/CutsceneCueSystem";
import { CutsceneRenderSystem } from "@/game/cutscene/systems/CutsceneRenderSystem";
import { CutsceneSystem } from "@/game/cutscene/systems/CutsceneSystem";
import { isStaged } from "@/game/map/rules/ActiveMap";
import { MapFeature } from "@/game/map/MapFeature";
import { MapState } from "@/game/map/states/MapState";
import { StageComponent } from "@/game/map/components/StageComponent";
import { MapCameraSystem } from "@/game/map/systems/MapCameraSystem";
import { GridComponent } from "@/game/map/components/GridComponent";
import { MovementFeature } from "@/game/movement/MovementFeature";
import { ObjectiveComponent, Outcome } from "@/game/objective/components/ObjectiveComponent";
import { ObjectiveFeature } from "@/game/objective/ObjectiveFeature";
import { OutcomeState } from "@/game/objective/states/OutcomeState";
import { ObjectiveSystem } from "@/game/objective/systems/ObjectiveSystem";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { EnemyPhaseSystem } from "@/game/ai/systems/EnemyPhaseSystem";
import { TurnComponent } from "@/game/turn/components/TurnComponent";
import { UnitFaction } from "@/game/units/components/UnitComponent";
import { PhaseBannerState } from "@/game/turn/states/PhaseBannerState";
import { TurnFeature } from "@/game/turn/TurnFeature";
import { DialogComponent } from "@/game/ui/components/DialogComponent";
import { DialogState } from "@/game/ui/states/DialogState";
import { UIFeature } from "@/game/ui/UIFeature";
import { unitsInWorld } from "@/game/units/rules/UnitLookup";
import * as UnitSprites from "@/game/units/view/UnitSprite";
import { UnitsFeature } from "@/game/units/UnitsFeature";

/** The scenes around a battle, on the shipped duel: when they go up, what they hold back, and what follows them. */
suite("Cutscene Flow Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const events = ServiceRegistry.get<EventBus>(EventBus);

	world.registerComponent(TransformComponent);
	getI18n();
	const display = new Display("cutscene-test", { dimension: { width: 1280, height: 720 }, layers: { 1: "background", 2: "gameplay", 3: "ui" } });
	const stateManager = new GameStateManager();
	new InputDevice({ gamepad: { axisThreshold: 0.5, deadZone: 0.1 } });

	let features: { install(): void; uninstall(): void }[] = [];
	let stop: (() => void)[] = [];
	let finished: CutsceneFinishedEvent[] = [];
	let acknowledged: ObjectiveAcknowledgedEvent[] = [];
	let songs: MusicRequestedEvent[] = [];
	let skipping = false;

	const topType = () => (stateManager.peek()?.constructor as typeof GameState).type;
	const scene = () => stateManager.getState(CutsceneState).getScene()?.getComponent(CutsceneComponent).read() ?? null;
	const scenes = () => finished.map((event) => event.scene);

	/** One frame: the queue, then the systems a scene takes part in, in their order. */
	const frame = (elapsed = 16) => {
		events.processQueue();

		for (const system of [new CutsceneCueSystem(5), new ObjectiveSystem(6), new EnemyPhaseSystem(8), new CutsceneSystem(10)]) {
			system.initialize();
			system.execute(elapsed, 0);
			system.dispose();
		}
	};

	/** Reads every textbox away until the scene is over. */
	const watch = () => {
		for (let guard = 0; guard < 200 && scene()?.over === false; guard++) {
			if (stateManager.peek() instanceof DialogState) {
				stateManager.pop();
			}

			frame(1000);
		}
	};

	const begin = (resumed = false, scenario = "bellum-duel", map = "map-market-square") => {
		stateManager.getState(MapState).request({ scenario, map });
		events.dispatch("campaign:chapterStarted", { chapter: scenario, number: 1, resumed, continues: false });
		stateManager.switch(MapState);
		frame();
	};

	const fell = (unitId: string) => {
		events.dispatch("unit:died", { unitId });
		frame();
		frame();
	};

	beforeEach(() => {
		const ui = new UIFeature({ demo: false });
		const units = new UnitsFeature();
		const turn = new TurnFeature();
		const combat = new CombatFeature();
		const movement = new MovementFeature();
		const ai = new AIFeature();
		const objective = new ObjectiveFeature();
		features = [new MapFeature(), ui, units, turn, combat, movement, ai, objective, new CutsceneFeature()];
		features.forEach((feature) => feature.install());

		finished = [];
		acknowledged = [];
		songs = [];
		skipping = false;
		stop = [
			events.subscribe("cutscene:finished", (event) => void finished.push(event)),
			events.subscribe("objective:acknowledged", (event) => void acknowledged.push(event), -1),
			events.subscribe("music:requested", (event) => void songs.push(event))
		];

		const [skip] = stateManager.getState(CutsceneState).getCommands();
		vi.spyOn((skip as unknown as { binding: { condition(): boolean } }).binding, "condition").mockImplementation(() => skipping);
	});

	afterEach(() => {
		stop.forEach((unsubscribe) => unsubscribe());

		while (stateManager.peek() !== null) {
			stateManager.pop();
		}

		world.entitiesWith(CurtainComponent).forEach((curtain) => world.unregisterEntity(curtain));

		// Twice: a battle that was starting over still opens its first turn.
		events.processQueue();
		events.processQueue();
		features.reverse().forEach((feature) => feature.uninstall());
		vi.restoreAllMocks();
	});

	test("A scene may play in another place, and the battle's map comes back as it was, however the scene ends", () => {
		const changed = vi.fn();
		stop.push(events.subscribe("map:changed", changed));
		vi.spyOn(console, "error").mockImplementation(() => undefined);
		begin();

		const state = stateManager.getState(CutsceneState);
		const grid = () => world.entityWith(GridComponent)?.getComponent(GridComponent).read();
		const before = structuredClone(grid());

		state.showMap("nowhere");
		expect(grid()).toStrictEqual(before);

		state.showMap("bellum-burning-streets");
		expect(grid()).toMatchObject({ columns: 46, rows: 20 });
		state.showMap("market-square");
		state.showMap("bellum-burning-streets");

		skipping = true;
		frame(SKIP_HOLD_MS);
		frame();
		frame();

		expect(scene()).toBeNull();
		expect(grid()).toStrictEqual(before);
		frame();
		expect(changed).toHaveBeenCalledTimes(4);
	});

	test("The opening goes up with the map and holds the first turn until it has been watched", () => {
		begin();

		expect(topType()).toBe(CutsceneState.type);
		expect(isStaged(world)).toBe(true);
		expect(scene()).toMatchObject({ scenario: "bellum-duel", scene: SceneKind.OPENING, dark: 1 });

		frame();
		expect(stateManager.peek()).not.toBeInstanceOf(PhaseBannerState);

		watch();
		expect(songs.map(({ song }) => song)).toStrictEqual(["friendly-duel"]);

		// It ends where the battle begins, and the curtain falls between the two all the same.
		expect(scene()).toMatchObject({ over: true, dark: 1 });

		frame(); // cutscene:finished
		expect(isStaged(world)).toBe(true);
		frame(); // turn:changed
		expect(isStaged(world)).toBe(false);
		expect(stateManager.peek()).toBeInstanceOf(PhaseBannerState);
		expect(scenes()).toStrictEqual([SceneKind.OPENING]);
	});

	test("A line opens the textbox, and the scene waits for it", () => {
		begin();
		for (let pass = 0; pass < 3; pass++) {
			frame(2000);
		}

		const dialog = stateManager.getState(DialogState).getDialog()?.getComponent(DialogComponent).read();
		const index = scene()?.index;

		expect(dialog?.speaker).toBe("");
		expect(dialog?.pages).toHaveLength(1);
		frame(5000);
		expect(scene()?.index).toBe(index);
	});

	test("Holding skip ends the scene through its textbox, letting go in time does not", () => {
		begin();
		for (let pass = 0; pass < 3; pass++) {
			frame(2000);
		}
		expect(stateManager.peek()).toBeInstanceOf(DialogState);

		skipping = true;
		frame(SKIP_HOLD_MS / 2);
		expect(scene()?.skipHeld).toBe(SKIP_HOLD_MS / 2);
		skipping = false;
		frame();
		expect(scene()).toMatchObject({ skipHeld: 0, over: false });

		skipping = true;
		frame(SKIP_HOLD_MS);
		expect(stateManager.peek()).toBeInstanceOf(CutsceneState);
		expect(scene()).toMatchObject({ over: false, leaving: true });
		frame(CURTAIN_MS);
		expect(scene()).toMatchObject({ over: true, dark: 1 });
		frame();
		frame();
		expect(stateManager.peek()).toBeInstanceOf(PhaseBannerState);
		expect(unitsInWorld(world)).toHaveLength(6);
	});

	test("A battle taken up where it was suspended, or entered without a chapter, has no opening", () => {
		begin(true);
		frame();

		expect(scene()).toBeNull();
		expect(stateManager.peek()).toBeInstanceOf(PhaseBannerState);
	});

	test("The closing stands between the victory and what follows it", () => {
		begin(true);
		frame();
		stateManager.pop(); // the phase banner

		events.dispatch("objective:acknowledged", { outcome: Outcome.VICTORY });
		frame();
		expect(scene()?.scene).toBe(SceneKind.CLOSING);
		expect(acknowledged).toHaveLength(0);

		watch();
		frame();
		frame();
		expect(acknowledged).toMatchObject([{ outcome: Outcome.VICTORY }]);
		expect(scenes()).toStrictEqual([SceneKind.CLOSING]);
	});

	test.each([false, true])("Losing the duel is told by a scene instead of the banner, and the duel starts over without its opening (enemy phase: %s)", (enemyPhase) => {
		begin();
		watch();
		frame();
		frame();
		stateManager.pop(); // the phase banner

		if (enemyPhase) {
			const turn = world.entityWith(TurnComponent)?.getComponent(TurnComponent);
			turn?.update({ ...turn.read(), phase: UnitFaction.ENEMY });
			frame(0);
			expect(stateManager.peek()).toBeInstanceOf(EnemyPhaseState);
		}

		fell("dardan-niveli");
		frame();
		expect(stateManager.getCurrentStates().some((state) => state instanceof OutcomeState)).toBe(false);
		expect(scene()?.scene).toBe(SceneKind.DEFEAT);

		watch();
		for (let pass = 0; pass < 4; pass++) {
			frame();
		}

		expect(acknowledged).toMatchObject([{ outcome: Outcome.DEFEAT }]);
		expect(scene()).toBeNull();
		expect(unitsInWorld(world)).toHaveLength(6);
		expect(stateManager.peek()).toBeInstanceOf(PhaseBannerState);

		// The song of the scene before the duel is back, once the battle's has faded.
		expect(songs.map(({ song }) => song)).toStrictEqual(["friendly-duel", "", "friendly-duel"]);

		// The lost battle is gone: its map and its cursor do not stay beside the new ones.
		expect(world.entitiesWith(CursorComponent)).toHaveLength(1);
		expect(world.entitiesWith(GridComponent)).toHaveLength(1);
	});

	test("The chain attack on the red soldier hands over to the story once the map is quiet, and the battle does not go on", () => {
		begin(true, "bellum-soldier", "map-bellum-orphanage-war");
		frame();
		const objective = world.entityWith(ObjectiveComponent)?.getComponent(ObjectiveComponent);
		objective?.update({ ...objective.read(), outcome: Outcome.VICTORY });
		frame();
		expect(scene()).toBeNull(); // something still runs over the map

		stateManager.pop();
		frame();
		frame();
		expect(scene()?.scene).toBe(SceneKind.TAKEOVER);

		watch();
		frame();
		frame();
		expect(acknowledged).toMatchObject([{ outcome: Outcome.VICTORY }]);
		expect(scenes()).toStrictEqual([SceneKind.TAKEOVER]);
		expect(songs.map(({ song, from }) => [song, from])).toStrictEqual([
			["", undefined],
			["burning-bellum", 69.47],
			["", undefined],
			["after-the-storm", undefined],
			["", undefined]
		]);
		expect(stateManager.getCurrentStates().some((state) => state instanceof OutcomeState)).toBe(false);
	});

	test("A curtain falls between the battle and a scene, and between the scene and what follows", () => {
		const staged = () => world.entityWith(StageComponent) !== null;
		const curtain = () => world.entityWith(CurtainComponent)?.getComponent(CurtainComponent).read().dark ?? 0;
		begin(true);
		frame();
		stateManager.pop(); // the phase banner

		events.dispatch("objective:acknowledged", { outcome: Outcome.VICTORY });
		frame(CURTAIN_MS / 2);
		expect(scene()).toMatchObject({ entering: true, index: 0 });
		expect(staged()).toBe(false);

		frame(CURTAIN_MS);
		expect(scene()).toMatchObject({ entering: false, dark: 1, index: 0 });
		expect(staged()).toBe(true);

		frame(CURTAIN_MS);
		expect(scene()?.dark).toBe(0);
		expect(scene()?.index).toBeGreaterThan(0);

		watch();
		expect(scene()).toMatchObject({ over: true, dark: 1 });
		frame();
		frame();
		expect(scene()).toBeNull();

		const left = curtain();
		expect(left).toBe(1); // it waits for a scene that may follow
		frame(CURTAIN_HOLD_MS);
		frame();
		expect(curtain()).toBeLessThan(left);
		frame(CURTAIN_MS);
		frame();
		expect(curtain()).toBe(0);
	});

	test("The next scene takes over the curtain the last one left down, and lifts it itself", () => {
		const state = stateManager.getState(CutsceneState);
		begin(true);
		world.createEntity().addComponent(CurtainComponent, { dark: 1, hold: 0 });
		state.request({ data: CutsceneComponent.opening("bellum-duel", SceneKind.OPENING, []), camera: [15, 15], steps: [{ type: "wait", duration: 100 }] });
		stateManager.push(CutsceneState);

		expect(world.entityWith(CurtainComponent)).toBeNull();
		expect(scene()).toMatchObject({ dark: 1, darkTarget: 0, pause: CURTAIN_MS });
	});

	test("A victory without a scene of its own gets the banner", () => {
		begin(true);
		frame();
		stateManager.pop();
		fell("hasan-duel");

		expect(stateManager.peek()).toBeInstanceOf(OutcomeState);
	});

	test("The view is led by the scene, and the curtain and the way to skip are drawn over it", () => {
		begin();

		const camera = new MapCameraSystem(11).initialize();
		const map = () => world.entityWith(GridComponent)?.getComponent(TransformComponent).read();
		camera.execute(16);
		expect(map()).toMatchObject({ x: Math.round((1280 - 48) / 2) - 15 * 48, y: Math.round((720 - 48) / 2) - 9 * 48 });

		for (let pass = 0; pass < 3; pass++) {
			frame(2000);
		}
		camera.execute(16);
		expect(map()?.y).toBeLessThan(Math.round((720 - 48) / 2) - 9 * 48);
		camera.execute(10_000);
		expect(map()?.y).toBe(Math.round((720 - 48) / 2) - 16 * 48);

		// Trembling ground moves the view sideways and leaves it where it was.
		const still = map()?.x as number;
		const stage = stateManager.getState(CutsceneState).getScene()?.getComponent(StageComponent);
		stage?.update({ ...stage.read(), shake: 500 });
		const seen = Array.from({ length: 40 }, () => {
			camera.execute(16);
			return map()?.x as number;
		});
		expect(Math.max(...seen)).toBeGreaterThan(still);
		expect(Math.min(...seen)).toBeLessThan(still);
		expect(seen.at(-1)).toBe(still);
		camera.dispose();

		if (!world.hasSystem(TransformSystem)) {
			world.registerSystem(TransformSystem, 0);
		}
		vi.spyOn(world.getSystem(TransformSystem), "getWorldPosition").mockReturnValue({ x: 0, y: 0 } as never);
		const curtain = vi.spyOn(display.getLayer("gameplay"), "fillRectangle").mockReturnValue(display.getLayer("gameplay"));
		const bathed = vi.spyOn(display.getLayer("background"), "fillRectangle").mockReturnValue(display.getLayer("background"));
		const written = vi.spyOn(display.getLayer("ui"), "fillText").mockImplementation(() => undefined);
		const component = stateManager.getState(CutsceneState).getScene()?.getComponent(CutsceneComponent);
		component?.update({ ...component.read(), dark: 0.5, tint: "#ff0000", tinted: 0.5 });

		// One of the figures is down; the pictures themselves are not loaded here.
		const figure = { frame: 48, foot: [24, 40], figure: document.createElement("canvas") } as never;
		vi.spyOn(UnitSprites, "unitSprite").mockReturnValue(figure);
		vi.spyOn(UnitSprites, "drawPose").mockReturnValue(undefined);
		const lying = vi.spyOn(UnitSprites, "drawLying").mockReturnValue(undefined);
		component?.update({ ...component.read(), actors: component.read().actors.map((actor, index) => ({ ...actor, lying: index === 0 })) });

		const render = new CutsceneRenderSystem(51).initialize();
		render.execute(16);
		render.dispose();

		expect(curtain).toHaveBeenCalledOnce();
		expect(bathed).toHaveBeenCalledOnce();
		expect(written).toHaveBeenCalled();
		expect(lying).toHaveBeenCalledOnce();
	});
});
