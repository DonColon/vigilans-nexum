import { AssetStorage } from "@/core/assets/AssetStorage";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { UnitData, UnitFaction } from "@/game/units/components/UnitComponent";
import { WeaponType } from "@/game/units/content/UnitCatalog";
import {
	bodyOf,
	drain,
	FIGURE_FOOT,
	FIGURE_FRAME,
	isFigure,
	recolour,
	SPRITE_ROWS,
	SPRITE_STEPS,
	SpriteAssets,
	spriteColors,
	SpriteLayers,
	SpritePart,
	spriteParts
} from "@/game/units/content/SpriteLayers";
import { MIRRORED_ROWS, POSE_ROWS, PoseRow, UnitPose } from "@/game/units/view/UnitPose";
import { UnitTheme } from "@/game/units/view/UnitTheme";

/** A unit's figure, put together once: every pose in a grid of [[SPRITE_STEPS]] by [[POSE_ROWS]] frames. */
export interface UnitSprite {
	/** Edge length of a frame in pixels. */
	frame: number;
	/** The pixel of a frame that stands on the ground. */
	foot: readonly [number, number];
	/** The figure in its colours, with its shadow. */
	figure: HTMLCanvasElement;
	/** The same drained of colour, for a unit that has acted. */
	spent: HTMLCanvasElement;
	/** Its outline filled white, for the flash of a hit. */
	flash: HTMLCanvasElement;
	/** Head and shoulders cut to a circle, by the circle's radius - see [[spritePortrait]]. */
	portraits: Map<number, HTMLCanvasElement>;
	/** Tipped over, once somebody has seen it so - see [[drawLying]]. */
	lying: HTMLCanvasElement | null;
}

/** The palette of each side, by the name it has in the layers' description. */
const TEAM: Record<UnitFaction, string> = {
	[UnitFaction.PLAYER]: "blue",
	[UnitFaction.ENEMY]: "red",
	[UnitFaction.NEUTRAL]: "green"
};

/** Pixels from the ground to the middle of the head. */
const HEAD_HEIGHT = 20;

/** Pixels from the ground to the crown. */
const BODY_HEIGHT = 24;

/** The part of a figure a textbox shows, in its own pixels: about how much, and how far above the ground it begins - over the crown, for hats and hair. */
export const BUST = { height: 20, top: 26 } as const;

/** Every figure put together so far, by what it is made of. There are only as many as looks in the game. */
const sprites = new Map<string, UnitSprite>();

/** The backdrops painted so far, by their size. */
const backdrops = new Map<string, HTMLCanvasElement>();

/** What decides how a unit looks. */
export type Appearance = Pick<UnitData, "sprite" | "className" | "faction"> & { weapon: { type: WeaponType } | null };

/**
 * The figure of a unit: the finished one its sheet names, or its own head on
 * the body of its class, or a body of its own there, with the readied weapon in hand. Null when there is no
 * figure to show - the sheet names none, the class has no body on foot, or the
 * pictures are not loaded - and the unit is drawn as a token.
 */
export function unitSprite(assets: AssetStorage, unit: Appearance): UnitSprite | null {
	if (unit.sprite === "") {
		return null;
	}

	const key = isFigure(unit.sprite) ? unit.sprite : [unit.sprite, unit.className, unit.faction, unit.weapon?.type ?? ""].join("|");
	const known = sprites.get(key);

	if (known !== undefined) {
		return known;
	}

	const sprite = isFigure(unit.sprite) ? finishedFigure(assets, unit.sprite) : composedFigure(assets, unit);

	if (sprite !== null) {
		sprites.set(key, sprite);
	}

	return sprite;
}

function finishedFigure(assets: AssetStorage, id: string): UnitSprite | null {
	const sheet = SpriteAssets.figure(id);

	if (!assets.hasSpritesheet(sheet)) {
		return null;
	}

	const { canvas, context } = sheetCanvas(FIGURE_FRAME);
	drawParts(context, FIGURE_FRAME, (row, step) => [{ sheet, tile: row * SPRITE_STEPS + step, x: 0, y: 0 }]);
	mirrorRows(context, FIGURE_FRAME);

	return spriteOf(canvas, FIGURE_FRAME, FIGURE_FOOT);
}

