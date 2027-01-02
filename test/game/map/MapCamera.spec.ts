import { describe, expect, it } from "vitest";
import { CAMERA_MARGIN_TILES, cameraCentred, cameraGlide, cameraOffset, cameraOpening, cameraShake } from "@/game/map/rules/MapCamera";
import { GridComponent } from "@/game/map/components/GridComponent";
import { parseTileMap } from "@/game/map/content/TileMaps";
import { hudOnRight, hudPlateX, TileInfoHud } from "@/game/map/view/TileInfoHud";

describe("Map Camera Test Suite", () => {
	const cellSize = 48;
	// The market square's 31 rows on the 15-row screen.
	const axis = { cellSize, mapSize: 31 * cellSize, viewSize: 15 * cellSize };

	it("A map that fits the screen stays centred, wherever the cursor is", () => {
		const fits = { cellSize, mapSize: 5 * cellSize, viewSize: 15 * cellSize };

		expect(cameraOffset({ ...fits, offset: 0, cursor: 0 })).toBe(240);
		expect(cameraOffset({ ...fits, offset: 240, cursor: 4 * cellSize })).toBe(240);
		expect(cameraCentred({ ...fits, cursor: 0 })).toBe(240);
	});

	it("Trembling ground throws the view about less and less, and then lets it be", () => {
		const reach = (from: number, to: number) => Math.max(...Array.from({ length: to - from }, (_, at) => Math.abs(cameraShake(from + at))));

		expect(reach(400, 600)).toBeGreaterThan(reach(1, 100));
		expect(cameraShake(0)).toBe(0);
	});

	it("The view does not move while the cursor is inside the margins", () => {
		const offset = -8 * cellSize;

		for (const row of [8 + CAMERA_MARGIN_TILES, 15, 8 + 14 - CAMERA_MARGIN_TILES]) {
			expect(cameraOffset({ ...axis, offset, cursor: row * cellSize })).toBe(offset);
		}
	});

	it("Heading down, the view moves just far enough to keep the margin below the cursor", () => {
		const row = 20;
		const offset = cameraOffset({ ...axis, offset: 0, cursor: row * cellSize });

		expect(offset + (row + 1) * cellSize).toBe(axis.viewSize - CAMERA_MARGIN_TILES * cellSize);
	});

	it("Heading up, the view moves just far enough to keep the margin above the cursor", () => {
		const row = 10;
		const offset = cameraOffset({ ...axis, offset: -12 * cellSize, cursor: row * cellSize });

		expect(offset + row * cellSize).toBe(CAMERA_MARGIN_TILES * cellSize);
	});

	it("Never shows a band beyond the map's own edges", () => {
		expect(cameraOffset({ ...axis, offset: -7 * cellSize, cursor: 0 })).toBe(0);
		expect(cameraOffset({ ...axis, offset: 0, cursor: 30 * cellSize })).toBe(axis.viewSize - axis.mapSize);
	});

	it("A battle opens with the cursor in the middle of the view, as far as the map's edges allow", () => {
		const row = 15;
		const offset = cameraCentred({ ...axis, cursor: row * cellSize });

		expect(offset + row * cellSize + cellSize / 2).toBe(axis.viewSize / 2);
		expect(cameraCentred({ ...axis, cursor: 0 })).toBe(0);
		expect(cameraCentred({ ...axis, cursor: 30 * cellSize })).toBe(axis.viewSize - axis.mapSize);
	});

	it("A battle opens with its field in the middle, wherever on it the commander stands", () => {
		// The duel's park, rows 12 to 18, centre 15.5 of a view 15 rows high: the map starts 8 rows above it.
		for (const row of [12, 13, 18]) {
			expect(cameraOpening({ ...axis, cursor: row * cellSize, fieldStart: 12 * cellSize, fieldSize: 7 * cellSize })).toBe(-8 * cellSize);
		}
	});

	it("A field larger than the view opens on the commander", () => {
		const cursor = 15 * cellSize;

		expect(cameraOpening({ ...axis, cursor, fieldStart: 7 * cellSize, fieldSize: 17 * cellSize })).toBe(cameraCentred({ ...axis, cursor }));
	});

	it("A commander at the very edge of a field that fills the view keeps the margin", () => {
		// Rows 8 to 22 fill the view at -8; row 22 needs two more rows below it.
		expect(cameraOpening({ ...axis, cursor: 22 * cellSize, fieldStart: 8 * cellSize, fieldSize: 15 * cellSize })).toBe(-10 * cellSize);
	});

	it("The field is the rectangle around the tiles in play, or the whole map", () => {
		const grid = GridComponent.of(parseTileMap(new Array(6).fill(".".repeat(8))), cellSize);
		const areas = [
			{ column: 3, row: 1, columns: 2, rows: 1 },
			{ column: 2, row: 2, columns: 4, rows: 2 }
		];

		expect(GridComponent.fieldBounds(grid)).toStrictEqual({ column: 0, row: 0, columns: 8, rows: 6 });
		expect(GridComponent.fieldBounds(GridComponent.confinedTo(grid, areas))).toStrictEqual({ column: 2, row: 1, columns: 4, rows: 3 });
	});

	it("The view glides to where it is going, in whole pixels, and lands", () => {
		const first = cameraGlide(0, -480, 16);

		expect(first).toBeLessThan(0);
		expect(first).toBeGreaterThan(-480);
		expect(Number.isInteger(first)).toBe(true);
		expect(cameraGlide(first, -480, 16)).toBeLessThan(first);
		expect(cameraGlide(-479, -480, 16)).toBe(-480);
		expect(cameraGlide(-200, -200, 16)).toBe(-200);

		let offset = 0;
		for (let frame = 0; frame < 60; frame++) {
			offset = cameraGlide(offset, -480, 16);
		}
		expect(offset).toBe(-480);
	});

	describe("The corner plates", () => {
		it("Stay on the left unless the cursor is under them", () => {
			expect(hudOnRight({ x: 600, y: 300 }, cellSize)).toBe(false);
			expect(hudOnRight({ x: 48, y: 400 }, cellSize)).toBe(false);
			expect(hudOnRight({ x: 600, y: 48 }, cellSize)).toBe(false);
			expect(hudOnRight({ x: 48, y: 48 }, cellSize)).toBe(true);
		});

		it("Line up on the side they are on", () => {
			expect(hudPlateX(1280, 200, false)).toBe(TileInfoHud.inset);
			expect(hudPlateX(1280, 200, true)).toBe(1280 - TileInfoHud.inset - 200);
		});
	});
});
