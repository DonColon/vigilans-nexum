import { GridPositionData } from "@/game/map/components/GridPositionComponent";

/** The way a figure on the map looks. */
export type Facing = (typeof Facing)[keyof typeof Facing];

export const Facing = {
	DOWN: "down",
	LEFT: "left",
	UP: "up",
	RIGHT: "right"
} as const;

/** The way from one tile to another; sideways wins on an exact diagonal, and a tile looks down at itself. */
export function facingTowards(from: GridPositionData, to: GridPositionData): Facing {
	const across = to.column - from.column;
	const down = to.row - from.row;

	if (across !== 0 && Math.abs(across) >= Math.abs(down)) {
		return across < 0 ? Facing.LEFT : Facing.RIGHT;
	}

	return down < 0 ? Facing.UP : Facing.DOWN;
}