function composedFigure(assets: AssetStorage, unit: Appearance): UnitSprite | null {
	const layers = assets.hasSpritesheet(SpriteAssets.shadow) ? assets.getJson<SpriteLayers>(SpriteAssets.layers) : null;
	const worn = layers?.classes[unit.className];

	const body = layers && bodyOf(layers, unit.sprite, unit.className);

	if (layers === null || body === null || worn === undefined || worn.mount !== null) {
		return null;
	}

	const outfit = { body, head: unit.sprite, weapon: unit.weapon?.type ?? null };
	const needed = [SpriteAssets.body(outfit.body), SpriteAssets.head(outfit.head), ...(outfit.weapon === null ? [] : [SpriteAssets.weapon(outfit.weapon)])];

	if (!needed.every((sheet) => assets.hasSpritesheet(sheet))) {
		return null;
	}

	const { frame } = layers;
	const { canvas, context } = sheetCanvas(frame);

	drawParts(context, frame, (row, step) => spriteParts(layers, outfit, row, step));

	const swaps = spriteColors(layers, TEAM[unit.faction], layers.heads[unit.sprite]?.skin ?? "skin");
	changePixels(context, (pixels) => recolour(pixels, swaps));

	// The shadow last and underneath, so its colour is never taken for one to swap.
	context.globalCompositeOperation = "destination-over";
	drawParts(context, frame, () => [{ sheet: SpriteAssets.shadow, tile: 0, x: 0, y: 0 }]);
	context.globalCompositeOperation = "source-over";
	mirrorRows(context, frame);

	return spriteOf(canvas, frame, layers.foot);
}

function canvasOf(width: number, height: number): { canvas: HTMLCanvasElement; context: CanvasRenderingContext2D } {
	const canvas = document.createElement("canvas");
	canvas.width = width;
	canvas.height = height;

	const context = canvas.getContext("2d") as CanvasRenderingContext2D;
	context.imageSmoothingEnabled = false;

	return { canvas, context };
}

function sheetCanvas(frame: number): { canvas: HTMLCanvasElement; context: CanvasRenderingContext2D } {
	return canvasOf(frame * SPRITE_STEPS, frame * POSE_ROWS);
}

/** Paints the generator's four rows, frame by frame. */
function drawParts(context: CanvasRenderingContext2D, frame: number, parts: (row: number, step: number) => SpritePart[]): void {
	const graphics = new Graphics(context);

	for (let row = 0; row < SPRITE_ROWS; row++) {
		for (let step = 0; step < SPRITE_STEPS; step++) {
			for (const { sheet, tile, x, y } of parts(row, step)) {
				graphics.drawTile(sheet, tile, step * frame + x, row * frame + y);
			}
		}
	}
}

/** Adds the rows that look right. Each frame is mirrored in place, so the steps keep their order. */
function mirrorRows(context: CanvasRenderingContext2D, frame: number): void {
	for (const [row, source] of MIRRORED_ROWS) {
		for (let step = 0; step < SPRITE_STEPS; step++) {
			context.save();
			context.translate((step + 1) * frame, row * frame);
			context.scale(-1, 1);
			context.drawImage(context.canvas, step * frame, source * frame, frame, frame, 0, 0, frame, frame);
			context.restore();
		}
	}
}

function changePixels(context: CanvasRenderingContext2D, change: (pixels: Uint8ClampedArray) => void): void {
	const image = context.getImageData(0, 0, context.canvas.width, context.canvas.height);

	change(image.data);
	context.putImageData(image, 0, 0);
}

function spriteOf(figure: HTMLCanvasElement, frame: number, foot: readonly [number, number]): UnitSprite {
	const copy = () => {
		const { canvas, context } = sheetCanvas(frame);
		context.drawImage(figure, 0, 0);

		return { canvas, context };
	};

	const spent = copy();
	changePixels(spent.context, drain);

	const flash = copy();
	flash.context.globalCompositeOperation = "source-in";
	flash.context.fillStyle = "#ffffff";
	flash.context.fillRect(0, 0, flash.canvas.width, flash.canvas.height);

	return { frame, foot, figure, spent: spent.canvas, flash: flash.canvas, lying: null, portraits: new Map() };
}

