import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { Entity } from "@/core/ecs/Entity";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { TransformSystem } from "@/core/ecs/systems/TransformSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { drawLit, FLICKER_STEP_MS, LightingComponent, LightingFeature, LightingRenderSystem, LightingSystem, mapLight, prepareLight } from "@/game/lighting";
import { GridComponent } from "@/game/map/components/GridComponent";
import { TileMapComponent } from "@/game/map/components/TileMapComponent";
import { MapLight, MapLighting } from "@/game/map/content/MapLighting";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { Vector2D } from "@/core/math/geometry/Vector2D";

/**
 * A battle map opening with and without a `lighting` field: the light is
 * computed once, flickers on its clock, and is drawn over the map and into
 * the figures. The map is an empty 8x4 field of 24 pixel tiles.
 */
suite("Lighting Flow Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);
	const display = new Display("lighting-test", { dimension: { width: 384, height: 192 }, layers: { 1: "background" } });
	new GameStateManager();

	world.registerComponent(TransformComponent);
	world.registerComponent(GridComponent);
	world.registerComponent(TileMapComponent);

	const fire: MapLight = { column: 1, row: 1, radius: 2, color: "#ff9646", strength: 0.6, flicker: 0.5 };
	const dusk: MapLighting = { ambient: "#8080a0", lights: [{ ...fire, flicker: 0 }] };

	let feature: LightingFeature;
	let map: Entity;

	/** Opens a map the way MapState does: the entity first, then the event. */
	const open = (lighting: MapLighting | null) => {
		map = world.createEntity();
		map.addComponent(GridComponent, GridComponent.of(parseTileMap(new Array(4).fill(".".repeat(8))), 48));
		map.addComponent(TileMapComponent, { tileset: "vigilans-24", tileWidth: 24, tileHeight: 24, columns: 8, rows: 4, background: "", layers: [], lighting });
		map.addComponent(TransformComponent, { ...identityTransform });
		eventBus.dispatch("map:ready", { mapId: map.getID(), columns: 8, rows: 4, scenario: "spec" });
		eventBus.processQueue();
		eventBus.processQueue();
	};

	const light = () => map.getComponent(LightingComponent).read();
	const view = () => ({ map, grid: map.getComponent(GridComponent).read(), origin: new Vector2D(0, 0), cellSize: 48 });

	/** Runs the flicker's clock for one frame of `elapsed` ms. */
	const burn = (elapsed: number) => {
		const system = new LightingSystem(8).initialize();
		system.execute(elapsed);
		system.dispose();
	};

	/** The ways of painting used on the screen, in order. */
	const paintedWith = (paint: () => void) => {
		const operations = vi.spyOn(display.getLayer("background"), "compositeOperation");
		paint();
		const used = operations.mock.calls.map(([operation]) => operation);
		operations.mockRestore();

		return used;
	};

	const render = () => {
		const transforms = vi.spyOn(world, "getSystem").mockReturnValue({ getWorldPosition: () => new Vector2D(0, 0) } as unknown as TransformSystem);
		const system = new LightingRenderSystem(14).initialize();
		const used = paintedWith(() => system.execute());
		system.dispose();
		transforms.mockRestore();

		return used;
	};

	beforeEach(() => {
		feature = new LightingFeature();
		feature.install();
	});

	afterEach(() => {
		feature.uninstall();
		world.getEntities().forEach((entity) => world.unregisterEntity(entity));
		eventBus.processQueue();
	});

	test("a scene in another place has the light of that place, or none", () => {
		open(dusk);
		const there: MapLighting = { ambient: "#402020", lights: [] };

		for (const lighting of [there, null]) {
			const tilemap = map.getComponent(TileMapComponent);
			tilemap.update({ ...tilemap.read(), lighting });
			eventBus.dispatch("map:changed", {});
			eventBus.processQueue();

			expect(map.hasComponent(LightingComponent) ? light().lighting : null).toStrictEqual(lighting);
		}
	});

	test("A map without lights is left alone: nothing is added, nothing is drawn over it", () => {
		open(null);

		expect(map.hasComponent(LightingComponent)).toBe(false);
		expect(mapLight(view())).toBeNull();
		expect(render()).toStrictEqual([]);
	});

	test("The light is computed when the map opens, and only then", () => {
		open(dusk);

		const images = prepareLight(light());

		expect(images).toHaveLength(1);
		// 8x4 tiles of 24 pixels
		expect([images[0].shade.width, images[0].shade.height]).toStrictEqual([192, 96]);
		burn(1000);
		expect(prepareLight(light())).toBe(images);
	});

	test("A steady light has no clock, a flickering one steps through its variants", () => {
		open(dusk);
		burn(FLICKER_STEP_MS);
		expect(light().elapsed).toBe(0);

		world.unregisterEntity(map);
		eventBus.processQueue();
		open({ ...dusk, lights: [fire] });

		const images = prepareLight(light());
		const shown = [0, 1, 2, 3, 4, 5].map(() => {
			const { image } = mapLight(view())!;
			burn(FLICKER_STEP_MS);
			return images.indexOf(image);
		});

		expect(images).toHaveLength(3);
		expect(shown).toStrictEqual([0, 1, 0, 2, 1, 2]);
	});

	test("The map is darkened by multiplying, and a glow is added where a light goes beyond full brightness", () => {
		open(dusk);
		// ambient a0 = 0.63 blue, 0.5 red; the fire adds 0.6 red: 1.1
		expect(render()).toStrictEqual(["multiply", "lighter", "source-over"]);

		world.unregisterEntity(map);
		eventBus.processQueue();
		open({ ambient: "#8080a0", lights: [] });
		expect(render()).toStrictEqual(["multiply", "source-over"]);
	});

	test("A figure is painted straight onto the screen of an unlit map, and cut out and added on a lit one", () => {
		const screen = display.getLayer("background");
		const area = new Rectangle(24, 24, 96, 96);
		const painted: Graphics[] = [];
		const draw = (graphics: Graphics) => painted.push(graphics);

		open(null);
		expect(paintedWith(() => drawLit(screen, mapLight(view()), area, draw))).toStrictEqual([]);
		expect(painted).toStrictEqual([screen]);

		world.unregisterEntity(map);
		eventBus.processQueue();
		open(dusk);
		expect(paintedWith(() => drawLit(screen, mapLight(view()), area, draw))).toStrictEqual(["destination-out", "lighter", "source-over"]);
		expect(painted).toHaveLength(2);
		expect(painted[1]).not.toBe(screen);
	});
});
