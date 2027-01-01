import { GameError } from "@/core/GameError";

/** The stages of the title picture the game ships, in the order the story reaches them. */
export const TITLE_STAGES = [1, 2] as const;

/** Asset id of a stage's list of parts. */
export function titleSceneAsset(stage: number): string {
	return `title-scene-${stage}`;
}

/** Asset id of the sheet that holds a stage's parts. */
export function titleSheetAsset(stage: number): string {
	return `title-sheet-${stage}`;
}

/**
 * One part of the title picture: where its cells lie on the sheet, where it
 * stands, and how it moves. Places and sizes are pixels of the picture, times
 * are milliseconds.
 */
export interface TitlePart {
	name: string;
	/** Top-left corner in the picture. */
	at: [number, number];
	size: [number, number];
	/** Top-left corners of its cells on the sheet. */
	cells: [number, number][];
	/** The cells in the order they are shown, over and over; the first one only when left out. */
	play?: number[];
	/** How long each of them is shown. */
	pace?: number;
	/** How far into its own movement the part starts, so that equal parts do not move as one. */
	offset?: number;
	/** Pixels a second it moves sideways, and the two ends between which it comes round again. */
	drift?: [number, number, number];
	/** Pixels it sinks, and the time it takes to go down and up again. */
	bob?: [number, number];
	/** The time it takes to fade and come back, and the share of its light that is left in between. */
	pulse?: [number, number];
	/** When it appears; from the start when left out. */
	since?: number;
	/** How long it takes to appear. */
	fade?: number;
}

/**
 * A stage of the title picture, as tools/art-generator/title/export_title.py
 * writes it: the scene and the logo over it, each as parts from back to front.
 */
export interface TitleSceneDocument {
	format: "vigilans-title";
	version: 1;
	stage: number;
	size: [number, number];
	sheet: [number, number];
	scene: TitlePart[];
	logo: TitlePart[];
}

/** Checks a parsed title picture's shape. Throws a `GameError` naming what is wrong. */
export function parseTitleScene(document: unknown): TitleSceneDocument {
	if (typeof document !== "object" || document === null) {
		throw new GameError("Title picture is not an object");
	}

	const picture = document as TitleSceneDocument;

	if (picture.format !== "vigilans-title") {
		throw new GameError(`Title picture has format "${picture.format}", expected "vigilans-title"`);
	}

	if (picture.version !== 1) {
		throw new GameError(`Title picture has version ${picture.version}, this build reads version 1`);
	}

	if (!isPair(picture.size) || !isPair(picture.sheet)) {
		throw new GameError("Title picture needs its size and the size of its sheet");
	}

	for (const part of [picture.scene, picture.logo].flatMap((parts) => parseParts(parts))) {
		const cells = part.cells.length;

		if (cells === 0 || (part.play ?? [0]).some((cell) => cell < 0 || cell >= cells) || part.play?.length === 0) {
			throw new GameError(`Title picture's part "${part.name}" plays a cell it does not have`);
		}
	}

	return picture;
}

function parseParts(parts: unknown): TitlePart[] {
	if (!Array.isArray(parts)) {
		throw new GameError("Title picture needs a scene and a logo, each a list of parts");
	}

	for (const part of parts as TitlePart[]) {
		if (!isPair(part.at) || !isPair(part.size) || !Array.isArray(part.cells) || !part.cells.every(isPair)) {
			throw new GameError(`Title picture's part "${part.name}" needs a place, a size and cells`);
		}
	}

	return parts as TitlePart[];
}

function isPair(value: unknown): value is [number, number] {
	return Array.isArray(value) && value.length === 2 && value.every((entry) => typeof entry === "number");
}
