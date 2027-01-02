import { clamp01 } from "@/core/math/utils/Clamp";
import { GridPositionData } from "@/game/map/components/GridPositionComponent";
import { Facing, facingTowards } from "@/game/units/content/Facing";
import { SPRITE_STEPS } from "@/game/units/content/SpriteLayers";

/**
 * Which picture of its figure a unit shows. The generator draws the first four
 * rows; the two that look right are their mirror images, added when the figure
 * is put together.
 */
export const PoseRow = {
	IDLE: 0,
	WALK_DOWN: 1,
	WALK_LEFT: 2,
	WALK_UP: 3,
	WALK_RIGHT: 4,
	IDLE_RIGHT: 5
} as const;

export const POSE_ROWS = 6;

/** The rows that are drawn mirrored, and what they mirror. */
export const MIRRORED_ROWS: readonly (readonly [number, number])[] = [
	[PoseRow.WALK_RIGHT, PoseRow.WALK_LEFT],
	[PoseRow.IDLE_RIGHT, PoseRow.IDLE]
];

export interface UnitPose {
	row: number;
	step: number;
}

/** Milliseconds a standing figure holds each of its four pictures. */
export const IDLE_STEP_MS = 190;

/** Pictures a walking figure goes through per tile: half a stride. */
const WALK_STEPS_PER_TILE = 2;

const WALKING: Record<Facing, number> = {
	[Facing.DOWN]: PoseRow.WALK_DOWN,
	[Facing.LEFT]: PoseRow.WALK_LEFT,
	[Facing.UP]: PoseRow.WALK_UP,
	[Facing.RIGHT]: PoseRow.WALK_RIGHT
};

/** Sideways a fighter stands as it does at rest; there is no such picture for up and down, so it is caught mid-step. */
const FIGHTING: Record<Facing, number> = { ...WALKING, [Facing.LEFT]: PoseRow.IDLE, [Facing.RIGHT]: PoseRow.IDLE_RIGHT };

/** A unit on its tile, breathing - or holding still once it has acted. */
export function standingPose(time: number, spent: boolean): UnitPose {
	return { row: PoseRow.IDLE, step: spent ? 0 : Math.floor(time / IDLE_STEP_MS) % SPRITE_STEPS };
}

/** A unit `progress` (0..1) of the way along its path, looking where it is going. */
export function walkingPose(path: readonly GridPositionData[], progress: number): UnitPose {
	if (path.length < 2) {
		return { row: PoseRow.WALK_DOWN, step: 0 };
	}

	const walked = clamp01(progress) * (path.length - 1);
	const tile = Math.min(path.length - 2, Math.floor(walked));

	return { row: WALKING[facingTowards(path[tile], path[tile + 1])], step: Math.floor(walked * WALK_STEPS_PER_TILE) % SPRITE_STEPS };
}

/** A figure standing and looking somewhere: it breathes sideways, and holds still towards or away from us. */
export function facingPose(facing: Facing, time: number): UnitPose {
	const sideways = facing === Facing.LEFT || facing === Facing.RIGHT;

	return { row: FIGHTING[facing], step: sideways ? standingPose(time, false).step : 0 };
}

/** A unit in a fight, looking at its opponent. */
export function fightingPose(facing: Facing): UnitPose {
	return { row: FIGHTING[facing], step: 0 };
}
