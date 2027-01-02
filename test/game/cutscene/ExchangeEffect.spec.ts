import { expect, suite, test, vi } from "vitest";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { drawExchange, drawGlow, exchangeLook, ExchangeTheme, threadPoint } from "@/game/cutscene/view/ExchangeEffect";
import { PoseRow } from "@/game/units/view/UnitPose";

/** How the exchange looks from its beginning to its end. */
suite("Exchange Effect Test Suite", () => {
	const tiles = [
		{ column: 4, row: 4 },
		{ column: 8, row: 4 }
	];

	const painted = () => {
		const graphics = new Graphics(document.createElement("canvas").getContext("2d") as CanvasRenderingContext2D);

		return { graphics, sparks: vi.spyOn(graphics, "fillRectangle").mockReturnValue(graphics), figure: vi.spyOn(graphics, "drawImage").mockImplementation((() => undefined) as never) };
	};

	test("A figure fills with light, is gone, and comes out of the light on the other tile", () => {
		expect(exchangeLook(0)).toStrictEqual({ solid: true, glow: 0, width: 1, arrived: false });
		expect(exchangeLook(ExchangeTheme.lit)).toMatchObject({ solid: false, glow: 1, width: 1 });
		expect(exchangeLook(ExchangeTheme.gone)).toMatchObject({ solid: false, width: 0 });
		expect(exchangeLook(ExchangeTheme.back)).toMatchObject({ arrived: true, glow: 1, width: 0 });
		expect(exchangeLook(1)).toStrictEqual({ solid: true, glow: 0, width: 1, arrived: true });
	});

	test("The threads run from tile to tile and wind round each other on opposite sides", () => {
		const back = [...tiles].reverse();

		expect(threadPoint(tiles, 0)).toMatchObject({ column: 4, row: 4 });
		expect(threadPoint(tiles, 1).column).toBeCloseTo(8);
		expect(threadPoint(tiles, 0.2).row - 4).toBeCloseTo(-(threadPoint(back, 0.2).row - 4));
		expect(threadPoint(tiles, 0.2).row).not.toBeCloseTo(4);
		expect(threadPoint([tiles[0], tiles[0]], 0.5)).toMatchObject({ column: 4 });
	});

	test("Sparks are drawn while there is light, and none once it is over", () => {
		for (const progress of [0.1, 0.5, 0.9]) {
			const { graphics, sparks } = painted();
			drawExchange(graphics, tiles, progress, { x: 0, y: 0 }, 48);
			expect(sparks, `${progress}`).toHaveBeenCalled();
		}

		const { graphics, sparks } = painted();
		drawExchange(graphics, tiles, 1, { x: 0, y: 0 }, 48);
		expect(sparks).not.toHaveBeenCalled();
	});

	test("The light on a figure is as narrow as the figure, and not drawn when there is none", () => {
		const sprite = { frame: 48, flash: document.createElement("canvas") } as never;
		const place = { left: 10, top: 20, scale: 2 };
		const { graphics, figure } = painted();

		drawGlow(graphics, sprite, { row: PoseRow.IDLE, step: 0 }, place, { solid: false, glow: 1, width: 0.5, arrived: false });
		expect(figure).toHaveBeenCalledExactlyOnceWith(expect.anything(), 0, 0, 48, 48, 34, 20, 48, 96);

		drawGlow(graphics, sprite, { row: PoseRow.IDLE, step: 0 }, place, { solid: true, glow: 0, width: 1, arrived: true });
		drawGlow(graphics, sprite, { row: PoseRow.IDLE, step: 0 }, place, { solid: false, glow: 1, width: 0, arrived: true });
		expect(figure).toHaveBeenCalledOnce();
	});
});
