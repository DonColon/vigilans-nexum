import { afterEach, beforeEach, expect, suite, test, MockInstance, vi } from "vitest";
import { AudioDevice } from "@/core/audio/AudioDevice";
import { AudioMixer } from "@/core/audio/AudioMixer";
import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { EventBus } from "@/core/events/EventBus";
import { GameState } from "@/core/GameState";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { InputDevice } from "@/core/input/InputDevice";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { ChainComponent } from "@/game/chain/components/ChainComponent";
import { BattleAnimationComponent, BattleAnimationData } from "@/game/combat/components/BattleAnimationComponent";
import { battleAnimationDuration } from "@/game/combat/view/BattleAnimation";
import { ExperienceComponent, ExperienceData, ExperiencePhase } from "@/game/experience/components/ExperienceComponent";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { MapState } from "@/game/map/states/MapState";
import { MovementComponent } from "@/game/movement/components/MovementComponent";
import { WalkComponent } from "@/game/movement/components/WalkComponent";
import { SoundId } from "@/game/sound/content/Sounds";
import { SoundFeature } from "@/game/sound/SoundFeature";
import { SoundCueSystem } from "@/game/sound/systems/SoundCueSystem";
import { SoundPlayerSystem } from "@/game/sound/systems/SoundPlayerSystem";
import { MenuSystem } from "@/game/ui/systems/MenuSystem";
import { MenuState } from "@/game/ui/states/MenuState";
import { UIFeature } from "@/game/ui/UIFeature";
import { NO_BOOST } from "@/game/units/content/UnitCatalog";
import { unitById, unitsInWorld } from "@/game/units/rules/UnitLookup";
import { UnitsFeature } from "@/game/units/UnitsFeature";
import { FakeAudioContext } from "../../core/audio/FakeAudioContext";

/**
 * What is heard while the game runs: the sound feature over the spec
 * deployment, with the audio device standing by as a list of the files it was
 * asked to play. Dardan (sword) is the player's, Hasan (axe) the enemy's.
 */
