import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import layersDocument from "@/assets/sprites/modular/modular.json";
import dardanDocument from "@/assets/data/units/dardan-niveli.unit.json";
import soldierDocument from "@/assets/data/units/red-soldier.unit.json";
import banditDocument from "../../support/units/bandit.unit.json";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { identityTransform, TransformComponent } from "@/core/ecs/components/TransformComponent";
import { TransformSystem } from "@/core/ecs/systems/TransformSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { Spritesheet } from "@/core/graphics/components/Spritesheet";
import { Display } from "@/core/graphics/Display";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { Vector2D } from "@/core/math/geometry/Vector2D";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { ChargeKind, CombatAnimationComponent, CombatAnimationData } from "@/game/combat/components/CombatAnimationComponent";
import { LightingComponent } from "@/game/lighting/components/LightingComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { WalkComponent } from "@/game/movement/components/WalkComponent";
import { UnitComponent, UnitData } from "@/game/units/components/UnitComponent";
import { PopKind, UnitPopComponent } from "@/game/units/components/UnitPopComponent";
import { Facing } from "@/game/units/content/Facing";
import { parseDeployment } from "@/game/units/content/Deployments";
import { SpriteAssets } from "@/game/units/content/SpriteLayers";
import { buildUnit, placedUnit, UnitDocument } from "@/game/units/content/UnitSheets";
import { UnitRenderSystem } from "@/game/units/systems/UnitRenderSystem";
import { IDLE_STEP_MS, PoseRow } from "@/game/units/view/UnitPose";
import { BUST, bustBackdrop, drawLying, UnitSprite, unitSprite } from "@/game/units/view/UnitSprite";
import { drawUnitBust, drawUnitPortrait } from "@/game/units/view/UnitToken";

/**
 * Units on the screen: whose figure is drawn, in which pose, where and in what
 * order. The pictures are empty here - an 8x8 field of 48 pixel tiles at 0,0,
 * Dardan and the red soldier with the shipped layers, a bandit as a finished figure.
 */
