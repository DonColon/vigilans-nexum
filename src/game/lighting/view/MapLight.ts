import { Entity } from "@/core/ecs/Entity";
import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { LightingComponent, LightingData } from "@/game/lighting/components/LightingComponent";
import { lightLevels, LightPixels, lightPixels } from "@/game/lighting/rules/LightMap";
import { MapLighting } from "@/game/map/content/MapLighting";
import { MapView } from "@/game/map/systems/MapRenderSystem";

/** One prepared light map, ready to be drawn: the picture to multiply with and the one to add, if anything glows. */
interface LightImage {
	shade: HTMLCanvasElement;
	glow: HTMLCanvasElement | null;
}

/** The light on the map this frame and where it lies on screen. */
export interface MapLightView {
	image: LightImage;
	area: Rectangle;
}

/**
 * The prepared light maps of a battle, by the lighting they were computed
 * from. Computing them takes a moment, drawing them does not - and they go
 * when the battle's component does.
 */
const prepared = new WeakMap<MapLighting, LightImage[]>();

const BLACK = Color.hex("#000000");

function canvasOf(width: number, height: number): { canvas: HTMLCanvasElement; context: CanvasRenderingContext2D } {
	const canvas = document.createElement("canvas");
	canvas.width = width;
	canvas.height = height;

	return { canvas, context: canvas.getContext("2d") as CanvasRenderingContext2D };
}

function pictureOf(pixels: Uint8ClampedArray, { width, height }: LightPixels): HTMLCanvasElement {
	const { canvas, context } = canvasOf(width, height);
	const image = context.createImageData(width, height);

	image.data.set(pixels);
	context.putImageData(image, 0, 0);

	return canvas;
}

/** The light maps of a battle, computed the first time they are asked for. */
export function prepareLight(data: LightingData): LightImage[] {
	let images = prepared.get(data.lighting);

	if (images === undefined) {
		images = lightLevels(data.lighting, data).map((levels) => {
			const pixels = lightPixels(levels, data);

			return { shade: pictureOf(pixels.shade, pixels), glow: pixels.glow === null ? null : pictureOf(pixels.glow, pixels) };
		});
		prepared.set(data.lighting, images);
	}

	return images;
}

/** The light to draw on a map this frame, or null when the map has none of its own. */
export function mapLight({ map, origin, cellSize }: MapView): MapLightView | null {
	const data = lightingOf(map);

	if (data === null) {
		return null;
	}

	const images = prepareLight(data);

	return {
		image: images[LightingComponent.variant(data) % images.length],
		area: new Rectangle(origin.x, origin.y, data.columns * cellSize, data.rows * cellSize)
	};
}

function lightingOf(map: Entity): LightingData | null {
	return map.hasComponent(LightingComponent) ? map.getComponent(LightingComponent).read() : null;
}

function drawPicture(graphics: Graphics, picture: HTMLCanvasElement, area: Rectangle): void {
	const { x, y } = area.getPosition();

	graphics.drawImage(picture, x, y, area.getWidth(), area.getHeight());
}

/** Lays the light over everything drawn so far: darkens by multiplying, then adds the glow. */
export function drawLight(graphics: Graphics, { image, area }: MapLightView): void {
	graphics.imageSmoothing();
	graphics.compositeOperation("multiply");
	drawPicture(graphics, image.shade, area);

	if (image.glow !== null) {
		graphics.compositeOperation("lighter");
		drawPicture(graphics, image.glow, area);
	}

	graphics.compositeOperation("source-over");
}

/** A canvas a figure is lit on before it goes on screen; kept, since there is one for every figure of every frame. */
class Sheet {
	private readonly canvas: HTMLCanvasElement;
	private readonly context: CanvasRenderingContext2D;
	public readonly graphics: Graphics;

	constructor() {
		const { canvas, context } = canvasOf(1, 1);
		this.canvas = canvas;
		this.context = context;
		this.graphics = new Graphics(context);
	}

	/** Empties the sheet and lays it under `area` of the screen, so that everything keeps its coordinates. */
	public cover(area: Rectangle, scale: number): void {
		const { x, y } = area.getPosition();

		const width = Math.ceil(area.getWidth() * scale);
		const height = Math.ceil(area.getHeight() * scale);

		// Setting the size allocates the canvas anew, far too slow for every figure of
		// every frame - and they are all of one size anyway.
		if (this.canvas.width !== width || this.canvas.height !== height) {
			this.canvas.width = width;
			this.canvas.height = height;
		}

		this.graphics.compositeOperation("source-over").alpha(1);
		this.context.setTransform(1, 0, 0, 1, 0, 0);
		this.context.clearRect(0, 0, width, height);
		this.context.setTransform(scale, 0, 0, scale, -x * scale, -y * scale);
		this.graphics.imageSmoothing();
	}

	/** Draws the sheet where it lies, onto the screen or another sheet. */
	public drawOn(graphics: Graphics, area: Rectangle, scale: number): void {
		const { x, y } = area.getPosition();

		graphics.drawImage(this.canvas, x, y, this.canvas.width / scale, this.canvas.height / scale);
	}
}

let sheets: { figure: Sheet; lit: Sheet } | null = null;

/**
 * Draws a figure in the light of the map without touching what is around it:
 * the range markings lie on the map below the figures and are not lit, so the
 * light cannot simply go over both. `draw` paints the figure inside `area`,
 * in screen coordinates; without a light it paints straight onto the screen.
 *
 * The figure is lit on black, its outline is cut out of the screen and the
 * lit figure added into the hole - which keeps soft edges, shadows and
 * see-through figures exact.
 */
export function drawLit(graphics: Graphics, light: MapLightView | null, area: Rectangle, draw: (graphics: Graphics) => void): void {
	if (light === null) {
		draw(graphics);
		return;
	}

	sheets ??= { figure: new Sheet(), lit: new Sheet() };

	const { figure, lit } = sheets;
	const scale = graphics.getTransform().a;
	const { x, y } = area.getPosition();
	// On whole pixels of the screen, or the copy would come out blurred.
	const left = Math.floor(x * scale) / scale;
	const top = Math.floor(y * scale) / scale;
	const snapped = new Rectangle(left, top, area.getWidth() + 1, area.getHeight() + 1);

	figure.cover(snapped, scale);
	draw(figure.graphics);
	figure.graphics.alpha(1);

	lit.cover(snapped, scale);
	lit.graphics.fillColor(BLACK).fillRect(left, top, snapped.getWidth(), snapped.getHeight());
	figure.drawOn(lit.graphics, snapped, scale);
	lit.graphics.compositeOperation("multiply");
	drawPicture(lit.graphics, light.image.shade, light.area);

	graphics.compositeOperation("destination-out");
	figure.drawOn(graphics, snapped, scale);
	graphics.compositeOperation("lighter");
	lit.drawOn(graphics, snapped, scale);

	if (light.image.glow !== null) {
		// The glow only where the figure is, as strong as the figure is solid.
		figure.graphics.compositeOperation("source-in");
		drawPicture(figure.graphics, light.image.glow, light.area);
		figure.drawOn(graphics, snapped, scale);
	}

	graphics.compositeOperation("source-over");
}