/** Draws one pose out of a figure's sheet, its frame's top left corner at `x`, `y`. */
export function drawPose(graphics: Graphics, { frame }: UnitSprite, sheet: HTMLCanvasElement, { row, step }: UnitPose, x: number, y: number, scale: number): void {
	graphics.imageSmoothing();
	graphics.drawImage(sheet, step * frame, row * frame, frame, frame, x, y, frame * scale, frame * scale);
}

/** What a figure stands before in a textbox, in steps as coarse as the pixels of the figure. Painted once per size. */
export function bustBackdrop(width: number, height: number): HTMLCanvasElement {
	const key = `${width}x${height}`;
	const known = backdrops.get(key);

	if (known !== undefined) {
		return known;
	}

	const { canvas, context } = canvasOf(width, height);
	const { backdrop, backdropHead, backdropReach } = UnitTheme;
	const pixel = bustScale(height);
	const step = (height * backdropReach) / (backdrop.length - 1);

	for (let y = 0; y < height; y += pixel) {
		for (let x = 0; x < width; x += pixel) {
			const distance = Math.hypot(x + pixel / 2 - width / 2, y + pixel / 2 - height * backdropHead);

			context.fillStyle = backdrop[Math.min(backdrop.length - 1, Math.floor(distance / step))];
			context.fillRect(x, y, pixel, pixel);
		}
	}

	backdrops.set(key, canvas);

	return canvas;
}

/** How large a pixel of a figure is in a picture of this height. */
function bustScale(height: number): number {
	return Math.max(1, Math.round(height / BUST.height));
}

/** Fills `bounds` with head, shoulders and chest of a figure, every pixel of it at the same whole size. */
export function drawBust(graphics: Graphics, { figure, foot, frame }: UnitSprite, bounds: Rectangle): void {
	const { x, y } = bounds.getPosition();
	const scale = bustScale(bounds.getHeight());
	const [width, height] = [bounds.getWidth() / scale, bounds.getHeight() / scale];

	graphics.imageSmoothing();
	graphics.drawImage(figure, foot[0] - width / 2, PoseRow.IDLE * frame + foot[1] - BUST.top, width, height, x, y, bounds.getWidth(), bounds.getHeight());
}

/** Draws a figure flat on its back, its head to the left: the frame at `x`, `y` has the middle of the body in its own. */
export function drawLying(graphics: Graphics, sprite: UnitSprite, x: number, y: number, scale: number): void {
	const size = sprite.frame * scale;

	graphics.imageSmoothing();
	graphics.drawImage(lyingFigure(sprite), x, y, size, size);
}

/** The standing figure tipped over, without the shadow at its feet. */
function lyingFigure(sprite: UnitSprite): HTMLCanvasElement {
	if (sprite.lying === null) {
		const { frame, foot } = sprite;
		const { canvas, context } = canvasOf(frame, frame);

		context.translate(frame / 2, frame / 2);
		context.rotate(-Math.PI / 2);
		context.drawImage(sprite.figure, 0, PoseRow.IDLE * frame, frame, frame, -foot[0], BODY_HEIGHT / 2 - foot[1], frame, frame);
		changePixels(context, clearShadow);
		sprite.lying = canvas;
	}

	return sprite.lying;
}

/** The shadow is all of a figure one can see through. */
function clearShadow(pixels: Uint8ClampedArray): void {
	for (let at = 3; at < pixels.length; at += 4) {
		pixels[at] = pixels[at] < 255 ? 0 : 255;
	}
}

/** Head and shoulders of a figure, cut to a circle of `radius`. */
export function spritePortrait(sprite: UnitSprite, radius: number): HTMLCanvasElement {
	const known = sprite.portraits.get(radius);

	if (known !== undefined) {
		return known;
	}

	const { canvas, context } = canvasOf(radius * 2, radius * 2);
	const scale = Math.max(1, Math.round(radius / 8));
	const [footX, footY] = sprite.foot;

	context.beginPath();
	context.arc(radius, radius, radius, 0, Math.PI * 2);
	context.clip();
	drawPose(new Graphics(context), sprite, sprite.figure, { row: PoseRow.IDLE, step: 0 }, radius - footX * scale, radius - (footY - HEAD_HEIGHT) * scale, scale);
	sprite.portraits.set(radius, canvas);

	return canvas;
}
