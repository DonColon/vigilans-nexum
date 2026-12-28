import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { TransformSystem } from "@/core/ecs/systems/TransformSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameError } from "@/core/GameError";
import { Display } from "@/core/graphics/Display";
import { Vector2D } from "@/core/math/geometry/Vector2D";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { GridComponent } from "@/game/map/components/GridComponent";
import { TileMapComponent } from "@/game/map/components/TileMapComponent";
import { animatedFrame, parseTileAnimations, tileAnimationsAsset, TileAnimationsDocument } from "@/game/map/content/TileAnimations";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { TileMapRenderSystem } from "@/game/map/systems/TileMapRenderSystem";

/** Water (tile 1) moves as one, fire (tile 5) for itself, tile 9 stands still. */
suite("Tile Animations Test Suite", () => {
	const document: TileAnimationsDocument = {
		format: "vigilans-tile-animations",
		version: 1,
		groups: [
			{ duration: 200, scatter: false, tiles: [[1, 2, 3, 4]] },
			{ duration: 100, scatter: true, tiles: [[5, 6, 7, 8]] }
		]
	};

	suite("The rules", () => {
		const animations = parseTileAnimations(document);

		test("A tile shows its pictures in order and begins again", () => {
			expect([0, 199, 200, 400, 600, 800].map((time) => animatedFrame(animations, 1, 0, 0, time))).toEqual([1, 1, 2, 3, 4, 1]);
		});

		test("Water is at the same picture everywhere, so its waves meet at the tile edges", () => {
			expect(animatedFrame(animations, 1, 3, 2, 200)).toBe(animatedFrame(animations, 1, 0, 0, 200));
		});

		test("Fires side by side are at different pictures, each at one of its own", () => {
			// 7 and 5 per step, modulo 4 pictures: 3 on along the row, 1 on along the column.
			expect([animatedFrame(animations, 5, 0, 0, 0), animatedFrame(animations, 5, 1, 0, 0), animatedFrame(animations, 5, 0, 1, 0)]).toEqual([5, 8, 6]);
		});

		test("A tile without an animation keeps its picture", () => {
			expect(animatedFrame(animations, 9, 1, 1, 12345)).toBe(9);
		});

		test("A broken document is rejected", () => {
			const group = document.groups[0];
			const broken = [
				{ ...document, format: "other" },
				{ ...document, version: 2 },
				{ ...document, groups: undefined },
				{ ...document, groups: [{ ...group, duration: 0 }] },
				{ ...document, groups: [{ ...group, scatter: undefined }] },
				{ ...document, groups: [{ ...group, tiles: [[]] }] },
				{ ...document, groups: [{ ...group, tiles: [[1, -1]] }] },
				{ ...document, groups: [group, group] }
			];

			for (const each of broken) {
				expect(() => parseTileAnimations(each as unknown as TileAnimationsDocument)).toThrowError(GameError);
			}
		});
	});

	suite("On the map", () => {
		const world = ServiceRegistry.get<World>(World);
		const eventBus = ServiceRegistry.get<EventBus>(EventBus);
		const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
		const display = new Display("tile-animations-test", { dimension: { width: 144, height: 48 }, layers: { 1: "background" } });

		world.registerComponent(TransformComponent);
		world.registerComponent(GridComponent);
		world.registerComponent(TileMapComponent);

		let system: TileMapRenderSystem;

		/** The pictures of one frame, `elapsed` ms after the last. */
		const draw = (elapsed: number) => {
			const drawTile = vi.spyOn(display.getLayer("background"), "drawTile").mockClear().mockReturnThis();
			system.execute(elapsed);

			return drawTile.mock.calls.map(([, frame]) => frame);
		};

		beforeEach(() => {
			vi.spyOn(world, "getSystem").mockReturnValue({ getWorldPosition: () => new Vector2D(0, 0) } as unknown as TransformSystem);
			vi.spyOn(assets, "hasSpritesheet").mockReturnValue(true);

			const map = world.createEntity();
			map.addComponent(GridComponent, GridComponent.of(parseTileMap(["..."]), 48));
			map.addComponent(TileMapComponent, {
				tileset: "spec-tiles",
				tileWidth: 24,
				tileHeight: 24,
				columns: 3,
				rows: 1,
				background: "",
				layers: [{ name: "ground", tiles: [1, 5, 9], flips: [0, 0, 0] }],
				lighting: null
			});
			map.addComponent(TransformComponent, { ...identityTransform });
			eventBus.processQueue();

			system = new TileMapRenderSystem(13).initialize();
		});

		afterEach(() => {
			system.dispose();
			vi.restoreAllMocks();
			assets.deleteJson(tileAnimationsAsset("spec-tiles"));
			world.getEntities().forEach((entity) => world.unregisterEntity(entity));
			eventBus.processQueue();
		});

		test("The clock moves the tiles the tileset animates and no others", () => {
			assets.setJson(tileAnimationsAsset("spec-tiles"), document);

			// The fire on column 1 starts 7 pictures on, which is its fourth.
			expect(draw(0)).toEqual([1, 8, 9]);
			expect(draw(100)).toEqual([1, 5, 9]);
			expect(draw(100)).toEqual([2, 6, 9]);
		});

		test("Without animations the map stands still, until they have loaded", () => {
			expect(draw(200)).toEqual([1, 5, 9]);

			assets.setJson(tileAnimationsAsset("spec-tiles"), document);

			expect(draw(0)).toEqual([2, 6, 9]);
		});
	});
});
