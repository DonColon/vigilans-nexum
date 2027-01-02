/*
 * Where a map bigger than the screen sits - the camera Fire Emblem has: the
 * cursor roams the screen freely, the view only moves once it nears an edge,
 * and it glides there rather than jumping. Pure: one axis at a time, in pixels,
 * so the camera system and a spec ask the same way.
 */

/** Tiles kept between the cursor and the edge of the screen, so the player sees what it is heading for. */
export const CAMERA_MARGIN_TILES = 2;

/** Milliseconds the view takes to cover most of the way to where it is going. */
export const CAMERA_GLIDE_MS = 70;

/** The same for a view that is led over the map rather than following the cursor. */
export const CAMERA_PAN_MS = 420;

/** One axis of the map and the screen, in pixels. */
export interface CameraAxis {
	/** Where the map's edge is on screen now. */
	offset: number;
	/** Where the cursor's tile starts inside the map. */
	cursor: number;
	/** Edge length of a tile. */
	cellSize: number;
	/** The map's size along this axis. */
	mapSize: number;
	/** The screen's size along this axis. */
	viewSize: number;
}

/** An offset kept from showing a band beyond the map's edges, or centred when the whole map fits. */
function clamped(offset: number, mapSize: number, viewSize: number): number {
	if (mapSize <= viewSize) {
		return Math.round((viewSize - mapSize) / 2);
	}

	return Math.min(0, Math.max(viewSize - mapSize, offset));
}

/**
 * Where the map goes for the cursor to stay in view: only as far as it takes to
 * keep the cursor [[CAMERA_MARGIN_TILES]] from the edge, so inside the margins
 * the view holds still.
 */
export function cameraOffset({ offset, cursor, cellSize, mapSize, viewSize }: CameraAxis): number {
	const margin = CAMERA_MARGIN_TILES * cellSize;
	const lowest = margin - cursor;
	const highest = viewSize - margin - cellSize - cursor;

	return clamped(Math.max(lowest, Math.min(highest, offset)), mapSize, viewSize);
}

/** Pixels the view is thrown to the side by while the ground trembles, and the milliseconds over which that dies away at the end. */
const SHAKE_PIXELS = 7;
const SHAKE_FADE_MS = 400;

/**
 * How far the view is off its place with so many milliseconds of trembling
 * left. Only sideways: a stage at the upper or lower edge of its map would
 * otherwise show what is behind it, and every map is wider than the screen.
 */
export function cameraShake(left: number): number {
	return left <= 0 ? 0 : Math.round(Math.sin(left / 14) * SHAKE_PIXELS * Math.min(1, left / SHAKE_FADE_MS));
}

/** The view with the cursor in its middle. */
export function cameraCentred({ cursor, cellSize, mapSize, viewSize }: Omit<CameraAxis, "offset">): number {
	return clamped(Math.round((viewSize - cellSize) / 2 - cursor), mapSize, viewSize);
}

/**
 * The view a battle opens with: the field it is fought on in the middle, given
 * by where it starts and how long it is, or the commander under the cursor when
 * the field is larger than the screen. Either way the cursor keeps its margin,
 * so the view does not start to glide on the next frame.
 */
export function cameraOpening({ fieldStart, fieldSize, ...axis }: Omit<CameraAxis, "offset"> & { fieldStart: number; fieldSize: number }): number {
	const { mapSize, viewSize } = axis;
	const offset = fieldSize <= viewSize ? clamped(Math.round((viewSize - fieldSize) / 2 - fieldStart), mapSize, viewSize) : cameraCentred(axis);

	return cameraOffset({ ...axis, offset });
}

/** The next frame of a glide from `from` to `to`: whole pixels, so the art stays crisp, and landing rather than creeping. */
export function cameraGlide(from: number, to: number, elapsed: number, glide = CAMERA_GLIDE_MS): number {
	const distance = Math.abs(to - from);
	const step = Math.ceil(distance * (1 - Math.exp(-elapsed / glide)));

	return from + Math.sign(to - from) * Math.min(distance, step);
}
