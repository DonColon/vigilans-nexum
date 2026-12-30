# Spec templates

The skeletons of a rule spec and a flow spec, for a feature built from the templates of the `create-game-feature` skill. Adapt them; do not leave placeholders or template comments behind.

## test/game/<feature>/<Name>.spec.ts (pure)

Derived from `test/game/objective/Outcome.spec.ts`.

```ts
import { test, expect, suite, afterEach } from "vitest";
import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { <Name>Component } from "@/game/<feature>/components/<Name>Component";
import { parse<Name>s } from "@/game/<feature>/content/<Name>s";
import { can<Verb> } from "@/game/<feature>/rules/<Name>";
import { UnitComponent, UnitData } from "@/game/units/components/UnitComponent";
import { buildUnit, UnitDocument } from "@/game/units/content/UnitSheets";
import dardanDocument from "../../support/units/dardan.unit.json";
import hasanDocument from "../../support/units/hasan.unit.json";

/** TEMPLATE: one sentence on what these rules decide. */
suite("<Name> Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);

	world.registerComponent(UnitComponent);
	world.registerComponent(GridPositionComponent);

	const spawned: Entity[] = [];

	const spawn = (document: unknown, column = 0, row = 0, overrides: Partial<UnitData> = {}) => {
		const entity = world.createEntity();
		entity.addComponent(UnitComponent, { ...buildUnit(document as UnitDocument), ...overrides } as UnitData);
		entity.addComponent(GridPositionComponent, { column, row });
		spawned.push(entity);
		return entity;
	};

	afterEach(() => {
		while (spawned.length > 0) {
			world.unregisterEntity(spawned.pop() as Entity);
		}
	});

	test("A player unit with an enemy on the map can <verb>", () => {
		const dardan = spawn(dardanDocument);
		const hasan = spawn(hasanDocument, 3, 3);

		expect(can<Verb>(<Name>Component.open("dardan"), dardan, [dardan, hasan])).toBe(true);
	});

	test("The sheet's format and version are checked", () => {
		expect(() => parse<Name>s({ format: "other", version: 1, entries: [] })).toThrow(/format/);
		expect(() => parse<Name>s({ format: "vigilans-<feature>", version: 2, entries: [] })).toThrow(/version/);
	});
});
```

## test/game/<feature>/<Name>Flow.spec.ts (flow)

Derived from `test/game/objective/ObjectiveFlow.spec.ts`. Install exactly the features the flow needs, in `src/index.ts` order.

```ts
import { test, expect, suite, beforeEach, afterEach } from "vitest";
import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { EventBus } from "@/core/events/EventBus";
import { GameState } from "@/core/GameState";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { InputDevice } from "@/core/input/InputDevice";
import { seedRandom } from "@/core/math/generation/Randomizer";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { MapState } from "@/game/map/states/MapState";
import { <Name>Feature } from "@/game/<feature>/<Name>Feature";
import { <Name>State } from "@/game/<feature>/states/<Name>State";
import { <Name>System } from "@/game/<feature>/systems/<Name>System";
import { PhaseBannerState } from "@/game/turn/states/PhaseBannerState";
import { TurnFeature } from "@/game/turn/TurnFeature";
import { UIFeature } from "@/game/ui/UIFeature";
import { UnitsFeature } from "@/game/units/UnitsFeature";

/** TEMPLATE: the flow end to end, in a sentence. */
suite("<Name> Flow Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);

	/** Stands in for the battle map: the framework only tells the map by its type. */
	class MapStub extends GameState {
		public static readonly type = MapState.type;
		onEnter() {
			eventBus.dispatch("map:ready", { mapId: map.getID(), columns: 8, rows: 16 });
		}
		onExit() {
			eventBus.dispatch("map:closed", {});
		}
		onPause() {}
		onResume() {}
	}

	world.registerComponent(TransformComponent);
	world.registerComponent(GridComponent);
	world.registerComponent(GridPositionComponent);
	world.registerComponent(CursorComponent);

	new Display("<feature>-test", { dimension: { width: 1280, height: 720 } });
	const stateManager = new GameStateManager();
	new InputDevice({ gamepad: { axisThreshold: 0.5, deadZone: 0.1 } });

	const sketch = new Array(16).fill(".".repeat(8));

	let features: { install(): void; uninstall(): void }[] = [];
	let map: Entity;

	const run = <T extends { execute(elapsed: number, frame: number): void; dispose(): void }>(system: T, elapsed: number) => {
		system.execute(elapsed, 0);
		system.dispose();
	};

	/** One frame as the game runs one: the queue drained once, then the clocks in schedule order. */
	const frame = (elapsed = 16) => {
		eventBus.processQueue();
		run(new <Name>System(10).initialize(), elapsed);
	};

	const dismissBanner = () => {
		if (stateManager.peek() instanceof PhaseBannerState) {
			stateManager.pop();
		}
	};

	beforeEach(() => {
		seedRandom(1);
		stateManager.clear();
		stateManager.registerState(MapStub);

		map = world.createEntity();
		map.addComponent(GridComponent, GridComponent.of(parseTileMap(sketch), 24));
		map.addComponent(TransformComponent, { ...identityTransform });

		const cursor = world.createEntity();
		cursor.addComponent(CursorComponent, {});
		cursor.addComponent(GridPositionComponent, { column: 4, row: 10 });

		stateManager.switch(MapStub); // queues map:ready

		const units = new UnitsFeature();
		const ui = new UIFeature({ demo: false });
		const turn = new TurnFeature({ dependencies: [units] });
		const feature = new <Name>Feature({ dependencies: [units, ui] });

		features = [units, ui, turn, feature];

		for (const installed of features) {
			installed.install();
		}

		eventBus.processQueue(); // map:ready - the battle is set up
		eventBus.processQueue(); // turn:changed - the player's banner
		dismissBanner();
	});

	afterEach(() => {
		for (const feature of [...features].reverse()) {
			feature.uninstall();
		}

		stateManager.clear();

		for (const entity of world.getEntities()) {
			world.unregisterEntity(entity);
		}

		eventBus.processQueue();
	});

	test("<feature>:requested opens the screen over the map", () => {
		eventBus.dispatch("<feature>:requested", { unitId: "dardan" });
		frame();

		expect(stateManager.peek()).toBeInstanceOf(<Name>State);
	});
});
```
