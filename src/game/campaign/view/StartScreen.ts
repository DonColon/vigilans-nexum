import { Color } from "@/core/graphics/color/Color";
import { CompositeOperation } from "@/core/graphics/rendering/CompositeOperation";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Dimension } from "@/core/math/geometry/Dimension";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { TitleTheme } from "@/game/campaign/view/TitleScreen";
import { UITheme } from "@/game/ui/view/UITheme";

/**
 * The start screen's look: the game's emblem in the night sky, and one line
 * under it. The emblem tells how far the title is fetched - it fills with gold
 * from its foot up - and once it is full its light comes up, sparks rise and
 * the line asks for a press. The emblem is the only picture here, because it
 * is fetched before the first frame; the sky is painted.
 */

/** Asset id of the emblem's sheet, drawn by `tools/art-generator/title/export_start.py`. */
export const START_EMBLEM_ASSET = "start-emblem";

/** i18n key of how far the fetching is, with the percentage. */
export const LOADING_KEY = "loading.progress";

/** i18n key of the line for a bundle that could not be fetched. */
export const LOADING_FAILED_KEY = "loading.failed";

/** i18n keys of the request to press: for a mouse and for a finger. */
export const START_CLICK_KEY = "start.click";
export const START_TAP_KEY = "start.tap";

/** Milliseconds the request takes to dim and come back. */
export const START_PULSE = 2400;

/** Milliseconds the light and the sparks take to come up once the emblem is full. */
export const START_KINDLE = 900;

/** The emblem's sheet: square cells side by side, and where the emblem itself begins and ends in each. */
export const EMBLEM_CELL = 256;
export const EMBLEM_TOP = 60;
export const EMBLEM_SIZE = 136;

const EmblemCell = { LIGHT: 0, UNLIT: 1, GOLD: 2 } as const;

/** The picture is this many pixels wide, as the title's is, and enlarged to the screen. */
const PICTURE_WIDTH = 640;

export const StartTheme = {
	/** The sky from its height, which is the title's ground, down to the horizon. */
	skyHigh: TitleTheme.background,
	skyLow: Color.hex("#2b3670"),
	star: Color.hex("#c9d2f5"),
	stars: 90,
	spark: Color.hex("#f2cf7a"),
	sparks: 46,
	/** Milliseconds the slowest spark takes to rise, and how far it gets as a share of the screen. */
	sparkTime: 9000,
	sparkWay: 0.6,
	/** Milliseconds from one shooting star to the next, how long the first is waited for, and how long one is seen. */
	shootingEvery: 4600,
	shootingFirst: 1500,
	shootingTime: 750,
	/** How far it flies and how long its tail is, in pixels of the picture. */
	shootingWay: 190,
	shootingTail: 42,
	font: UITheme.name,
	prompt: UITheme.panelEdge,
	loading: UITheme.menuItem,
	/** Centre lines of the emblem and of the line under it, as shares of the screen's height. */
	emblemY: 0.42,
	lineY: 0.78,
	/** How bright the light is before anything is fetched, and with everything there but not yet kindled. */
	lightLow: 0.2,
	lightFull: 0.6,
	/** What is left of the request where it is dimmest. */
	pulseLow: 0.45
} as const;

/** What the picture shows at one moment. */
export interface StartPicture {
	/** Milliseconds the screen has been up. */
	clock: number;
	/** How much of the title is fetched, 0 to 100. */
	progress: number;
	/** Milliseconds since everything was there. */
	elapsed: number;
}

/** How solid the request stands at `now` milliseconds: full, down to `pulseLow`, and back. */
export function startPromptAlpha(now: number): number {
	const wave = 0.5 + 0.5 * Math.cos((2 * Math.PI * now) / START_PULSE);

	return StartTheme.pulseLow + (1 - StartTheme.pulseLow) * wave;
}

/** How many rows of the emblem are gold at `progress` percent, counted from its foot. */
export function emblemRows(progress: number): number {
	return Math.round((EMBLEM_SIZE * Math.min(100, Math.max(0, progress))) / 100);
}

/** How far the emblem is kindled, 0 to 1. */
function kindled(elapsed: number): number {
	return Math.min(1, elapsed / START_KINDLE);
}

/** How bright the light behind the emblem is: with the gold at first, then up to full. It breathes all the while, so that a slow line does not look like a standstill. */
export function emblemLight({ clock, progress, elapsed }: StartPicture): number {
	const { lightLow, lightFull } = StartTheme;

	if (progress < 100) {
		return (lightLow + ((lightFull - lightLow) * Math.max(0, progress)) / 100) * startPromptAlpha(clock);
	}

	return lightFull + (1 - lightFull) * kindled(elapsed) * startPromptAlpha(elapsed);
}

/** A number from 0 up to 1 that looks like chance and is the same each time. */
function scattered(index: number, salt: number): number {
	const value = Math.sin(index * 127.1 + salt * 311.7) * 43758.5453;

	return value - Math.floor(value);
}

/** The shooting star in the sky at `clock` milliseconds: which one it is and how far along, 0 to 1. Null while there is none. */
export function shootingStar(clock: number): { index: number; way: number } | null {
	const since = clock - StartTheme.shootingFirst;
	const index = Math.floor(since / StartTheme.shootingEvery);
	const way = (since - index * StartTheme.shootingEvery) / StartTheme.shootingTime;

	return since < 0 || way >= 1 ? null : { index, way };
}

