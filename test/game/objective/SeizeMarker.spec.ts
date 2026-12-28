import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { TransformSystem } from "@/core/ecs/systems/TransformSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { Display } from "@/core/graphics/Display";
import { Vector2D } from "@/core/math/geometry/Vector2D";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { GridComponent } from "@/game/map/components/GridComponent";
import { TileMapComponent } from "@/game/map/components/TileMapComponent";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { ObjectiveComponent, ObjectiveData, SeizeMarkerRenderSystem, SeizeMarkerTheme, WinCondition } from "@/game/objective";

/**
 * The flag on the tile a battle is won on, drawn over an empty 8x4 field of 48
 * pixel tiles whose own tileset is the old 16 pixel one: the flag comes from
 * the game's tileset all the same, and as large as the tile.
 */
suite("Seize Marker Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
	const display = new Display("seize-marker-test", { dimension: { width: 384, height: 192 }, layers: { 1: "background" } });

	world.registerComponent(TransformComponent);
	world.registerComponent(GridComponent);
	world.registerComponent(TileMapComponent);
	world.registerComponent(ObjectiveComponent);

	/** Draws one frame with this objective, and says what was drawn from which sheet. */
	const draw = (win: ObjectiveData["win"]) => {
		const objective = world.createEntity();
		objective.addComponent(ObjectiveComponent, ObjectiveComponent.open({ win, seizeColumn: 5, seizeRow: 2, target: "", protect: [], atLeast: 0 }));
		eventBus.processQueue();

		const drawTile = vi.spyOn(display.getLayer("background"), "drawTile").mockReturnThis();
		const system = new SeizeMarkerRenderSystem(15).initialize();
		system.execute(0);
		system.dispose();

		return drawTile.mock.calls;
	};

	beforeEach(() => {
		vi.spyOn(world, "getSystem").mockReturnValue({ getWorldPosition: () => new Vector2D(10, 20) } as unknown as TransformSystem);
		vi.spyOn(assets, "hasSpritesheet").mockImplementation((id) => id === SeizeMarkerTheme.sheet);

		const map = world.createEntity();
		map.addComponent(GridComponent, GridComponent.of(parseTileMap(new Array(4).fill(".".repeat(8))), 48));
		map.addComponent(TileMapComponent, { tileset: "kenney-1bit", tileWidth: 16, tileHeight: 16, columns: 8, rows: 4, background: "", layers: [], lighting: null });
		map.addComponent(TransformComponent, { ...identityTransform });
	});

	afterEach(() => {
		vi.restoreAllMocks();
		world.getEntities().forEach((entity) => world.unregisterEntity(entity));
		eventBus.processQueue();
	});

	test("The flag of the game's tileset stands on the tile to seize, at the tile's size", () => {
		// Tile 5,2 lies at 10 + 5 * 48, 20 + 2 * 48; at time 0 the flag is half way up its bob,
		// round(2 / 2) = 1 pixel of the 24 a tile has, drawn at twice its size.
		expect(draw(WinCondition.SEIZE)).toStrictEqual([["vigilans-24", SeizeMarkerTheme.frame, 250, 116 - 2, 2]]);
	});

	test("A battle won by rout has no flag", () => {
		expect(draw(WinCondition.ROUT)).toStrictEqual([]);
	});
});
