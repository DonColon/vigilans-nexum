// Changes to a tile map document. Nothing here touches the page. Layers are given by their place, from the bottom up.
import type { GridArea } from "../../src/game/map/components/GridComponent";
import type { TerrainType } from "../../src/game/map/content/Terrain";
import type { TileMapDocument } from "../../src/game/map/content/TileMapFormat";
import { blobMask, type Filled, lineMask, NEIGHBOURS, type TileIndex } from "../artboard/catalog";

export const EMPTY = -1;

/** Column and row. */
export type Cell = [number, number];

/** Tiles taken from the tileset or the map, row by row. Empty ones leave the map alone. */
export interface Stamp {
	columns: number;
	rows: number;
	frames: number[];
}

interface TilesetData {
	/** Name to first frame, size and group, as in vigilans-24.index.json. */
	index: TileIndex;
	/** Tiles in a row of the picture. */
	columns: number;
	/** Frame to terrain. */
	terrain: Record<number, TerrainType>;
}

/** The tile a frame belongs to, which of its cells it is, and the family it joins if it does. */
interface KnownTile {
	name: string;
	x: number;
	y: number;
	kind: string | null;
	family: string | null;
}

export interface TileBook extends TilesetData {
	at: Map<number, KnownTile>;
}

/** What the drawing functions need of a map. */
export type Tiles = Pick<TileMapDocument, "columns" | "rows" | "layers">;

/** What the editor knows about a tileset. */
export function tileBook({ index, columns, terrain }: TilesetData): TileBook {
	const at = new Map<number, KnownTile>();
	for (const [name, { index: first, width, height, group }] of Object.entries(index)) {
		const kind = group.match(/^(auto|line)_/)?.[1] ?? null;
		const family = kind ? name.replace(/_\d+$/, "") : null;
		for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) at.set(first + y * columns + x, { name, x, y, kind, family });
	}
	return { index, columns, terrain, at };
}

const inside = (map: Tiles, column: number, row: number) => column >= 0 && row >= 0 && column < map.columns && row < map.rows;
const cellOf = (map: Tiles, column: number, row: number) => row * map.columns + column;
const frameAt = (map: Tiles, layer: number, column: number, row: number) => (inside(map, column, row) ? map.layers[layer].tiles[cellOf(map, column, row)] : EMPTY);

function setFrame(map: Tiles, layer: number, column: number, row: number, frame: number) {
	if (!inside(map, column, row)) return;
	const { tiles, flips } = map.layers[layer];
	tiles[cellOf(map, column, row)] = frame;
	if (flips) flips[cellOf(map, column, row)] = 0;
}

// --- Stamps ---

/** The tiles of a rectangle of the map. */
export function stampFrom(map: Tiles, layer: number, { column, row, columns, rows }: GridArea): Stamp {
	return { columns, rows, frames: Array.from({ length: columns * rows }, (_, i) => frameAt(map, layer, column + (i % columns), row + Math.floor(i / columns))) };
}

const wrap = (value: number, length: number) => ((value % length) + length) % length;

/**
 * Covers cells with a stamp, repeated like wallpaper from `origin` on. With `random` each cell gets any tile
 * of the stamp: always the same one there, so that a rectangle does not flicker while it is drawn.
 */
export function placeStamp(map: Tiles, layer: number, { columns, rows, frames }: Stamp, cells: Cell[], [originColumn, originRow]: Cell, random = false): void {
	const drawn = frames.filter((frame) => frame !== EMPTY);
	for (const [column, row] of cells) {
		const mixed = Math.imul((column * 73856093) ^ (row * 19349663), 2654435761) >>> 16;
		const frame = random ? drawn[mixed % drawn.length] : frames[wrap(row - originRow, rows) * columns + wrap(column - originColumn, columns)];
		if (frame !== undefined && frame !== EMPTY) setFrame(map, layer, column, row, frame);
	}
}

// --- Terrains: tiles that join each other ---