/** Draws the sky, the emblem and the sparks. Without the emblem's sheet there is only the sky. */
export function drawStartPicture(graphics: Graphics, sheet: CanvasImageSource | null, viewport: Dimension, picture: StartPicture): void {
	const scale = viewport.width / PICTURE_WIDTH;

	drawSky(graphics, viewport, scale, picture.clock);

	if (sheet !== null) {
		drawEmblem(graphics, sheet, viewport, scale, picture);
	}

	drawSparks(graphics, viewport, scale, picture);
	graphics.alpha(1);
}

function drawSky(graphics: Graphics, viewport: Dimension, scale: number, clock: number): void {
	const sky = graphics.createLinearGradient(0, 0, 0, viewport.height);

	sky.addColorStop(0, StartTheme.skyHigh.asHEX());
	sky.addColorStop(1, StartTheme.skyLow.asHEX());
	graphics
		.alpha(1)
		.fillGradient(sky)
		.fillRectangle(new Rectangle(0, 0, viewport.width, viewport.height));
	graphics.fillColor(StartTheme.star);

	for (let index = 0; index < StartTheme.stars; index++) {
		const x = Math.floor((scattered(index, 1) * viewport.width) / scale) * scale;
		// Denser towards the top, where the sky is darkest.
		const y = Math.floor((scattered(index, 2) ** 1.5 * viewport.height) / scale) * scale;
		const twinkle = 0.5 + 0.5 * Math.sin((2 * Math.PI * clock) / (2500 + 4000 * scattered(index, 3)) + index);

		graphics.alpha(0.12 + 0.6 * scattered(index, 4) * twinkle);
		graphics.fillRectangle(new Rectangle(x, y, scale, scale));
	}

	drawShootingStar(graphics, viewport, scale, clock);
}

/** A star that falls through the upper sky now and then, its tail going out behind it. */
function drawShootingStar(graphics: Graphics, viewport: Dimension, scale: number, clock: number): void {
	const star = shootingStar(clock);

	if (star === null) {
		return;
	}

	// Left and right of the middle in turn, falling away from the emblem.
	const side = star.index % 2 === 0 ? 1 : -1;
	const startX = viewport.width / scale / 2 + side * (70 + 90 * scattered(star.index, 10));
	const startY = 12 + 50 * scattered(star.index, 11);
	const head = star.way * StartTheme.shootingWay;
	const strength = Math.sin(star.way * Math.PI);

	for (let step = 0; step < Math.min(StartTheme.shootingTail, head); step++) {
		const at = head - step;

		graphics.alpha(strength * (1 - step / StartTheme.shootingTail));
		graphics.fillRectangle(new Rectangle(Math.round(startX + side * at) * scale, Math.round(startY + at * 0.45) * scale, scale, scale));
	}
}

function drawEmblem(graphics: Graphics, sheet: CanvasImageSource, viewport: Dimension, scale: number, picture: StartPicture): void {
	const left = Math.round((viewport.width - EMBLEM_CELL * scale) / 2);
	const top = Math.round(viewport.height * StartTheme.emblemY - (EMBLEM_CELL * scale) / 2);
	/** Rows `from` up to `to` of a cell, in their place. */
	const draw = (cell: number, from: number, to: number) =>
		graphics.drawImage(sheet, cell * EMBLEM_CELL, from, EMBLEM_CELL, to - from, left, top + from * scale, EMBLEM_CELL * scale, (to - from) * scale);

	const foot = EMBLEM_TOP + EMBLEM_SIZE;
	const rows = emblemRows(picture.progress);

	graphics.imageSmoothing();
	graphics.alpha(emblemLight(picture));
	// Added to the sky, as light is: laid over it, the gold would turn the blue grey.
	graphics.compositeOperation(CompositeOperation.LIGHTER);
	draw(EmblemCell.LIGHT, 0, EMBLEM_CELL);
	graphics.compositeOperation(CompositeOperation.SOURCE_OVER).alpha(1);

	if (rows < EMBLEM_SIZE) {
		draw(EmblemCell.UNLIT, EMBLEM_TOP, foot - rows);
	}

	if (rows > 0) {
		draw(EmblemCell.GOLD, foot - rows, foot);
	}
}

/** Sparks that rise around the emblem, swaying, and go out on the way. */
function drawSparks(graphics: Graphics, viewport: Dimension, scale: number, { clock, progress, elapsed }: StartPicture): void {
	const strength = progress < 100 ? 0 : kindled(elapsed);

	if (strength === 0) {
		return;
	}

	graphics.fillColor(StartTheme.spark);

	for (let index = 0; index < StartTheme.sparks; index++) {
		const time = StartTheme.sparkTime * (0.55 + 0.45 * scattered(index, 5));
		const way = (clock / time + scattered(index, 6)) % 1;
		const sway = Math.sin(way * 2 * Math.PI + index) * 0.012;
		const x = (0.5 + (scattered(index, 7) - 0.5) * 0.5 + sway) * viewport.width;
		const y = (0.5 + StartTheme.emblemY / 2 - way * StartTheme.sparkWay + scattered(index, 8) * 0.1) * viewport.height;
		const size = scattered(index, 9) > 0.7 ? 2 * scale : scale;

		graphics.alpha(strength * 0.85 * Math.sin(way * Math.PI));
		graphics.fillRectangle(new Rectangle(Math.floor(x / scale) * scale, Math.floor(y / scale) * scale, size, size));
	}
}
