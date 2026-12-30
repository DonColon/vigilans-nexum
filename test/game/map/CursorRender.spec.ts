import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import animationsDocument from "@/assets/data/tilesets/vigilans-24.animations.json";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { TransformSystem } from "@/core/ecs/systems/TransformSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { Spritesheet } from "@/core/graphics/components/Spritesheet";
import { Display } from "@/core/graphics/Display";
import { Vector2D } from "@/core/math/geometry/Vector2D";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { tileAnimationsAsset } from "@/game/map/content/TileAnimations";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { CursorRenderSystem } from "@/game/map/systems/CursorRenderSystem";
import { MapTheme } from "@/game/map/view/MapTheme";

/** The map cursor on the screen: the tileset's own tile, moving at the tileset's pace. */
suite("Cursor Render Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
	const screen = new Display("cursor-render-test", { dimension: { width: 384, height: 384 }, layers: { 1: "gameplay" } }).getLayer("gameplay");

	const { sheet, frame, tileSize } = MapTheme.cursor;
	const { duration, tiles } = animationsDocument.groups.find((group) => group.tiles.some(([first]) => first === frame))!;
	const frames = tiles.find(([first]) => first === frame)!;

	world.registerComponent(TransformComponent);
	world.registerComponent(GridComponent);
	world.registerComponent(CursorComponent);

	let system: CursorRenderSystem;

	/** What one render `elapsed` ms later puts on the screen. */
	const render = (elapsed = 0) => {
		eventBus.processQueue();

		const drawn = vi.spyOn(screen, "drawTile").mockReturnValue(screen);
		drawn.mockClear();
		system.execute(elapsed);

		return drawn.mock.calls;
	};

	const loadTileset = () => {
		assets.setSpritesheet(sheet, Spritesheet.fromGrid(new Image(), { type: "grid", tileWidth: tileSize, tileHeight: tileSize, columns: 48, rows: 103 }));
		assets.setJson(tileAnimationsAsset(sheet), animationsDocument);
	};

	beforeEach(() => {
		assets.deleteSpritesheet(sheet);
		assets.deleteJson(tileAnimationsAsset(sheet));

		vi.spyOn(ServiceRegistry.get<Display>(Display), "getLayer").mockReturnValue(screen);
		vi.spyOn(world, "getSystem").mockReturnValue({ getWorldPosition: () => new Vector2D(96, 144) } as unknown as TransformSystem);

		world.createEntity().addComponent(GridComponent, GridComponent.of(parseTileMap(new Array(8).fill(".".repeat(8))), 48));

		const cursor = world.createEntity();
		cursor.addComponent(CursorComponent, {});
		cursor.addComponent(TransformComponent, { ...identityTransform });

		system = new CursorRenderSystem(20).initialize();
	});

	afterEach(() => {
		system.dispose();
		vi.restoreAllMocks();
		world.getEntities().forEach((entity) => world.unregisterEntity(entity));
		eventBus.processQueue();
	});

	test("Covers the tile it is on", () => {
		loadTileset();

		expect(render()).toStrictEqual([[sheet, frame, 96, 144, 48 / tileSize]]);
	});

	test("Moves through the tileset's frames and starts over", () => {
		loadTileset();

		const shown = [render()[0][1], ...frames.map(() => render(duration)[0][1])];

		expect(shown).toStrictEqual([...frames, frames[0]]);
		expect(new Set(shown).size).toBeGreaterThan(1);
	});

	test("Draws nothing until the tileset has loaded, and appears once it has", () => {
		expect(render()).toStrictEqual([]);

		loadTileset();

		expect(render()).toHaveLength(1);
	});
});