/** Chooses the fitting edges for the tiles of a family in and around some cells. */
function joinTiles(map: Tiles, book: TileBook, layer: number, family: string, cells: Cell[]) {
	const isFamily = (column: number, row: number) => book.at.get(frameAt(map, layer, column, row))?.family === family;
	const around = new Map<string, Cell>();
	for (const [column, row] of cells) for (const [dx, dy] of [[0, 0], ...Object.values(NEIGHBOURS)]) around.set(`${column + dx},${row + dy}`, [column + dx, row + dy]);

	for (const [column, row] of around.values()) {
		if (!isFamily(column, row)) continue;
		const isBlob = book.at.get(frameAt(map, layer, column, row))?.kind === "auto";
		// Water and paths run on beyond the edge of the map, fences end there.
		const filled = Object.fromEntries(Object.entries(NEIGHBOURS).map(([side, [dx, dy]]) => [side, inside(map, column + dx, row + dy) ? isFamily(column + dx, row + dy) : isBlob])) as Filled;
		setFrame(map, layer, column, row, book.index[`${family}_${(isBlob ? blobMask : lineMask)(filled)}`].index);
	}
}

/** Paints cells with tiles that join each other: water, paths, walls. */
export function placeTerrain(map: Tiles, book: TileBook, layer: number, family: string, cells: Cell[]): void {
	for (const [column, row] of cells) setFrame(map, layer, column, row, book.index[`${family}_0`].index);
	joinTiles(map, book, layer, family, cells);
}

/** Empties cells. The tiles of a family named close their edges around the gap. */
export function eraseCells(map: Tiles, book: TileBook, layer: number, cells: Cell[], family?: string): void {
	for (const [column, row] of cells) setFrame(map, layer, column, row, EMPTY);
	if (family) joinTiles(map, book, layer, family, cells);
}

/** Everything that lies in a cell, topmost first. */
export function tilesAt(map: Tiles, book: TileBook, column: number, row: number): { layer: string; frame: number; name: string }[] {
	return map.layers
		.map(({ name }, layer) => ({ layer: name, frame: frameAt(map, layer, column, row) }))
		.filter(({ frame }) => frame !== EMPTY)
		.map((tile) => ({ ...tile, name: book.at.get(tile.frame)?.name ?? `tile ${tile.frame}` }))
		.reverse();
}

/** The connected cells of a layer that look the same as the one given: variants of a tile and edges of a terrain count as one. */
export function connectedCells(map: Tiles, book: TileBook, layer: number, column: number, row: number): Cell[] {
	const lookOf = (x: number, y: number) => {
		const frame = frameAt(map, layer, x, y);
		return book.at.get(frame)?.name.replace(/_?\d+$/, "") ?? frame;
	};
	const look = lookOf(column, row);
	const found: Cell[] = [[column, row]];
	const seen = new Set([cellOf(map, column, row)]);

	for (const [x, y] of found) {
		for (const [dx, dy] of [NEIGHBOURS.n, NEIGHBOURS.e, NEIGHBOURS.s, NEIGHBOURS.w]) {
			const [nextX, nextY] = [x + dx, y + dy];
			if (!inside(map, nextX, nextY) || seen.has(cellOf(map, nextX, nextY)) || lookOf(nextX, nextY) !== look) continue;
			seen.add(cellOf(map, nextX, nextY));
			found.push([nextX, nextY]);
		}
	}
	return found;
}

/** The smallest house: a roof, a ground floor, and walls on both sides of the door. */
export const SMALLEST_HOUSE = { columns: 3, rows: 3 };

/** Builds a house over a rectangle, the way `Map.house` of the art generator does: roof, storeys and a door in the middle. */
export function placeHouse(map: Tiles, book: TileBook, layer: number, style: string, { column, row, columns, rows }: GridArea): void {
	const door = Math.floor(columns / 2);
	const storeys = rows > 3 ? 2 : 1;
	const roof = rows - storeys;
	const sideOf = (x: number) => (x === 0 ? "l" : x === columns - 1 ? "r" : "m");
	const partAt = (x: number, y: number) => {
		if (y < roof) return `roof_${y === 0 ? "t" : y === roof - 1 ? "b" : "m"}${sideOf(x)}`;
		if (y === rows - 1) return x === door ? "doorway" : sideOf(x) === "m" && Math.abs(x - door) > 1 ? "window_lower" : `wall_lower_${sideOf(x)}`;
		return Math.min(x, columns - 1 - x) % 2 === 1 ? "window_upper" : `wall_upper_${sideOf(x)}`;
	};

	for (let y = 0; y < rows; y++) for (let x = 0; x < columns; x++) setFrame(map, layer, column + x, row + y, book.index[`${style}_${partAt(x, y)}`].index);
}