suite("Sound Flow Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);

	class MapStub extends GameState {
		public static readonly type = MapState.type;
		onEnter() {}
		onExit() {}
		onPause() {}
		onResume() {}
	}

	for (const component of [
		TransformComponent,
		GridComponent,
		GridPositionComponent,
		CursorComponent,
		WalkComponent,
		MovementComponent,
		ChainComponent,
		BattleAnimationComponent,
		ExperienceComponent
	]) {
		world.registerComponent(component as typeof WalkComponent);
	}

	new Display("sound-flow-test", { dimension: { width: 1280, height: 720 } });
	const stateManager = new GameStateManager();
	new InputDevice({ gamepad: { axisThreshold: 0.5, deadZone: 0.1 } });
	const audio = new AudioDevice({ channels: ["sound"] }, new AudioMixer(new FakeAudioContext().asContext()));

	let played: string[] = [];
	/** What was played with the music turned down. */
	let spoken: MockInstance<AudioDevice["playVoice"]>;
	let cursor: Entity;
	let features: { install(): void; uninstall(): void }[];

	const unit = (id: string) => unitById(unitsInWorld(world), id) as Entity;

	/** One frame as the loop runs it: the queue, the menus, then the sound feature's own two systems. */
	const frame = (elapsed = 16) => {
		eventBus.processQueue();
		menus.execute(elapsed, 0);
		world.getSystem(SoundCueSystem).execute();
		world.getSystem(SoundPlayerSystem).execute(elapsed);
	};
	let menus: MenuSystem;

	/** Two frames, which is how long a cue takes to be played, and what was heard in them. Long ones, so a repeated sound may start again. */
	const listen = () => {
		played = [];
		frame(60);
		frame(60);
		return played;
	};

	const fight = (changes: Partial<BattleAnimationData> = {}): Entity => {
		const entity = world.createEntity();
		const steps = [{ role: "attacker" as const, weapon: "sword" as const, connected: true, critical: false, damage: 5, attackerHp: 20, defenderHp: 15 }];

		entity.addComponent(BattleAnimationComponent, {
			attackerId: "dardan",
			defenderId: "hasan",
			attackerColumn: 4,
			attackerRow: 13,
			defenderColumn: 4,
			defenderRow: 14,
			startAttackerHp: 20,
			startDefenderHp: 20,
			steps,
			elapsed: 0,
			attackerDefeated: false,
			defenderDefeated: false,
			...changes
		});

		return entity;
	};

	const advance = (entity: Entity, elapsed: number) => {
		const component = entity.getComponent(BattleAnimationComponent);
		component.update({ ...component.read(), elapsed });
	};

	beforeEach(() => {
		vi.spyOn(audio, "playSound").mockImplementation((id) => {
			played.push(id.replace("sound-", ""));
			return undefined as never;
		});
		spoken = vi.spyOn(audio, "playVoice").mockImplementation((id) => audio.playSound(id));
		stateManager.clear();
		stateManager.registerState(MapStub);

		const map = world.createEntity();
		map.addComponent(GridComponent, GridComponent.of(parseTileMap(new Array(16).fill(".".repeat(8))), 24));
		map.addComponent(TransformComponent, { ...identityTransform });
		cursor = world.createEntity();
		cursor.addComponent(CursorComponent, {});
		cursor.addComponent(GridPositionComponent, { column: 4, row: 10 });

		features = [new UIFeature({ demo: false }), new UnitsFeature(), new SoundFeature()];
		features.forEach((feature) => feature.install());
		menus = new MenuSystem(10).initialize();

		eventBus.dispatch("map:ready", { mapId: map.getID(), columns: 8, rows: 16, scenario: "spec" });
		eventBus.processQueue();
		stateManager.switch(MapStub);
		listen();
	});

	afterEach(() => {
		menus.dispose();
		[...features].reverse().forEach((feature) => feature.uninstall());
		stateManager.clear();

		for (const entity of world.getEntities()) {
			world.unregisterEntity(entity);
		}

		eventBus.processQueue();
		vi.restoreAllMocks();
	});

	test("each phase has its own opening", () => {
		eventBus.dispatch("turn:changed", { number: 1, phase: "player" });
		expect(listen()).toEqual([SoundId.PLAYER_PHASE]);

		eventBus.dispatch("turn:changed", { number: 1, phase: "enemy" });
		expect(listen()).toEqual([SoundId.ENEMY_PHASE]);
	});

	test("the music makes room for the call of a phase, and for nothing else", () => {
		eventBus.dispatch("ui:refused", {});
		listen();
		expect(spoken).not.toHaveBeenCalled();

		eventBus.dispatch("turn:changed", { number: 1, phase: "player" });
		eventBus.dispatch("turn:changed", { number: 1, phase: "enemy" });
		listen();
		expect(spoken).toHaveBeenCalledTimes(2);
	});

	test("the map cursor ticks when it moves and not when a menu takes over", () => {
		cursor.getComponent(GridPositionComponent).update({ column: 5, row: 10 });
		expect(listen()).toEqual([SoundId.CURSOR_MOVE]);
		expect(listen()).toEqual([]);
	});

	test("a menu opens, ticks, and its closing is answered once", () => {
		stateManager.getState(MenuState).request({ id: "spec", items: ["one", "two"] });
		stateManager.push(MenuState);
		expect(listen()).toEqual([SoundId.MENU_OPEN]);

		eventBus.dispatch("ui:menuCancelled", { menu: "spec" });
		eventBus.dispatch("staff:cancelled", { unitId: "teuta" });
		expect(listen()).toEqual([SoundId.CANCEL]);
	});

	test("a unit put back is a cancel, not a cancel and a pick-up", () => {
		eventBus.dispatch("unit:returned", { unitId: "dardan", column: 4, row: 10 });
		eventBus.dispatch("unit:selected", { unitId: "dardan", column: 4, row: 10 });
		expect(listen()).toEqual([SoundId.CANCEL]);
	});

	test("confirming on an enemy answers, on an empty tile the menu does", () => {
		eventBus.dispatch("map:tileConfirmed", { column: 4, row: 14, terrain: "plain" });
		expect(listen()).toEqual([SoundId.CONFIRM]);

		eventBus.dispatch("map:tileConfirmed", { column: 0, row: 0, terrain: "plain" });
		frame(200);
		expect(listen()).toEqual([]);
	});

	test("something refused buzzes", () => {
		eventBus.dispatch("ui:refused", {});
		expect(listen()).toEqual([SoundId.INVALID]);
	});

	test("the player's go-ahead for a fight is confirmed, the enemy's is not", () => {
		eventBus.dispatch("combat:confirmed", { attackerId: "hasan", defenderId: "dardan", weaponId: "bronze-axe" });
		expect(listen()).toEqual([]);

		eventBus.dispatch("combat:confirmed", { attackerId: "dardan", defenderId: "hasan", weaponId: "bronze-sword" });
		expect(listen()).toEqual([SoundId.CONFIRM]);
	});

	test("a fight is heard swing by swing, each take in turn", () => {
		const first = fight();
		expect(listen()).toEqual(["weapon/sword-1"]);
		advance(first, 40);
		expect(listen()).toEqual(["hit/normal-1"]);
		advance(first, 100);
		expect(listen()).toEqual([SoundId.HP_DRAIN]);
		advance(first, 300);
		expect(listen()).toEqual([]);
		world.unregisterEntity(first);
		frame();

		fight();
		expect(listen()).toEqual(["weapon/sword-2"]);
	});

	test("a fight whose animation is switched off passes in silence", () => {
		const entity = fight();
		advance(entity, battleAnimationDuration(entity.getComponent(BattleAnimationComponent).read().steps));
		expect(listen()).toEqual([]);
	});

	test("the shield cracks with the blow that wore it down, and breaks when it is gone", () => {
		const chain = world.createEntity();
		chain.addComponent(ChainComponent, ChainComponent.of("hasan", 9));
		frame();

		const entity = fight();
		frame();
		frame();
		chain.getComponent(ChainComponent).update(ChainComponent.wear(ChainComponent.of("hasan", 9), 1));
		played = [];
		frame();
		expect(played).toEqual([]);
		advance(entity, 100);
		expect(listen()).toEqual(["hit/normal-1", SoundId.HP_DRAIN, SoundId.SHIELD_CRACK]);
		world.unregisterEntity(entity);
		frame();

		chain.getComponent(ChainComponent).update({ ...ChainComponent.of("hasan", 9), shield: 0 });
		expect(listen()).toEqual([SoundId.SHIELD_BREAK]);
	});

	test("the fallen are mourned on the player's side only", () => {
		eventBus.dispatch("unit:died", { unitId: "dardan" });
		expect(listen()).toEqual([SoundId.DEATH_STING]);

		eventBus.dispatch("unit:died", { unitId: "hasan" });
		expect(listen()).toEqual([SoundId.DEFEATED]);
	});

	test("a walk is heard tile by tile", () => {
		const path = [10, 11, 12].map((row) => ({ column: 4, row }));
		const walk = (elapsed: number) => unit("dardan").getComponent(WalkComponent).update({ path, elapsed, duration: 220 });

		unit("dardan").addComponent(WalkComponent, { path, elapsed: 0, duration: 220 });
		expect(listen()).toEqual(["step/grass-1"]);
		walk(120);
		expect(listen()).toEqual(["step/grass-2"]);
		walk(219);
		expect(listen()).toEqual([]);
	});

	test("healing is heard, a booster is not", () => {
		eventBus.dispatch("unit:usedItem", { unitId: "dardan", itemId: "vulnerary", healed: 10, gains: NO_BOOST });
		expect(listen()).toEqual([SoundId.HP_GAIN]);

		eventBus.dispatch("unit:usedItem", { unitId: "dardan", itemId: "energy-drop", healed: 0, gains: { ...NO_BOOST, strength: 2 } });
		expect(listen()).toEqual([]);

		eventBus.dispatch("staff:raised", { unitId: "teuta", targetId: "dardan", staffId: "heal" });
		expect(listen()).toEqual([SoundId.STAFF_CAST]);

		eventBus.dispatch("staff:resolved", { unitId: "teuta", targetId: "dardan", staffId: "heal", healed: 10 });
		expect(listen()).toEqual([SoundId.HEAL]);
	});

	test("the experience bar runs up its notes, and the level has its fanfare once", () => {
		const bar: ExperienceData = {
			unitId: "dardan",
			name: "Dardan",
			fromLevel: 1,
			fromExperience: 95,
			gained: 10,
			toLevel: 2,
			statsBefore: NO_BOOST,
			gains: NO_BOOST,
			elapsed: 0,
			phase: ExperiencePhase.FILLING,
			closed: false
		};
		const entity = world.createEntity();
		entity.addComponent(ExperienceComponent, bar);
		expect(listen()).toEqual(["exp/tick-1"]);

		entity.getComponent(ExperienceComponent).update({ ...bar, elapsed: 60 });
		expect(listen()).toEqual(["exp/tick-2"]);

		entity.getComponent(ExperienceComponent).update({ ...bar, phase: ExperiencePhase.LEVEL_UP });
		expect(listen()).toEqual([SoundId.LEVEL_UP]);
		expect(listen()).toEqual([]);
	});
});
