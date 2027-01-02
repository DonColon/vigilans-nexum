import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { clamp01 } from "@/core/math/utils/Clamp";
import { GridPositionData } from "@/game/map/components/GridPositionComponent";
import { UnitPose } from "@/game/units/view/UnitPose";
import { UnitSprite } from "@/game/units/view/UnitSprite";

/**
 * How two figures trade places: each fills with light, draws together into a
 * thread, and the two threads wind round each other to the other's tile, where
 * the figures come out of them again. Nothing but the two is lit.
 */
export const ExchangeTheme = {
	light: Color.hex("#ffe9a8"),
	core: Color.hex("#ffffff"),
	/** Parts of the whole at which the figure is all light, is gone, and is back. */
	lit: 0.28,
	gone: 0.38,
	back: 0.68,
	whole: 0.78,
	/** How far the threads swing out from the straight line, in tiles, and how often they cross. */
	swing: 0.55,
	windings: 3,
	/** Sparks a thread trails, and how far apart they follow, as parts of the way. */
	trail: 26,
	trailStep: 0.022,
	/** Sparks that rise round a figure while it is lit. */
	motes: 9
} as const;

/** What is to be seen of a figure at a moment of the exchange. */
export interface ExchangeLook {
	/** The figure itself is there, under the light. */
	solid: boolean;
	/** How much light lies on it, 0 to 1. */
	glow: number;
	/** How wide it is drawn: it narrows to a thread and widens out of it. */
	width: number;
	/** It stands on the other's tile by now. */
	arrived: boolean;
}

export function exchangeLook(progress: number): ExchangeLook {
	const { lit, gone, back, whole } = ExchangeTheme;
	const arrived = progress >= (gone + back) / 2;
	const glow = arrived ? 1 - clamp01((progress - whole) / (1 - whole)) : clamp01(progress / lit);
	const width = arrived ? clamp01((progress - back) / (whole - back)) : 1 - clamp01((progress - lit) / (gone - lit));

	return { solid: progress < lit || progress >= whole, glow, width, arrived };
}

/** Where a thread's light is, in tiles, so far along its way. Both threads swing to their own left, so they wind round each other. */
export function threadPoint([from, to]: readonly GridPositionData[], way: number): { column: number; row: number } {
	const across = { column: to.column - from.column, row: to.row - from.row };
	const length = Math.hypot(across.column, across.row) || 1;
	const swing = Math.sin(way * Math.PI * ExchangeTheme.windings) * Math.sin(way * Math.PI) * ExchangeTheme.swing;

	return {
		column: from.column + across.column * way - (across.row / length) * swing,
		row: from.row + across.row * way + (across.column / length) * swing
	};
}

/** The light on a figure, as narrow as it is by now. */
export function drawGlow(graphics: Graphics, sprite: UnitSprite, pose: UnitPose, { left, top, scale }: { left: number; top: number; scale: number }, { glow, width }: ExchangeLook): void {
	const size = sprite.frame * scale;
	const drawn = Math.round(size * width);

	if (glow <= 0 || drawn <= 0) {
		return;
	}

	graphics.imageSmoothing();
	graphics.alpha(glow);
	graphics.drawImage(sprite.flash, pose.step * sprite.frame, pose.row * sprite.frame, sprite.frame, sprite.frame, left + Math.round((size - drawn) / 2), top, drawn, size);
	graphics.alpha(1);
}

/** One thread from a tile to the other, and the sparks that rise round the figure at both ends. */
export function drawExchange(graphics: Graphics, tiles: readonly GridPositionData[], progress: number, origin: { x: number; y: number }, cellSize: number): void {
	const { lit, back, light, core, trail, trailStep } = ExchangeTheme;
	const way = (progress - lit) / (back - lit);
	const spark = ({ column, row }: { column: number; row: number }, size: number, color: Color, alpha: number) => {
		const x = Math.round(origin.x + (column + 0.5) * cellSize - size / 2);
		const y = Math.round(origin.y + (row + 0.35) * cellSize - size / 2);

		graphics
			.alpha(alpha)
			.fillColor(color)
			.fillRectangle(new Rectangle(x, y, size, size));
	};

	for (let index = trail; index >= 0; index--) {
		const at = way - index * trailStep;

		if (at >= 0 && at <= 1) {
			const left = 1 - index / (trail + 1);

			spark(threadPoint(tiles, at), Math.round(3 + 7 * left), light, 0.25 + 0.55 * left);
			spark(threadPoint(tiles, at), Math.round(1 + 4 * left), core, left);
		}
	}

	const { arrived, glow } = exchangeLook(progress);
	const stand = tiles[arrived ? 1 : 0];

	for (let index = 0; index < ExchangeTheme.motes && glow > 0; index++) {
		const turn = (index / ExchangeTheme.motes) * Math.PI * 2;
		const rise = (progress * 3 + index * 0.37) % 1;

		spark({ column: stand.column + Math.cos(turn) * 0.42, row: stand.row + 0.45 - rise * 1.1 + Math.sin(turn) * 0.12 }, 3, light, glow * (1 - rise));
	}

	graphics.alpha(1);
}