// --- Layers and the map as a whole ---

/** A name no other layer has: the one wanted, or the same with a number. */
export function layerName(map: Tiles, wanted: string, besides: number | null = null): string {
	const taken = map.layers.filter((_, layer) => layer !== besides).map(({ name }) => name);
	let name = wanted;
	for (let number = 2; taken.includes(name); number++) name = `${wanted} ${number}`;
	return name;
}

/** Puts an empty layer above another one. */
export function addLayer(map: Tiles, below: number): void {
	map.layers.splice(below + 1, 0, { name: layerName(map, "layer"), tiles: new Array(map.columns * map.rows).fill(EMPTY) });
}

export function moveLayer(map: Tiles, from: number, to: number): void {
	const [layer] = map.layers.splice(from, 1);
	map.layers.splice(to, 0, layer);
}

/** Changes the size at the right and lower edge. The lowest layer, the ground, continues there. */
export function resizeMap(map: TileMapDocument, columns: number, rows: number): void {
	const { columns: before, rows: beforeRows } = map;
	const resized = (cells: number[], continues: boolean, empty: number) =>
		Array.from({ length: columns * rows }, (_, cell) => {
			const column = cell % columns;
			const row = Math.floor(cell / columns);
			if (column < before && row < beforeRows) return cells[row * before + column];
			return continues ? cells[Math.min(row, beforeRows - 1) * before + Math.min(column, before - 1)] : empty;
		});

	map.layers.forEach((layer, place) => {
		layer.tiles = resized(layer.tiles, place === 0, EMPTY);
		if (layer.flips) layer.flips = resized(layer.flips, place === 0, 0);
	});
	Object.assign(map, { columns, rows });
	if (map.lighting) map.lighting.lights = map.lighting.lights.filter((light) => light.column < columns && light.row < rows);
}

/** Lists the terrain of exactly the tiles in use. */
export function settleMap(map: TileMapDocument, book: TileBook): void {
	const before: Record<number, TerrainType> = map.tileTerrain ?? {};
	const frames = new Set(map.layers.flatMap(({ tiles }) => tiles));
	const terrain = [...frames].map((frame) => [frame, before[frame] ?? book.terrain[frame]]).filter(([frame, kind]) => frame !== EMPTY && kind);
	map.tileTerrain = Object.fromEntries(terrain);
}

/** The grounds a map can be covered with, each with its variants: `grass` is grass0, grass1 and so on. */
export function groundsOf(index: TileIndex): Map<string, string[]> {
	const grounds = new Map<string, string[]>();
	for (const [name, { group, width, height }] of Object.entries(index)) {
		const kind = group === "ground" && width === 1 && height === 1 && name.match(/^(\D+)\d+$/)?.[1];
		if (kind) grounds.set(kind, [...(grounds.get(kind) ?? []), name]);
	}
	return grounds;
}

/** A map of nothing but one ground, with the layers the maps of the game have. */
export function newMap(book: TileBook, ground: string, columns: number, rows: number): TileMapDocument {
	const cells = columns * rows;
	const map: TileMapDocument = {
		format: "vigilans-tilemap",
		version: 1,
		columns,
		rows,
		tileWidth: 24,
		tileHeight: 24,
		tileset: "vigilans-24",
		background: "#241b28",
		layers: ["ground", "details", "objects1"].map((name) => ({ name, tiles: new Array(cells).fill(EMPTY) })),
		tileTerrain: {},
		defaultTerrain: "wall",
		lighting: { ambient: "#ffffff", lights: [] }
	};
	const frames = (groundsOf(book.index).get(ground) ?? []).map((name) => book.index[name].index);
	const all = Array.from({ length: cells }, (_, i): Cell => [i % columns, Math.floor(i / columns)]);
	placeStamp(map, 0, { columns: frames.length, rows: 1, frames }, all, [0, 0], true);
	settleMap(map, book);
	return map;
}