suite("Unit Render Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
	const screen = new Display("unit-render-test", { dimension: { width: 384, height: 384 }, layers: { 1: "background" } }).getLayer("background");

	world.registerComponent(TransformComponent);
	world.registerComponent(GridComponent);
	world.registerComponent(GridPositionComponent);
	world.registerComponent(UnitComponent);
	world.registerComponent(UnitPopComponent);
	world.registerComponent(WalkComponent);
	world.registerComponent(CombatAnimationComponent);
	world.registerComponent(LightingComponent);

	const dardan = (changes: Partial<UnitData> = {}): UnitData => ({ ...buildUnit(dardanDocument as unknown as UnitDocument), ...changes }) as UnitData;
	const soldier = (): UnitData => buildUnit(soldierDocument as unknown as UnitDocument);
	const bandit = (): UnitData => buildUnit(banditDocument as unknown as UnitDocument);

	const sheet = (id: string, frame: number, columns: number, rows: number) =>
		assets.setSpritesheet(id, Spritesheet.fromGrid(new Image(), { type: "grid", tileWidth: frame, tileHeight: frame, columns, rows }));

	const place = (unit: UnitData, column: number, row: number) => {
		const entity = world.createEntity();
		entity.addComponent(UnitComponent, unit);
		entity.addComponent(GridPositionComponent, { column, row });

		return entity;
	};

	/** Everything drawn as a picture in one frame, `elapsed` ms after the units appeared: the sheet, the pose, the place. */
	const render = (elapsed = 0) => {
		eventBus.processQueue();

		const pictures = vi.spyOn(screen, "drawImage").mockReturnValue(undefined as never);
		const system = new UnitRenderSystem(18).initialize();
		system.execute(elapsed);
		system.dispose();

		const drawn = pictures.mock.calls as unknown as [HTMLCanvasElement, ...number[]][];

		return drawn.map(([picture, left, top, frame, , x, y, size]) => ({ picture, row: top / frame, step: left / frame, x, y, size }));
	};

	const figureOf = (unit: UnitData) => unitSprite(assets, unit) as UnitSprite;

	beforeEach(() => {
		vi.spyOn(world, "getSystem").mockReturnValue({ getWorldPosition: () => new Vector2D(0, 0) } as unknown as TransformSystem);

		// The canvas of the specs refuses a fill without a rule, which a browser takes.
		vi.spyOn(screen, "fill").mockReturnValue(undefined as never);

		assets.setJson(SpriteAssets.layers, layersDocument);
		sheet(SpriteAssets.shadow, 48, 1, 1);
		sheet(SpriteAssets.body("dardan_citizen"), 48, 4, 10);
		sheet(SpriteAssets.head("dardan"), 48, 3, 1);
		sheet(SpriteAssets.weapon("sword"), 48, 4, 1);
		sheet(SpriteAssets.body("red-soldier_armored-knight"), 48, 4, 10);
		sheet(SpriteAssets.head("red-soldier"), 48, 3, 1);
		sheet(SpriteAssets.weapon("lance"), 48, 4, 1);
		sheet(SpriteAssets.figure("enemies-npcs/bandit"), 32, 4, 4);

		const map = world.createEntity();
		map.addComponent(GridComponent, GridComponent.of(parseTileMap(new Array(8).fill(".".repeat(8))), 48));
		map.addComponent(TransformComponent, { ...identityTransform });
	});

	afterEach(() => {
		vi.restoreAllMocks();
		world.getEntities().forEach((entity) => world.unregisterEntity(entity));
		eventBus.processQueue();
	});

	test("A figure stands on the foot line of its tile, twice its size", () => {
		place(dardan(), 2, 3);

		// Middle of tile 2 at 120, foot line 144 + 42 = 186; the foot is pixel 24,44 of the frame, doubled.
		expect(render()).toStrictEqual([{ picture: figureOf(dardan()).figure, row: PoseRow.IDLE, step: 0, x: 72, y: 98, size: 96 }]);
	});

	test("A finished figure has smaller frames and stands on the same line", () => {
		place(bandit(), 2, 3);

		// Its foot is pixel 16,29: 120 - 32, 186 - 58.
		expect(render()[0]).toMatchObject({ picture: figureOf(bandit()).figure, x: 88, y: 128, size: 64 });
	});

	test("The red soldier is put together with the armour only he wears", () => {
		// Only his own body is loaded, not the one of his class.
		expect(figureOf(soldier())).toMatchObject({ frame: 48, foot: [24, 44] });
		expect(unitSprite(assets, { ...soldier(), sprite: "dardan" })).toBeNull();
	});

	test("It is put together once for everybody who looks alike", () => {
		expect(figureOf(dardan())).toBe(figureOf(dardan({ level: 7 })));
		expect(figureOf(dardan())).not.toBe(figureOf(dardan({ weapon: null })));
		expect(figureOf(dardan())).not.toBe(figureOf(dardan({ faction: "enemy" })));
	});

	test("Units further down stand before the ones behind them", () => {
		place(soldier(), 2, 4);
		place(dardan(), 2, 3);

		expect(render().map(({ picture }) => picture)).toStrictEqual([figureOf(dardan()).figure, figureOf(soldier()).figure]);
	});

	test("A unit that has acted loses its colour and stops breathing", () => {
		place(dardan(), 1, 1);
		place(dardan({ hasMoved: true }), 1, 2);

		const [ready, spent] = render(2 * IDLE_STEP_MS);

		expect(ready).toMatchObject({ picture: figureOf(dardan()).figure, step: 2 });
		expect(spent).toMatchObject({ picture: figureOf(dardan()).spent, step: 0 });
	});

	test("A unit told where to look stands that way, until its turn is behind it", () => {
		place(dardan({ facing: Facing.RIGHT }), 2, 3);
		place(dardan({ facing: Facing.RIGHT, hasMoved: true }), 2, 4);

		expect(render().map(({ row }) => row)).toStrictEqual([PoseRow.IDLE_RIGHT, PoseRow.IDLE]);
	});

	test("A walking unit is between its tiles, looking ahead", () => {
		const path = [
			{ column: 1, row: 1 },
			{ column: 2, row: 1 }
		];
		place(dardan({ hasMoved: true }), 2, 1).addComponent(WalkComponent, { path, elapsed: 50, duration: 100 });

		// Tile 1.5: middle at 96, less 48.
		expect(render()[0]).toMatchObject({ picture: figureOf(dardan()).figure, row: PoseRow.WALK_RIGHT, step: 1, x: 48 });
	});

	test("A struck unit faces its opponent and flashes white in its own outline", () => {
		const struck: CombatAnimationData = {
			facing: Facing.RIGHT,
			offsetColumn: 0,
			offsetRow: 0,
			flash: 1,
			critFlash: 0.5,
			charge: 0,
			chargeKind: ChargeKind.CRITICAL,
			hp: 3,
			alpha: 1,
			popText: "7",
			popKind: PopKind.DAMAGE,
			popAge: 0.1
		};
		const ring = vi.spyOn(screen, "strokeCircle");
		place(dardan(), 1, 1).addComponent(CombatAnimationComponent, struck);

		const drawn = render();

		expect(drawn.map(({ picture }) => picture)).toStrictEqual([figureOf(dardan()).figure, figureOf(dardan()).flash]);
		expect(drawn.map(({ row }) => row)).toStrictEqual([PoseRow.IDLE_RIGHT, PoseRow.IDLE_RIGHT]);
		expect(ring).toHaveBeenCalledTimes(1);
	});

	test("Without a figure to show, a unit is a token", () => {
		const discs = vi.spyOn(screen, "fillCircle");

		// No sprite on the sheet, a class without a body, a head that is not loaded, a figure that is not.
		place(dardan({ sprite: "" }), 1, 1);
		place(dardan({ className: "cleric" }), 2, 1);
		place(dardan({ sprite: "nobody" }), 3, 1);
		place(dardan({ sprite: "story/nobody" }), 4, 1);

		expect(render()).toStrictEqual([]);
		// Shadow and body each.
		expect(discs).toHaveBeenCalledTimes(8);
	});

	test("A window shows head and shoulders on the colour of the side, or the token", () => {
		const pictures = vi.spyOn(screen, "drawImage").mockReturnValue(undefined as never);

		drawUnitPortrait(screen, assets, dardan(), new Vector2D(40, 40), 14);
		drawUnitPortrait(screen, assets, dardan(), new Vector2D(40, 40), 14);

		const portraits = figureOf(dardan()).portraits;
		expect([...portraits.keys()]).toStrictEqual([14]);
		expect(pictures.mock.calls).toStrictEqual([
			[portraits.get(14), 26, 26],
			[portraits.get(14), 26, 26]
		]);

		drawUnitPortrait(screen, assets, dardan({ sprite: "" }), new Vector2D(40, 40), 14);
		expect(pictures).toHaveBeenCalledTimes(2);
	});

	test("A textbox shows a figure from its head to its chest, or the token", () => {
		const pictures = vi.spyOn(screen, "drawImage").mockReturnValue(undefined as never);
		const discs = vi.spyOn(screen, "fillCircle");
		const { figure, foot } = figureOf(dardan());

		drawUnitBust(screen, assets, dardan(), new Rectangle(10, 20, 128, 142));
		const backdrop = bustBackdrop(128, 142);
		expect([backdrop.width, backdrop.height]).toStrictEqual([128, 142]);
		expect(bustBackdrop(128, 142)).toBe(backdrop); // painted once
		expect(pictures.mock.calls).toStrictEqual([
			[backdrop, 10, 20],
			[figure, foot[0] - 64 / 7, foot[1] - BUST.top, 128 / 7, 142 / 7, 10, 20, 128, 142]
		]);
		expect(discs).not.toHaveBeenCalled();

		drawUnitBust(screen, assets, dardan({ sprite: "" }), new Rectangle(10, 20, 128, 142));
		expect(pictures).toHaveBeenCalledTimes(3); // the backdrop alone
		expect(discs).toHaveBeenCalled();
	});

	test("A placement can give a unit another look, and a look has to be a name", () => {
		const placement = { unit: "dardan-niveli", column: 0, row: 0 };
		const deployment = (sprite: unknown) => parseDeployment({ format: "vigilans-deployment", version: 1, map: "spec", units: [{ ...placement, sprite }] });

		expect(placedUnit(dardan(), placement).sprite).toBe("dardan");
		expect(placedUnit(dardan(), { ...placement, sprite: "generic-woman" }).sprite).toBe("generic-woman");
		expect(() => deployment("generic-woman")).not.toThrow();
		expect(() => deployment("")).toThrow(/sprite/);
		expect(() => buildUnit({ ...(dardanDocument as unknown as UnitDocument), sprite: "" })).toThrow(/sprite/);
	});

	test("A figure knocked down is its standing one tipped over, put together once", () => {
		const sprite = unitSprite(assets, dardan()) as UnitSprite;
		const pictures = vi.spyOn(screen, "drawImage").mockReturnValue(undefined as never);

		drawLying(screen, sprite, 10, 20, 2);
		drawLying(screen, sprite, 10, 20, 2);

		const [[first, ...place], [second]] = pictures.mock.calls as unknown as [HTMLCanvasElement, ...number[]][];
		expect(place).toStrictEqual([10, 20, 2 * sprite.frame, 2 * sprite.frame]);
		expect(first).not.toBe(sprite.figure);
		expect(second).toBe(first);
	});
});
