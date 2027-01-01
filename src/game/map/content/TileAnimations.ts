import { GameError } from "@/core/GameError";

/**
 * How the tiles of a tileset move, as `tools/art-generator/tileset` writes it to
 * `src/assets/data/tilesets/<tileset>.animations.json`. It belongs to the
 * tileset, not to a map: a map names the first picture of a tile, and wherever
 * that stands, it moves.
 */
export interface TileAnimationsDocument {
	format: "vigilans-tile-animations";
	version: 1;
	groups: TileAnimationGroup[];
}

/** Tiles that move at the same pace. */
export interface TileAnimationGroup {
	/** Milliseconds each picture is shown. */
	duration: number;
	/** True for tiles that stand alone, like a fire: each starts at a picture of its own. Water has to move as one. */
	scatter: boolean;
	/** The pictures of each tile as frame indices, in order; the first is the one maps name. */
	tiles: number[][];
}

interface TileAnimation {
	duration: number;
	scatter: boolean;
	frames: readonly number[];
}

/** The animations of a tileset by the frame maps name. */
export type TileAnimations = ReadonlyMap<number, TileAnimation>;

/** Asset id of a tileset's animations. A tileset without any has no such asset. */
export function tileAnimationsAsset(tileset: string): string {
	return `animations-${tileset}`;
}

/** Checks a tileset's animations. Throws a `GameError` naming what is wrong. */
export function parseTileAnimations(document: TileAnimationsDocument): TileAnimations {
	if (document.format !== "vigilans-tile-animations") {
		throw new GameError(`Tile animations have format "${document.format}", expected "vigilans-tile-animations"`);
	}

	if (document.version !== 1) {
		throw new GameError(`Tile animations have version ${document.version}, this build reads version 1`);
	}

	if (!Array.isArray(document.groups)) {
		throw new GameError("Tile animations are missing their groups");
	}

	const animations = new Map<number, TileAnimation>();

	for (const { duration, scatter, tiles } of document.groups) {
		if (!Number.isFinite(duration) || duration <= 0) {
			throw new GameError(`Tile animation needs a duration above zero, got ${duration}`);
		}

		if (typeof scatter !== "boolean" || !Array.isArray(tiles)) {
			throw new GameError("Tile animation group needs a scatter flag and a list of tiles");
		}

		for (const frames of tiles) {
			if (!Array.isArray(frames) || frames.length === 0 || frames.some((frame) => !Number.isInteger(frame) || frame < 0)) {
				throw new GameError(`Tile animation has an invalid list of frames: ${frames}`);
			}

			if (animations.has(frames[0])) {
				throw new GameError(`Tile ${frames[0]} is animated twice`);
			}

			animations.set(frames[0], { duration, scatter, frames });
		}
	}

	return animations;
}

/** The picture a tile shows at `time` ms: its own when it does not move. */
export function animatedFrame(animations: TileAnimations, frame: number, column: number, row: number, time: number): number {
	const animation = animations.get(frame);

	if (animation === undefined) {
		return frame;
	}

	const { duration, scatter, frames } = animation;
	// Uneven over the map, so neighbours differ and no row or diagonal burns alike.
	const start = scatter ? column * 7 + row * 5 + column * row : 0;

	return frames[(Math.floor(time / duration) + start) % frames.length];
}
