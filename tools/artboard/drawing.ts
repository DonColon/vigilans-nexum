// Loading and drawing the art of the game. The level editor uses it too.
import { lightLevels, lightPixels } from "../../src/game/lighting/rules/LightMap";
import type { ParsedTileMap } from "../../src/game/map/content/TileMapFormat";
import { contextOf, element } from "../soundboard/page";
import { compose, type ModularArt, type UnitLook } from "../unit-builder/compose";

/** Rows and columns of a unit's sheet. */
export const VIEWS = 4;
export const STEPS = 4;

/** src/assets/sprites/sprites.json */
export interface SpriteList {
	/** The row of a frame a figure stands on, by the size of the frame. */
	footY: Record<number, number>;
	sprites: { id: string; frame: number }[];
}

export const canvasOf = (width: number, height: number): HTMLCanvasElement => element("canvas", { width, height });

/** Loads a document. What is in it is the caller's word. */
export const loadJson = async <T>(path: string): Promise<T> => {
	const response = await fetch(path);
	if (!response.ok) throw new Error(`Could not load ${path}`);
	return response.json();
};

const pictures = new Map<string, Promise<HTMLImageElement>>();
export function loadImage(path: string): Promise<HTMLImageElement> {
	const known = pictures.get(path);
	if (known) return known;

	const image = new Image();
	image.src = path;
	const loading = image.decode().then(
		() => image,
		() => Promise.reject(new Error(`Could not load ${path}`))
	);
	pictures.set(path, loading);
	return loading;
}

/** Puts a unit together from its layers, as a sheet laid out like a finished one. */
export async function composeSheet(modular: ModularArt, unit: UnitLook): Promise<HTMLCanvasElement> {
	const folder = "./sprites/modular";
	const layer = async (group: string, id?: string | null): Promise<Record<string, HTMLImageElement>> => (id ? { [id]: await loadImage(`${folder}/${group}/${id}.png`) } : {});
	const [bodies, heads, weapons, mounts, ...shadows] = await Promise.all([
		layer("bodies", unit.body),
		layer("heads", unit.head),
		layer("weapons", unit.weapon),
		layer("mounts", unit.mount),
		loadImage(`${folder}/shadow-small.png`),
		loadImage(`${folder}/shadow-large.png`)
	]);
	const size = modular.frame;
	const sheet = canvasOf(size * STEPS, size * VIEWS);
	const single = contextOf(canvasOf(size, size), { willReadFrequently: true });

	for (let row = 0; row < VIEWS; row++) {
		for (let step = 0; step < STEPS; step++) {
			compose(single, modular, { bodies, heads, weapons, mounts, shadows }, unit, row, step);
			contextOf(sheet).drawImage(single.canvas, step * size, row * size);
		}
	}
	return sheet;
}

/** Shade is multiplied with the map, glow added to it. */
export interface LightPicture {
	shade: HTMLCanvasElement;
	glow: HTMLCanvasElement | null;
}

/** The pictures of a map's light, a pair of shade and glow for each state of its flicker. */
export function lightOf(map: ParsedTileMap): LightPicture[] {
	if (!map.lighting) return [];
	const size = { columns: map.columns, rows: map.rows, tileSize: map.tileWidth };

	return lightLevels(map.lighting, size).map((levels) => {
		const { width, height, shade, glow } = lightPixels(levels, size);
		const pictureOf = (pixels: Uint8ClampedArray) => {
			const canvas = canvasOf(width, height);
			contextOf(canvas).putImageData(new ImageData(new Uint8ClampedArray(pixels), width, height), 0, 0);
			return canvas;
		};
		return { shade: pictureOf(shade), glow: glow && pictureOf(glow) };
	});
}
