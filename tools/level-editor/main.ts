/// <reference types="vite/client" />
import { type CampaignChapter, chapterById, chapterNumber } from "../../src/game/campaign/content/Campaigns";
import { type GridArea, GridComponent } from "../../src/game/map/components/GridComponent";
import { getTerrainProperties, isPassable, type TerrainType } from "../../src/game/map/content/Terrain";
import { animatedFrame, parseTileAnimations, type TileAnimationsDocument } from "../../src/game/map/content/TileAnimations";
import { EMPTY_TILE, type ParsedTileMap, parseTileMapDocument, TileFlip } from "../../src/game/map/content/TileMapFormat";
import { attackableTiles, reachableTiles, tileKey } from "../../src/game/movement/rules/Pathfinding";
import { type DeploymentPlacement, type DeploymentSlot, placementId } from "../../src/game/units/content/Deployments";
import type { UnitDocument } from "../../src/game/units/content/UnitSheets";
import type { TileIndex } from "../artboard/catalog";
import { canvasOf, composeSheet, type LightPicture, lightOf, loadImage, loadJson, type SpriteList, STEPS } from "../artboard/drawing";
import tiles from "../art-generator/tileset/tiled/vigilans-24.index.json";
import tiledTileset from "../art-generator/tileset/tiled/vigilans-24.tsx?raw";
import { byId, contextOf, element, messageOf } from "../soundboard/page";
import type { ModularArt } from "../unit-builder/compose";
import { button, type Field, fields, type FieldShape, foldable, jsonField, section } from "./form";
import {
	type Documents,
	entriesOf,
	findProblems,
	type Folder,
	freeId,
	type Known,
	looksOf,
	newLevel,
	refusalOf,
	sideOf,
	type Thing,
	type ThingEntries,
	type ThingEntry,
	type ThingKind,
	THINGS,
	weaponOf
} from "./level";
import { BRUSHES, drawnAt, drawSketch, emptySketch, noteAt, NOTHING, sketchText, underPen } from "./sketch";
import {
	addLayer,
	type Cell,
	connectedCells,
	EMPTY,
	eraseCells,
	groundsOf,
	layerName,
	moveLayer,
	newMap,
	placeHouse,
	placeStamp,
	placeTerrain,
	resizeMap,
	settleMap,
	SMALLEST_HOUSE,
	type Stamp,
	stampFrom,
	tileBook,
	type Tiles,
	tilesAt
} from "./tiles";

const API = "/api/documents";
/** Milliseconds, as in the game. */
const PACE = { step: 190, flicker: 140 };
/** Order of the prepared light maps, as in the game's LightingComponent. */
const FLICKER = [0, 1, 0, 2, 1, 2];
/** Pixels between the foot of a unit and the lower edge of its tile, as in the game's UnitTheme. */
const FOOT_GAP = 3;
const TERRAIN_COLORS: Record<TerrainType, string> = {
	plain: "#7fc46a",
	forest: "#1f7a3a",
	bush: "#b5d334",
	tree: "#0c4020",
	mountain: "#b07a3c",
	water: "#2f7fe0",
	wall: "#3b3546",
	fort: "#c080ff",
	fire: "#ff5a1f"
};
const THING_COLORS: Record<ThingKind, string> = { unit: "#ffffff", slot: "#58a6ff", house: "#f0c674", door: "#ff9f5a", chest: "#e6d23c" };
const NOTE_COLOR = "#ffd95e";
const WHITE = "#ffffff";

type Context = CanvasRenderingContext2D;

const tileIndex: TileIndex = tiles;
const input = (id: string) => byId<HTMLInputElement>(id);
const select = (id: string) => byId<HTMLSelectElement>(id);
const buttonOf = (id: string) => byId<HTMLButtonElement>(id);
const buttonsIn = (id: string) => byId(id).querySelectorAll("button");
const checked = (id: string) => input(id).checked;
const mapCanvas = byId<HTMLCanvasElement>("map");

// --- Documents ---

const response = await fetch(API);
if (!response.ok) throw new Error((await response.json()).error);

interface Stored {
	version: string;
	/** Replaced by every change, never altered. */
	data: unknown;
	/** The data in the file, as text. Empty for a file that is not there yet. */
	saved: string;
}

const received: Record<string, Omit<Stored, "saved">> = await response.json();
const documents = new Map<string, Stored>(Object.entries(received).map(([path, { version, data }]) => [path, { version, data, saved: JSON.stringify(data) }]));

const [spriteList, modular] = await Promise.all([loadJson<SpriteList>("./sprites/sprites.json"), loadJson<ModularArt>("./sprites/modular/modular.json")]);
const spriteFrames = new Map(spriteList.sprites.map(({ id, frame }) => [id, frame]));

function storedAt(path: string): Stored {
	const stored = documents.get(path);
	if (!stored) throw new Error(`There is no document ${path}`);
	return stored;
}
/** The content of a document. What is in it is the caller's word. */
const contentOf = <T>(path: string) => storedAt(path).data as T;
const namesIn = (folder: string, ending: string) => [...documents.keys()].filter((path) => path.startsWith(`${folder}/`)).map((path) => path.slice(folder.length + 1, -`.${ending}.json`.length));

const known: Known & { classes: Record<string, { movement: number }> } = {
	units: Object.fromEntries(namesIn("units", "unit").map((id) => [id, contentOf<UnitDocument>(`units/${id}.unit.json`)])),
	weapons: contentOf<Pick<Known, "weapons">>("catalog/weapons.json").weapons,
	items: contentOf<Pick<Known, "items">>("catalog/items.json").items,
	classes: contentOf<{ classes: Record<string, { movement: number }> }>("catalog/classes.json").classes
};
const ENDINGS: Record<Exclude<Folder, "campaign">, string> = { maps: "tilemap", deployments: "deployment", houses: "houses", locks: "locks", sketches: "sketch" };

const CAMPAIGN = "campaign/campaign.json";

interface LevelPlace {
	battle: string;
	map: string;
}
const chapters = () => contentOf<Documents["campaign"]>(CAMPAIGN).chapters;
/** The battles of the campaign in their order. */
const played = (): LevelPlace[] => chapters().map(({ id, map }) => ({ battle: id, map }));
/** Levels that are not in the campaign yet: the game does not know them. */
const drafts = (): LevelPlace[] =>
	namesIn("deployments", "deployment")
		.filter((id) => !chapterById(contentOf(CAMPAIGN), id))
		.map((id) => ({ battle: id, map: contentOf<Documents["deployments"]>(`deployments/${id}.deployment.json`).map ?? "" }))
		.filter(({ map }) => documents.has(`maps/${map}.tilemap.json`));
const levels = () => [...played(), ...drafts()];

/** The level that is open. */
let open = levels()[0];
const pathOf = (folder: Folder, level = open) => (folder === "campaign" ? CAMPAIGN : `${folder}/${folder === "maps" ? level.map : level.battle}.${ENDINGS[folder]}.json`);
const current = <F extends Folder>(folder: F) => contentOf<Documents[F]>(pathOf(folder));
const documentsOf = (level: LevelPlace) => ({
	map: contentOf<Documents["maps"]>(pathOf("maps", level)),
	deployment: contentOf<Documents["deployments"]>(pathOf("deployments", level)),
	houses: contentOf<Documents["houses"]>(pathOf("houses", level)),
	locks: contentOf<Documents["locks"]>(pathOf("locks", level))
});
const isChanged = ({ data, saved }: Stored) => JSON.stringify(data) !== saved;

interface HistoryStep {
	path: string;
	before: unknown;
	after: unknown;
	/** The level that was open. */
	open: string;
}
const past: HistoryStep[] = [];
const future: HistoryStep[] = [];

/** Changes a document of the open level as one step to undo. `alter` gets a copy to work on. */
function change<F extends Folder>(folder: F, alter: (document: Documents[F]) => void): void {
	const path = pathOf(folder);
	const before = current(folder);
	const after = structuredClone(before);
	alter(after);
	const refusal = refusalOf(folder, after);
	// A document that was broken before, by two things dragged onto one tile, may be mended step by step.
	if (refusal && !refusalOf(folder, before)) {
		refresh();
		return report(`Not changed: ${refusal}`, true);
	}
	storedAt(path).data = after;
	remember(path, before);
	refresh();
}

function remember(path: string, before: unknown) {
	const after = storedAt(path).data;
	if (JSON.stringify(before) === JSON.stringify(after)) return;
	past.push({ path, before, after, open: open.battle });
	future.length = 0;
}

function step(from: HistoryStep[], to: HistoryStep[], side: "before" | "after") {
	const entry = from.pop();
	if (!entry) return;
	to.push(entry);
	storedAt(entry.path).data = entry[side];
	selected = null;
	if (entry.open !== open.battle) openLevel(entry.open);
	else refresh();
}
const undo = () => step(past, future, "before");
const redo = () => step(future, past, "after");

function report(text: string, isProblem = false) {
	byId("saving").textContent = text;
	byId("saving").className = isProblem ? "problem" : "";
}

/** Every problem the game would refuse to load, in all levels that were changed. */
function blockingProblems(paths: string[]) {
	return levels()
		.filter((level) => (["campaign", ...Object.keys(ENDINGS)] as Folder[]).some((folder) => paths.includes(pathOf(folder, level))))
		.flatMap((level) => findProblems(documentsOf(level), known))
		.filter(({ blocks }) => blocks);
}

let isSaving = false;
async function save(overwrite = false) {
	if (isSaving) return;
	const changed = [...documents].filter(([, stored]) => isChanged(stored));
	if (!changed.length) return;
	const [problem] = blockingProblems(changed.map(([path]) => path));
	if (problem) return report(`Not saved, the game could not load it: ${problem.text}`, true);

	isSaving = true;
	try {
		if (overwrite) {
			const now = await (await fetch(API)).json();
			for (const [path, stored] of changed) stored.version = now[path]?.version ?? "";
		}
		const sent = changed.map(([path, { version, data }]) => ({ path, version, data }));
		const answer = await fetch(API, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(sent) });
		const result = await answer.json();
		byId("overwrite").hidden = answer.status !== 409;
		if (!answer.ok) return report(`Not saved: ${result.error}. ${answer.status === 409 ? "Reload the page to get that version, or overwrite it with yours." : ""}`, true);

		for (const { path, data } of sent) Object.assign(storedAt(path), { version: result[path], saved: JSON.stringify(data) });
		showState();
		showPanels();
		report(`Saved ${sent.map(({ path }) => path.split("/")[1]).join(", ")}`);
	} catch (error) {
		report(`Not saved: ${messageOf(error)}`, true);
	} finally {
		isSaving = false;
	}
}

// --- The tileset ---

const TILE = 24;
const atlas = await loadImage("./tilesets/vigilans-24.webp");
const ATLAS = { columns: atlas.naturalWidth / TILE, rows: atlas.naturalHeight / TILE };
const animations = parseTileAnimations(await loadJson<TileAnimationsDocument>("./data/tilesets/vigilans-24.animations.json"));
/** The later pictures of moving tiles to the first one, which is the one a map names. */
const firstPictures = new Map([...animations].flatMap(([first, { frames }]) => frames.map((frame): [number, number] => [frame, first])));
/** The terrain of each frame, from the file for Tiled: an object can have another terrain in each of its cells. */
const terrainOfFrames: Record<number, TerrainType> = Object.fromEntries(
	[...tiledTileset.matchAll(/<tile id="(\d+)">.*?name="terrain" value="(\w+)"/g)].map(([, frame, terrain]) => [frame, terrain as TerrainType])
);
const book = tileBook({ index: tileIndex, columns: ATLAS.columns, terrain: terrainOfFrames });

/** The frames on which something is drawn. */
const drawnFrames = (() => {
	const context = contextOf(canvasOf(atlas.naturalWidth, atlas.naturalHeight));
	context.drawImage(atlas, 0, 0);
	const { data, width, height } = context.getImageData(0, 0, atlas.naturalWidth, atlas.naturalHeight);
	const drawn = new Set<number>();
	for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) if (data[(y * width + x) * 4 + 3]) drawn.add(Math.floor(y / TILE) * ATLAS.columns + Math.floor(x / TILE));
	return drawn;
})();

function drawFrame(context: Context, frame: number, x: number, y: number, flip = 0): void {
	const tile = TILE;
	const source = [(frame % ATLAS.columns) * tile, Math.floor(frame / ATLAS.columns) * tile, tile, tile] as const;
	if (!flip) return context.drawImage(atlas, ...source, x * tile, y * tile, tile, tile);

	context.save();
	context.translate((x + 0.5) * tile, (y + 0.5) * tile);
	context.scale(flip & TileFlip.HORIZONTAL ? -1 : 1, flip & TileFlip.VERTICAL ? -1 : 1);
	if (flip & TileFlip.DIAGONAL) context.transform(0, 1, 1, 0, 0, 0);
	context.drawImage(atlas, ...source, -tile / 2, -tile / 2, tile, tile);
	context.restore();
}

// --- What follows from the documents ---

/** The parsed map; `refresh` sets it before anything else needs it. */
let map: ParsedTileMap;
let light: { of: string; pictures: LightPicture[] } = { of: "", pictures: [] };
let range: { walk: DeploymentSlot[]; attack: DeploymentSlot[] } = { walk: [], attack: [] };
let selected: { kind: ThingKind | "light"; index: number } | null = null;
let tab = "sketch";

const things = (): Thing[] => (Object.keys(THINGS) as ThingKind[]).flatMap((kind) => entriesOf(kind, current(THINGS[kind].document)).map((entry, index) => ({ kind, index, entry }) as Thing));
const selectedThing = () => things().find(({ kind, index }) => kind === selected?.kind && index === selected.index);
const sheetOf = (placement: DeploymentPlacement): UnitDocument | undefined => known.units[placement.unit];

function updateLight() {
	const of = JSON.stringify([map.lighting, map.columns, map.rows, map.tileWidth]);
	if (light.of !== of) light = { of, pictures: lightOf(map) };
}

/** Where the selected unit can go in its first turn, and whom it can strike from there. */
function updateRange() {
	range = { walk: [], attack: [] };
	const thing = selectedThing();
	if (thing?.kind !== "unit" || thing.entry.spectator) return;
	const sheet = sheetOf(thing.entry);
	if (!sheet) return;

	const { units, area } = current("deployments");
	const grid = GridComponent.confinedTo(GridComponent.fromTileMap(map, map.tileWidth), area ?? []);
	const movement = sheet.stats.movement ?? known.classes[sheet.class].movement;
	const others = units.filter((other) => other !== thing.entry && sheetOf(other));
	const side = sideOf(thing.entry, sheet);
	const enemies = new Set(others.filter((other) => sideOf(other, sheetOf(other)) !== side).map(({ column, row }) => tileKey(column, row)));
	const reached = reachableTiles(grid, { column: thing.entry.column, row: thing.entry.row }, movement, enemies, new Set(others.map(({ column, row }) => tileKey(column, row))));
	const weapon = weaponOf(thing.entry, sheet, known.weapons);
	const isWalked = new Set(reached.map(({ column, row }) => tileKey(column, row)));
	range = {
		walk: reached,
		attack: weapon && weapon.type !== "staff" ? attackableTiles(grid, reached, weapon.minRange, weapon.maxRange).filter(({ column, row }) => !isWalked.has(tileKey(column, row))) : []
	};
}

function showState() {
	const count = [...documents.values()].filter(isChanged).length;
	buttonOf("undo").disabled = !past.length;
	buttonOf("redo").disabled = !future.length;
	buttonOf("save").disabled = !count;
	report(count ? `${count} ${count === 1 ? "file" : "files"} not saved` : "");
	if (!count) byId("overwrite").hidden = true;

	byId("problems").replaceChildren(
		...findProblems(documentsOf(open), known)
			.filter(({ blocks }) => blocks || tab !== "sketch")
			.map(({ text, blocks }) => element("li", { textContent: blocks ? `The game cannot load this: ${text}` : text }))
	);
}

/** Brings everything up to date with the documents. While a stroke is drawn, only the map. */
function refresh(whole = true) {
	map = parseTileMapDocument(current("maps"));
	activeLayer = Math.min(activeLayer, map.layers.length - 1);
	const [width, height] = [map.columns * map.tileWidth, map.rows * map.tileHeight];
	// Setting the size clears the picture, even to the same one.
	if (mapCanvas.width !== width || mapCanvas.height !== height) Object.assign(mapCanvas, { width, height });
	sizeMap();
	updateLight();
	updateRange();
	if (whole) {
		showState();
		showLevels();
		showPanels();
	}
	showUnder();
	drawMap();
}

function sizeMap() {
	mapCanvas.style.width = `${map.columns * TILE * Number(select("zoom").value)}px`;
}

// --- Drawing the map ---

interface Figure {
	picture: HTMLImageElement | HTMLCanvasElement;
	frame: number;
}
/** Looks of units to their sheets, null until the picture is loaded. */
const figures = new Map<string, Figure | null>();

function figureOf(placement: DeploymentPlacement): Figure | null {
	const sheet = sheetOf(placement);
	const looks = sheet && looksOf(placement, sheet, known.weapons, modular);
	if (!looks) return null;

	const key = JSON.stringify(looks);
	if (!figures.has(key)) {
		figures.set(key, null);
		const isFinished = "figure" in looks;
		const frame = (isFinished && spriteFrames.get(looks.figure)) || modular.frame;
		const loading: Promise<Figure["picture"]> = isFinished ? loadImage(`./sprites/${looks.figure}.png`) : composeSheet(modular, looks);
		loading.then(
			(picture) => {
				figures.set(key, { picture, frame });
				drawMap();
			},
			(error) => report(messageOf(error), true)
		);
	}
	return figures.get(key) ?? null;
}

function drawUnit(context: Context, placement: DeploymentPlacement): void {
	const tile = map.tileWidth;
	const figure = figureOf(placement);
	const centre = (placement.column + 0.5) * tile;

	if (!figure) {
		context.fillStyle = { player: "#4f79c4", enemy: "#c4514f", neutral: "#8a8f9c" }[sideOf(placement, sheetOf(placement)) ?? "neutral"];
		context.beginPath();
		context.arc(centre, (placement.row + 0.5) * tile, tile * 0.37, 0, Math.PI * 2);
		return context.fill();
	}
	const { picture, frame } = figure;
	const scale = tile / TILE;
	const top = (placement.row + 1) * tile - (FOOT_GAP + spriteList.footY[frame]) * scale;
	context.drawImage(picture, (Math.floor(clock / PACE.step) % STEPS) * frame, 0, frame, frame, centre - (frame * scale) / 2, top, frame * scale, frame * scale);
}

function outline(context: Context, { column, row, columns = 1, rows = 1 }: DeploymentSlot & Partial<GridArea>, color: string, width = 2): void {
	const tile = map.tileWidth;
	context.strokeStyle = color;
	context.lineWidth = width;
	context.strokeRect(column * tile + width / 2, row * tile + width / 2, columns * tile - width, rows * tile - width);
}

function paintCells(context: Context, cells: DeploymentSlot[], color: string) {
	context.fillStyle = color;
	for (const { column, row } of cells) context.fillRect(column * map.tileWidth, row * map.tileHeight, map.tileWidth, map.tileHeight);
}

function drawTiles(context: Context) {
	const highlight = tab === "tiles" && checked("highlight");
	const homes = current("houses").houses;

	for (const [layer, { name, tiles, flips }] of map.layers.entries()) {
		if (hiddenLayers.has(name)) continue;
		context.globalAlpha = highlight && layer !== activeLayer ? 0.3 : 1;
		tiles.forEach((frame, cell) => {
			if (frame === EMPTY_TILE) return;
			const column = cell % map.columns;
			const row = Math.floor(cell / map.columns);
			drawFrame(context, animatedFrame(animations, frame, column, row, clock), column, row, flips[cell]);
		});
	}
	context.globalAlpha = 1;
	// A house nobody has visited shows its open door, as in the game.
	for (const { openDoor, column, row } of homes) if (Number.isInteger(openDoor)) drawFrame(context, openDoor, column, row);
}

function drawLight(context: Context) {
	const { pictures } = light;
	if (!pictures.length) return;
	const { shade, glow } = pictures[FLICKER[Math.floor(clock / PACE.flicker) % FLICKER.length] % pictures.length];
	context.globalCompositeOperation = "multiply";
	context.drawImage(shade, 0, 0);
	context.globalCompositeOperation = "lighter";
	if (glow) context.drawImage(glow, 0, 0);
	context.globalCompositeOperation = "source-over";
}

/** Signs over the map: what the documents say that is not painted. */
function drawSigns(context: Context) {
	const { area = [], objective } = current("deployments");

	if (checked("terrain")) {
		context.globalAlpha = 0.55;
		map.terrain.forEach((terrain, cell) => paintCells(context, [{ column: cell % map.columns, row: Math.floor(cell / map.columns) }], TERRAIN_COLORS[terrain]));
		context.globalAlpha = 1;
	}
	if (area.length && (tab === "level" || tab === "things")) {
		const grid = GridComponent.confinedTo(GridComponent.fromTileMap(map, map.tileWidth), area);
		const inPlay = new Set(grid.area);
		paintCells(
			context,
			map.terrain.flatMap((_, cell) => (inPlay.has(cell) ? [] : [{ column: cell % map.columns, row: Math.floor(cell / map.columns) }])),
			"#0a0d1280"
		);
	}
	if (tab === "sketch" || checked("sketched")) drawSketched(context);
	if (checked("grid")) {
		context.fillStyle = "#ffffff50";
		for (let x = 1; x < map.columns; x++) context.fillRect(x * map.tileWidth, 0, 1, context.canvas.height);
		for (let y = 1; y < map.rows; y++) context.fillRect(0, y * map.tileHeight, context.canvas.width, 1);
	}
	if (tab === "things") {
		paintCells(context, range.walk, "#4f8cff66");
		paintCells(context, range.attack, "#ff4f4f55");
	}
	if (tab === "things" || tab === "level") {
		for (const { kind, entry } of things()) if (kind !== "unit") outline(context, entry, THING_COLORS[kind]);
		if (objective?.win === "seize" && objective.column !== undefined && objective.row !== undefined) outline(context, { column: objective.column, row: objective.row }, "#ff4fd8", 3);
	}
	if (tab === "lights") {
		for (const { column, row, color } of map.lighting?.lights ?? []) {
			context.beginPath();
			context.arc((column + 0.5) * map.tileWidth, (row + 0.5) * map.tileHeight, map.tileWidth / 5, 0, Math.PI * 2);
			Object.assign(context, { fillStyle: color, strokeStyle: "#000", lineWidth: 2 });
			context.stroke();
			context.fill();
		}
	}
}

/** The areas of the sketch, and its notes with their numbers. */
function drawSketched(context: Context) {
	const sketch = current("sketches");
	const tile = map.tileWidth;
	for (let row = 0; row < map.rows; row++) {
		for (let column = 0; column < map.columns; column++) {
			const letter = drawnAt(sketch, column, row);
			if (letter in BRUSHES) paintCells(context, [{ column, row }], `${BRUSHES[letter].color}b8`);
		}
	}

	context.font = `700 ${tile * 0.6}px system-ui`;
	context.textAlign = "center";
	context.textBaseline = "middle";
	for (const [index, area] of sketch.notes.entries()) {
		const color = tab === "sketch" && index === chosenNote ? WHITE : NOTE_COLOR;
		paintCells(context, [area], NOTE_COLOR);
		outline(context, area, color, 2);
		context.fillStyle = "#0d1a35";
		context.fillText(String(index + 1), (area.column + 0.5) * tile, (area.row + 0.55) * tile);
	}
}

/** What the pointer is about to do. */
function drawPointer(context: Context): void {
	const thing = selectedThing();
	const chosenLight = selected?.kind === "light" ? map.lighting?.lights[selected.index] : null;
	if (tab === "things" && thing) outline(context, thing.entry, WHITE);
	if (tab === "lights" && chosenLight) outline(context, chosenLight, WHITE);
	if (stroke && (stroke.kind === "mark" || ((stroke.kind === "paint" || stroke.kind === "sketch") && stroke.shape))) return outline(context, rectangleOf(stroke.from, stroke.to), WHITE);
	if (!pointer) return;

	if (tab === "tiles" && !stroke && tool === "stamp" && choice.stamp && !checked("random")) {
		const { columns, rows, frames } = choice.stamp;
		const { column, row } = pointer;
		context.globalAlpha = 0.65;
		frames.forEach((frame, i) => frame !== EMPTY && drawFrame(context, frame, column + (i % columns), row + Math.floor(i / columns)));
		context.globalAlpha = 1;
		return outline(context, { ...pointer, columns, rows }, WHITE, 1);
	}
	if (tab === "sketch" && !stroke && brush && pen > 1) {
		const reach = Math.floor(pen / 2);
		return outline(context, { column: pointer.column - reach, row: pointer.row - reach, columns: pen, rows: pen }, WHITE, 1);
	}
	outline(context, pointer, "#ffffffb0", 1);
}

function drawMap() {
	const context = contextOf(mapCanvas);
	context.imageSmoothingEnabled = false;
	context.fillStyle = map.background ?? "#000";
	context.fillRect(0, 0, context.canvas.width, context.canvas.height);
	drawTiles(context);
	if (checked("units")) for (const placement of current("deployments").units.toSorted((a, b) => a.row - b.row)) drawUnit(context, placement);
	if (checked("light")) drawLight(context);
	drawSigns(context);
	drawPointer(context);
}

/** The time the art moves by; it stands still while "Animate" is off. */
let clock = 0;
let last: number | null = null;
function tick(now: number) {
	if (last !== null && checked("moving")) {
		clock += now - last;
		drawMap();
	}
	last = now;
	requestAnimationFrame(tick);
}

// --- Working on the map ---

/** The tile under the mouse, the stroke that is being drawn, and what the next click on the map does if it is not the usual. */
let pointer: DeploymentSlot | null = null;
/** Tiles are painted, a thing or light is moved, or a rectangle is marked for `act`. */
type Stroke =
	| { kind: "paint"; before: Documents["maps"]; from: DeploymentSlot; to: DeploymentSlot; shape: boolean; touched: Set<string> }
	| { kind: "move"; path: string; before: unknown; to: DeploymentSlot; move: (place: DeploymentSlot) => void }
	| { kind: "sketch"; path: string; before: Documents["sketches"]; from: DeploymentSlot; to: DeploymentSlot; shape: boolean; letter: string }
	| { kind: "mark"; from: DeploymentSlot; to: DeploymentSlot; act: (area: GridArea) => void };
let stroke: Stroke | null = null;
type NextClick = { hint: string } & ({ drag: true; act: (area: GridArea) => void } | { drag: false; act: (place: DeploymentSlot) => void });
let nextClick: NextClick | null = null;
let tool = "stamp";
/** What is painted with: a `stamp`, the `family` of a terrain, or the style of a `house`. */
interface Choice {
	stamp?: Stamp;
	family?: string;
	house?: string;
}
let choice: Choice = {};
let activeLayer = 0;
/** Names of the layers that are not shown. Only the editor hides them, the game does not. */
const hiddenLayers = new Set<string>();

const rectangleOf = (a: DeploymentSlot, b: DeploymentSlot): GridArea => ({
	column: Math.min(a.column, b.column),
	row: Math.min(a.row, b.row),
	columns: Math.abs(a.column - b.column) + 1,
	rows: Math.abs(a.row - b.row) + 1
});
const same = (a: DeploymentSlot | null, b: DeploymentSlot | null) => a?.column === b?.column && a?.row === b?.row;

function placeUnder(event: MouseEvent): DeploymentSlot {
	const box = mapCanvas.getBoundingClientRect();
	const column = Math.floor(((event.clientX - box.left) / box.width) * map.columns);
	const row = Math.floor(((event.clientY - box.top) / box.height) * map.rows);
	return { column: Math.max(0, Math.min(map.columns - 1, column)), row: Math.max(0, Math.min(map.rows - 1, row)) };
}

/** The tiles on the way from one place to another, so that a fast stroke has no gaps. */
function wayBetween(from: DeploymentSlot, to: DeploymentSlot): DeploymentSlot[] {
	const steps = Math.max(Math.abs(to.column - from.column), Math.abs(to.row - from.row), 1);
	return Array.from({ length: steps }, (_, i) => ({
		column: Math.round(from.column + ((to.column - from.column) * (i + 1)) / steps),
		row: Math.round(from.row + ((to.row - from.row) * (i + 1)) / steps)
	}));
}

const cellsOf = ({ column, row, columns, rows }: GridArea) => Array.from({ length: columns * rows }, (_, i): Cell => [column + (i % columns), row + Math.floor(i / columns)]);

/** Paints cells of a map with the chosen tiles; a stamp repeats from `origin` on. */
function paint(target: Tiles, cells: Cell[], origin: Cell) {
	if (choice.family) placeTerrain(target, book, activeLayer, choice.family, cells);
	else if (choice.stamp) placeStamp(target, activeLayer, choice.stamp, cells, origin, checked("random"));
}

function startStroke(place: DeploymentSlot) {
	const before = current("maps");
	const started: Stroke = { kind: "paint", before, from: place, to: place, shape: tool !== "erase" && (Boolean(choice.house) || tool === "rectangle"), touched: new Set() };
	stroke = started;
	storedAt(pathOf("maps")).data = structuredClone(before);
	continueStroke(started, place, true);
}

function continueStroke(stroke: Extract<Stroke, { kind: "paint" }>, place: DeploymentSlot, first = false) {
	const { before, shape, touched, from, to } = stroke;
	stroke.to = place;

	if (shape) {
		const target = structuredClone(before);
		const area = rectangleOf(from, place);
		if (!choice.house) paint(target, cellsOf(area), [area.column, area.row]);
		else if (area.columns >= SMALLEST_HOUSE.columns && area.rows >= SMALLEST_HOUSE.rows) placeHouse(target, book, activeLayer, choice.house, area);
		storedAt(pathOf("maps")).data = target;
	} else {
		const target = current("maps");
		const { columns, rows } = (tool === "stamp" && !checked("random") && choice.stamp) || { columns: 1, rows: 1 };
		for (const { column, row } of first ? [place] : wayBetween(to, place)) {
			// A stamp is not put onto itself while the mouse moves on.
			const cells = cellsOf({ column, row, columns, rows });
			if (cells.some(([x, y]) => touched.has(tileKey(x, y)))) continue;
			for (const [x, y] of cells) touched.add(tileKey(x, y));
			if (tool === "erase") eraseCells(target, book, activeLayer, cells, choice.family);
			else paint(target, cells, [column, row]);
		}
	}
	settleMap(current("maps"), book);
	refresh(false);
}

function endStroke(path: string, before: unknown) {
	stroke = null;
	remember(path, before);
	refresh();
}

function pressTiles(place: DeploymentSlot, event: MouseEvent): void {
	// As in Tiled, the right button takes tiles from the map.
	if (event.button === 2) {
		stroke = {
			kind: "mark",
			from: place,
			to: place,
			act: (area) => {
				const stamp = stampFrom(map, activeLayer, area);
				if (stamp.frames.every((frame) => frame === EMPTY)) return report(`Nothing lies there on the layer ${map.layers[activeLayer].name}`);
				choose({ stamp });
			}
		};
		return;
	}
	if (tool === "erase") return startStroke(place);
	if (!choice.stamp && !choice.family && !choice.house) return report("Choose tiles on the right first");
	if (tool !== "fill" || choice.house) return startStroke(place);
	change("maps", (target) => {
		paint(target, connectedCells(target, book, activeLayer, place.column, place.row), [place.column, place.row]);
		settleMap(target, book);
	});
}

/** Draws on the sketch, or marks a place for a note. */
function pressSketch(place: DeploymentSlot, event: MouseEvent) {
	const under = noteAt(current("sketches"), place.column, place.row);
	if (!brush && event.button !== 2) {
		stroke = { kind: "mark", from: place, to: place, act: (area) => (under >= 0 && area.columns * area.rows === 1 ? chooseNote(under) : addNote(area)) };
		return;
	}
	const path = pathOf("sketches");
	const before = current("sketches");
	const started: Stroke = { kind: "sketch", path, before, from: place, to: place, shape: pen === 0, letter: event.button === 2 ? NOTHING : brush };
	stroke = started;
	storedAt(path).data = structuredClone(before);
	continueSketch(started, place, true);
}

function continueSketch(stroke: Extract<Stroke, { kind: "sketch" }>, place: DeploymentSlot, first = false) {
	const { path, before, from, to, shape, letter } = stroke;
	stroke.to = place;
	const target = shape ? structuredClone(before) : current("sketches");
	const way = first ? [place] : wayBetween(to, place);
	drawSketch(target, map, shape ? cellsOf(rectangleOf(from, place)) : way.flatMap(({ column, row }) => underPen(column, row, pen)), letter);
	storedAt(path).data = target;
	refresh(false);
}

function addNote(area: GridArea) {
	chosenNote = current("sketches").notes.length;
	change("sketches", ({ notes }) => notes.push({ ...area, text: "" }));
	byId("note-text").focus();
}

function chooseNote(index: number) {
	chosenNote = index;
	refresh();
}

/** Begins to drag an entry of a document. */
function startMove<F extends Folder>(folder: F, entryOf: (document: Documents[F]) => DeploymentSlot | undefined, place: DeploymentSlot) {
	const before = current(folder);
	const moved = structuredClone(before);
	storedAt(pathOf(folder)).data = moved;
	stroke = { kind: "move", path: pathOf(folder), before, to: place, move: (to) => Object.assign(entryOf(moved) ?? {}, to) };
}

function pressThings(place: DeploymentSlot) {
	const under = things().filter(({ entry }) => same(entry, place));
	// Another click on the same place reaches what lies below.
	const at = under.findIndex(({ kind, index }) => kind === selected?.kind && index === selected.index);
	const thing: Thing | undefined = under[(at + 1) % under.length];
	selected = thing ? { kind: thing.kind, index: thing.index } : null;
	refresh();
	if (!thing) return;

	startMove(THINGS[thing.kind].document, (document) => entriesOf(thing.kind, document)[thing.index], place);
}

function pressLights(place: DeploymentSlot) {
	const lights = map.lighting?.lights ?? [];
	const index = lights.findLastIndex(({ column, row }) => Math.round(column) === place.column && Math.round(row) === place.row);
	if (index < 0) {
		const { radius = 3.2, color = "#ffc46e", strength = 0.55, flicker } = (selected?.kind === "light" && lights[selected.index]) || {};
		selected = { kind: "light", index: lights.length };
		change("maps", (target) => {
			target.lighting ??= { ambient: WHITE, lights: [] };
			target.lighting.lights.push({ ...place, radius, color, strength, ...(flicker && { flicker }) });
		});
		return;
	}
	selected = { kind: "light", index };
	refresh();
	startMove("maps", ({ lighting }) => lighting?.lights[index], place);
}

mapCanvas.onpointerdown = (event) => {
	if (stroke || event.button === 1) return;
	const place = placeUnder(event);
	event.preventDefault();
	leaveField();
	mapCanvas.setPointerCapture(event.pointerId);

	if (nextClick) {
		const asked = nextClick;
		if (asked.drag) stroke = { kind: "mark", from: place, to: place, act: asked.act };
		else {
			nextClick = null;
			asked.act(place);
		}
		return;
	}
	if (tab === "sketch") pressSketch(place, event);
	else if (tab === "tiles") pressTiles(place, event);
	else if (event.button === 0 && tab === "things") pressThings(place);
	else if (event.button === 0 && tab === "lights") pressLights(place);
};

mapCanvas.onpointermove = (event) => {
	const place = placeUnder(event);
	if (same(place, pointer) && !stroke) return;
	pointer = place;
	showUnder();
	if (stroke && !same(place, stroke.to)) {
		if (stroke.kind === "paint") continueStroke(stroke, place);
		else if (stroke.kind === "sketch") continueSketch(stroke, place);
		else {
			stroke.to = place;
			if (stroke.kind === "move") {
				stroke.move(place);
				refresh(false);
			}
		}
	}
	drawMap();
};

mapCanvas.onpointerup = mapCanvas.onpointercancel = () => {
	if (!stroke) return;
	if (stroke.kind !== "mark") return endStroke(stroke.kind === "paint" ? pathOf("maps") : stroke.path, stroke.before);
	const { act, from, to } = stroke;
	stroke = null;
	nextClick = null;
	act(rectangleOf(from, to));
};
mapCanvas.onpointerleave = () => {
	pointer = null;
	showUnder();
	drawMap();
};
mapCanvas.oncontextmenu = (event) => event.preventDefault();

/** A field hands its value over when it is left. */
function leaveField() {
	if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
}

/** Says what lies under the mouse. */
function showUnder(): void {
	if (nextClick && !pointer) return byId("under").replaceChildren(nextClick.hint);
	if (!pointer) {
		const legend = (Object.entries(TERRAIN_COLORS) as [TerrainType, string][]).map(([terrain, color]) => {
			const swatch = element("span", { className: "legend" });
			swatch.style.background = color;
			return element("span", {}, swatch, getTerrainProperties(terrain).name);
		});
		return byId("under").replaceChildren(checked("terrain") ? element("div", { className: "row" }, ...legend) : "Point at the map to see what lies there.");
	}
	const { column, row } = pointer;
	const { notes } = current("sketches");
	const note = noteAt(current("sketches"), column, row);
	const drawn = BRUSHES[drawnAt(current("sketches"), column, row)]?.name;
	const terrain = map.terrain[row * map.columns + column];
	const { name, movementCost, defense, avoid } = getTerrainProperties(terrain);
	const effects = isPassable(terrain) ? [`cost ${movementCost}`, defense && `defense +${defense}`, avoid && `avoid +${avoid}`].filter(Boolean).join(", ") : "cannot be entered";
	const standing = things()
		.filter(({ entry }) => same(entry, pointer))
		.map(nameOf);
	const lying = tilesAt(map, book, column, row).map(({ name, layer }) => `${name} (${layer})`);
	const sketched = [note >= 0 && `note ${note + 1}: ${notes[note].text || "no text"}`, drawn && `sketched as ${drawn.toLowerCase()}`].filter(Boolean).join(", ");
	byId("under").replaceChildren(`${sketched && `${sketched} · `}${column}, ${row}: ${name} (${effects}) · ${[...standing, ...lying].join(", ") || "empty"}`);
}

function waitFor(next: NextClick) {
	nextClick = next;
	report(next.hint);
}

const nameOf = (thing: Thing) => (thing.kind === "unit" ? placementId(thing.entry) : thing.kind === "slot" ? "deploy tile" : thing.entry.id);

// --- The panels ---

const text = (content: string) => element("p", { textContent: content, className: "note" });

/** Sets a field, or takes it out when it has no value: the documents leave out what is not needed. */
function put(entry: object, name: string, value: unknown) {
	if (value === undefined || value === "" || value === false || (Array.isArray(value) && !value.length)) Reflect.deleteProperty(entry, name);
	else Reflect.set(entry, name, value);
}

/** Where the level stands in the campaign, or how it gets there. */
function campaignParts(): HTMLElement[] {
	const list = chapters();
	const at = list.findIndex(({ id }) => id === open.battle);
	if (at < 0) {
		const isNew = !storedAt(pathOf("deployments")).saved;
		return [
			text("Only the editor knows this level. In the campaign it is played after the last battle."),
			element("div", { className: "row" }, button("Add to the campaign", addToCampaign), ...(isNew ? [button("Discard", discardDraft)] : []))
		];
	}

	const chapter = list[at];
	const edit = (alter: (chapter: CampaignChapter) => void) => change("campaign", (target) => alter(target.chapters[at]));
	const shift = (by: number) => change("campaign", (target) => target.chapters.splice(at + by, 0, ...target.chapters.splice(at, 1)));
	const earlier = button("Earlier", () => shift(-1));
	const later = button("Later", () => shift(1));
	earlier.disabled = at === 0;
	later.disabled = at === list.length - 1;
	return [
		fields([
			{ label: "Title in German", type: "text", value: chapter.title.de ?? "", wide: true, set: (value) => edit(({ title }) => (title.de = value)) },
			{ label: "Title in English", type: "text", value: chapter.title.en ?? "", wide: true, set: (value) => edit(({ title }) => (title.en = value)) },
			{ label: "Same chapter as the one before", type: "checkbox", value: chapter.continues ?? false, set: (value) => edit((target) => put(target, "continues", value)) },
			{ label: "Prologue, nobody falls for good", type: "checkbox", value: chapter.prologue ?? false, set: (value) => edit((target) => put(target, "prologue", value)) }
		]),
		element(
			"div",
			{ className: "row" },
			earlier,
			later,
			button("Take out of the campaign", () => change("campaign", (target) => target.chapters.splice(at, 1)))
		)
	];
}

function addToCampaign() {
	const { battle, map } = open;
	const title = battle.replaceAll("-", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
	change("campaign", (target) => target.chapters.push({ id: battle, title: { de: title, en: title }, map }));
}

/** Forgets a level that was never saved. */
function discardDraft() {
	const { battle, map } = open;
	const mapPath = pathOf("maps");
	for (const path of [...Object.keys(newLevel(battle, map)), pathOf("sketches")]) documents.delete(path);
	if (!storedAt(mapPath).saved && !levels().some((level) => level.map === map)) documents.delete(mapPath);
	// The steps so far may name what is gone.
	past.length = future.length = 0;
	openLevel(levels()[0].battle);
}

function showLevel() {
	const { columns, rows } = map;
	const { wiki } = contentOf<{ wiki?: string }>(pathOf("maps"));
	const size = { columns, rows };
	const mapParts = [
		text(`${open.map}${wiki ? `, wiki/${wiki}` : ""}`),
		fields([
			{ label: "Columns", type: "number", value: columns, min: 1, set: (value) => (size.columns = value ?? 0) },
			{ label: "Rows", type: "number", value: rows, min: 1, set: (value) => (size.rows = value ?? 0) }
		]),
		button("Change size", () => {
			if (!Object.values(size).every((length) => Number.isInteger(length) && length > 0 && length <= 200)) return report("A map has 1 to 200 columns and rows", true);
			change("maps", (target) => {
				resizeMap(target, size.columns, size.rows);
				settleMap(target, book);
			});
		}),
		text("Grows and shrinks at the right and lower edge.")
	];

	const others = levels().filter(({ battle, map }) => map === open.map && battle !== open.battle);
	if (others.length) mapParts.push(text(`Also the map of ${others.map(({ battle }) => battle).join(", ")}: a change shows there too.`));

	const { objective = { win: "rout" }, area = [], preparations, capacity, units } = current("deployments");
	const edit = (name: string) => (value: unknown) => change("deployments", (target) => put(target, name, value));
	const editObjective = (name: string) => (value: unknown) =>
		change("deployments", (target) => {
			target.objective ??= { win: "rout" };
			put(target.objective, name, value);
			// What only the condition before needed goes with it.
			if (name === "win" && value !== "seize") for (const key of ["column", "row"]) put(target.objective, key, undefined);
			if (name === "win" && value !== "defeat" && value !== "chain") delete target.objective.target;
		});
	const ids = units.map(placementId);
	const { win } = objective;
	const target: Field[] = ["defeat", "chain"].includes(win) ? [{ label: "Target", type: "choice", options: ["", ...ids], value: objective.target ?? "", set: editObjective("target") }] : [];

	const objectiveParts: HTMLElement[] = [
		fields([
			{ label: "Won by", type: "choice", options: ["rout", "seize", "defeat", "chain"], value: win, set: editObjective("win") },
			...target,
			{ label: "Must still stand", type: "number", min: 1, value: objective.atLeast, set: editObjective("atLeast") },
			{
				label: "Must not fall, ids with commas",
				type: "text",
				value: (objective.protect ?? []).join(", "),
				wide: true,
				set: (value) =>
					editObjective("protect")(
						value
							.split(",")
							.map((id) => id.trim())
							.filter(Boolean)
					)
			}
		])
	];
	if (win === "seize") {
		objectiveParts.push(
			button(objective.column === undefined ? "Choose the tile to seize" : `Tile to seize: ${objective.column}, ${objective.row}`, () =>
				waitFor({ hint: "Click on the tile to seize", drag: false, act: (place) => change("deployments", (target) => (target.objective = { win, ...target.objective, ...place })) })
			)
		);
	}
	const battleParts = [
		fields([
			{ label: "Units at most", type: "number", min: 1, value: capacity, set: edit("capacity") },
			{
				label: "With preparations",
				type: "checkbox",
				value: preparations !== false,
				set: (value) => change("deployments", (target) => (value ? delete target.preparations : (target.preparations = false)))
			}
		])
	];
	const areaParts = [
		text(area.length ? "The battle is fought on these rectangles, the rest is backdrop." : "The battle is fought on the whole map."),
		...area.map((part, index) =>
			element(
				"div",
				{ className: "row" },
				`${part.column}, ${part.row}: ${part.columns} × ${part.rows}`,
				button("Remove", () => edit("area")(area.filter((_, other) => other !== index)))
			)
		),
		button("Add a rectangle", () => waitFor({ hint: "Drag a rectangle over the map", drag: true, act: (rectangle) => edit("area")([...area, rectangle]) }))
	];
	byId("level").replaceChildren(
		section("campaign", chapterById(contentOf(CAMPAIGN), open.battle) ? "Campaign" : "Draft", ...campaignParts()),
		section("map", "Map", ...mapParts),
		section("objective", "Objective", ...objectiveParts),
		section("battle", "Battle", ...battleParts),
		section("area", "Battle area", ...areaParts)
	);
}

const frameName = (frame: number) => book.at.get(frame)?.name ?? "";

/** The fields of each kind of thing that are asked for one by one; all others are in the text below them. */
/** `frame`: a tile is asked for by name, its frame is what is stored. */
type ThingField = FieldShape & { name: string; frame?: boolean };
const FIELDS: { [K in ThingKind]: (entry: ThingEntries[K]) => ThingField[] } = {
	unit: (entry) => [
		{ label: "Id, if not that of the sheet", name: "id", type: "text", value: entry.id ?? "" },
		{ label: "Sheet", name: "unit", type: "choice", value: entry.unit, options: Object.keys(known.units) },
		{ label: "Behaviour", name: "behaviour", type: "choice", value: entry.behaviour ?? "", options: ["", "charge", "hold"] },
		{ label: "Charges from turn", name: "chargeFromTurn", type: "number", value: entry.chargeFromTurn, min: 1 },
		{ label: "Shield", name: "shield", type: "number", value: entry.shield, min: 1 },
		{ label: "HP cannot fall below", name: "hpFloor", type: "number", value: entry.hpFloor, min: 1 },
		{ label: "Must take part", name: "required", type: "checkbox", value: entry.required ?? false },
		{ label: "Only watches", name: "spectator", type: "checkbox", value: entry.spectator ?? false }
	],
	slot: () => [],
	house: (entry) => [
		{ label: "Id", name: "id", type: "text", value: entry.id },
		{ label: "Gives", name: "reward", type: "text", value: entry.reward ?? "", list: "rewards" },
		{ label: "Open door, a tile", name: "openDoor", type: "text", value: frameName(entry.openDoor), list: "tile-names", frame: true, wide: true }
	],
	door: (entry) => [
		{ label: "Id", name: "id", type: "text", value: entry.id },
		{ label: "Open, a tile", name: "openFrame", type: "text", value: frameName(entry.openFrame), list: "tile-names", frame: true }
	],
	chest: (entry) => [
		{ label: "Id", name: "id", type: "text", value: entry.id },
		{ label: "Holds", name: "reward", type: "text", value: entry.reward ?? "", list: "rewards" },
		{ label: "Open, a tile", name: "openFrame", type: "text", value: frameName(entry.openFrame), list: "tile-names", frame: true, wide: true }
	]
};

function thingForm(thing: Thing): HTMLElement[] {
	const { kind, index, entry } = thing;
	const edit = (alter: (entries: ThingEntry[]) => void) => change(THINGS[kind].document, (target) => alter(entriesOf(kind, target)));
	const setOne =
		({ name, frame }: ThingField) =>
		(value: unknown) => {
			const stored = frame ? tileIndex[String(value)]?.index : value;
			if (frame && stored === undefined) return report(`There is no tile "${value}"`, true);
			edit((entries) => put(entries[index], name, stored));
		};

	const own = (FIELDS[kind] as (entry: ThingEntry) => ThingField[])(entry);

	return [
		fields([
			...own.map((field): Field => ({ ...field, set: setOne(field) })),
			{ label: "Column", type: "number", value: entry.column, min: 0, set: (value) => edit((entries) => (entries[index].column = value ?? 0)) },
			{ label: "Row", type: "number", value: entry.row, min: 0, set: (value) => edit((entries) => (entries[index].row = value ?? 0)) }
		]),
		element("h3", { textContent: "Everything as JSON" }),
		...jsonField(
			entry,
			(value) => edit((entries) => (entries[index] = value as ThingEntry)),
			(problem) => report(problem, true)
		),
		button("Delete", deleteSelected)
	];
}

function addThing(kind: ThingKind, unit = "") {
	const act = (place: DeploymentSlot) => {
		const { document } = THINGS[kind];
		const taken = things().flatMap((thing) => (thing.kind === "slot" ? [] : thing.kind === "unit" ? placementId(thing.entry) : thing.entry.id));
		const makers: { [K in ThingKind]: () => ThingEntries[K] } = {
			unit: () => ({ unit, ...(taken.includes(unit) && { id: freeId(unit, taken) }), ...place }),
			slot: () => ({ ...place }),
			house: () => ({ id: freeId("house", taken), ...place, openDoor: tileIndex.inner_wall_dark_passage.index, pages: [{ speaker: { de: "…", en: "…" }, text: { de: "…", en: "…" } }] }),
			door: () => ({ id: freeId("door", taken), ...place, openFrame: tileIndex.inner_wall_dark_passage.index }),
			chest: () => ({ id: freeId("chest", taken), ...place, openFrame: tileIndex.chest_open.index })
		};
		selected = { kind, index: entriesOf(kind, current(document)).length };
		change(document, (target) => entriesOf(kind, target, true).push(makers[kind]()));
	};
	waitFor({ hint: `Click on the map to place ${kind === "unit" ? unit : `the ${kind}`}`, drag: false, act });
}

function showThings() {
	const thing = selectedThing();
	const sheets = element("select", { ariaLabel: "Unit to add" }, ...Object.keys(known.units).map((id) => new Option(id, id)));
	sheets.value = lastSheet;
	sheets.onchange = () => (lastSheet = sheets.value);

	const all = things();
	const isOn = (side: string) => (each: Thing) => each.kind === "unit" && (sideOf(each.entry, sheetOf(each.entry)) ?? "neutral") === side;
	const groups: [string, string, Thing[]][] = [
		["player", "Player", all.filter(isOn("player"))],
		["enemies", "Enemies", all.filter(isOn("enemy"))],
		["bystanders", "Bystanders", all.filter(isOn("neutral"))],
		["slots", "Deploy tiles", all.filter(({ kind }) => kind === "slot")],
		["objects", "Houses, doors and chests", all.filter(({ kind }) => kind === "house" || kind === "door" || kind === "chest")]
	];

	byId("things").replaceChildren(
		section(
			"add",
			"Add",
			element(
				"div",
				{ className: "row" },
				sheets,
				button("Add unit", () => addThing("unit", sheets.value))
			),
			element("div", { className: "row" }, ...(["slot", "house", "door", "chest"] as const).map((kind) => button(`Add ${kind === "slot" ? "deploy tile" : kind}`, () => addThing(kind)))),
			text("The map shows a door or a chest closed: paint that tile under Tiles.")
		),
		thing
			? section("selected", `Selected: ${nameOf(thing)}`, ...thingForm(thing))
			: section("selected", "Selected", text("Nothing. Click on something on the map or below; drag it on the map to move it. Blue is where a unit can walk, red where it can strike.")),
		...groups.filter(([, , members]) => members.length).map(([id, title, members]) => section(id, `${title} (${members.length})`, listOf(members.map((each) => ({ ...each, name: nameOf(each) })))))
	);
}

/** Buttons that select what they name, and bring it into view. */
function listOf(entries: { kind: ThingKind | "light"; index: number; name: string; entry: DeploymentSlot }[]): HTMLElement {
	const rows = entries.map(({ kind, index, name, entry: { column, row } }) => {
		const item = element("button", { type: "button" }, name, element("small", { textContent: `${column}, ${row}` }));
		item.ariaPressed = String(selected?.kind === kind && selected.index === index);
		item.onclick = () => {
			selected = { kind, index };
			refresh();
			showPlace(column, row);
		};
		return item;
	});
	return element("div", { className: "list" }, ...rows);
}

function showPlace(column: number, row: number) {
	const view = byId("viewport");
	const size = mapCanvas.clientWidth / map.columns;
	view.scrollTo({ left: (column + 0.5) * size - view.clientWidth / 2, top: (row + 0.5) * size - view.clientHeight / 2 });
}
let lastSheet = Object.keys(known.units)[0];

function showLights() {
	const { ambient = WHITE, lights = [] } = map.lighting ?? {};
	const chosen = selected?.kind === "light" ? lights[selected.index] : null;
	const index = selected?.index ?? 0;
	const edit = (name: string) => (value: unknown) => change("maps", ({ lighting }) => lighting && put(lighting.lights[index], name, value));
	const parts: HTMLElement[] = [
		section(
			"ambient",
			"Light of the whole map",
			fields([
				{
					label: "The colour everything stands in",
					type: "color",
					value: ambient,
					wide: true,
					set: (value) => change("maps", (target) => (target.lighting = { lights: [], ...target.lighting, ambient: value }))
				}
			])
		)
	];
	if (chosen) {
		parts.push(
			section(
				"light",
				`Selected: light at ${chosen.column}, ${chosen.row}`,
				fields([
					{ label: "Colour", type: "color", value: chosen.color, set: edit("color") },
					{ label: "Radius in tiles", type: "number", min: 0.1, step: 0.1, value: chosen.radius, set: edit("radius") },
					{ label: "Strength, 1 is full", type: "number", min: 0, step: 0.05, value: chosen.strength, set: edit("strength") },
					{ label: "Flicker, 0 to 1", type: "number", min: 0, max: 1, step: 0.05, value: chosen.flicker, set: (value) => edit("flicker")(value || undefined) }
				]),
				button("Delete", deleteSelected)
			)
		);
	}
	parts.push(
		section(
			"lights",
			`Lights (${lights.length})`,
			text("Click on a free tile to add a light, drag one to move it."),
			listOf(lights.map((entry, each) => ({ kind: "light", index: each, name: entry.color, entry })))
		)
	);
	byId("lights").replaceChildren(...parts);
}

function deleteSelected(): void {
	if (!selected) return;
	const { kind, index } = selected;
	selected = null;
	if (kind === "light") return change("maps", ({ lighting }) => lighting?.lights.splice(index, 1));
	const { document, list } = THINGS[kind];
	change(document, (target) => {
		const entries = entriesOf(kind, target);
		entries.splice(index, 1);
		if (kind === "slot") put(target, list, entries);
	});
}

/** Shows the open tab. */
function showPanels() {
	for (const each of buttonsIn("tabs")) {
		const name = each.dataset.tab ?? "";
		each.ariaSelected = String(name === tab);
		byId(name).hidden = name !== tab;
	}
	if (tab === "sketch") showSketch();
	if (tab === "level") showLevel();
	if (tab === "tiles") showLayers();
	if (tab === "things") showThings();
	if (tab === "lights") showLights();
}

function chooseTab(name = "level") {
	tab = name;
	selected = null;
	nextClick = null;
	refresh();
}

// --- The sketch ---

/** The letter that is drawn with. Empty while notes are placed. */
let brush = "f";
/** Thickness of the pen in tiles, 0 for rectangles. */
let pen = 3;
let chosenNote = -1;

/** A sketch is there for every open level; it becomes a file only once something is in it. */
function ensureSketch() {
	const path = pathOf("sketches");
	const data = emptySketch();
	if (!documents.has(path)) documents.set(path, { version: "", data, saved: JSON.stringify(data) });
}

/** The panel is part of the page and only filled here, so that a click still arrives after a text was changed. */
function showSketch() {
	const { idea, notes } = current("sketches");
	const chosen = notes[chosenNote];
	byId<HTMLTextAreaElement>("idea").value = idea;
	byId("note").hidden = !chosen;
	byId<HTMLTextAreaElement>("note-text").value = chosen?.text ?? "";
	byId("note-add").ariaPressed = String(!brush);
	for (const each of buttonsIn("brushes")) each.ariaPressed = String(each.dataset.brush === brush);
	for (const each of buttonsIn("pens")) each.ariaPressed = String(Boolean(brush) && Number(each.dataset.pen) === pen);

	const list = byId("notes");
	while (list.children.length > notes.length) list.lastElementChild?.remove();
	while (list.children.length < notes.length) {
		const index = list.children.length;
		list.append(
			button("", () => {
				chooseNote(index);
				showPlace(current("sketches").notes[index].column, current("sketches").notes[index].row);
			})
		);
	}
	for (const [index, item] of buttonsIn("notes").entries()) {
		item.textContent = `${index + 1}. ${notes[index].text || "no text yet"}`;
		item.ariaPressed = String(index === chosenNote);
	}
}

function chooseBrush(letter: string) {
	brush = letter;
	showSketch();
	drawMap();
}

function deleteNote() {
	const index = chosenNote;
	if (!current("sketches").notes[index]) return;
	chosenNote = -1;
	change("sketches", ({ notes }) => notes.splice(index, 1));
}

async function copySketch() {
	const units = current("deployments").units.map((placement) => ({ ...placement, id: placementId(placement), side: sideOf(placement, sheetOf(placement)) ?? "unknown" }));
	const isUnsaved = (["sketches", "deployments", "maps"] as const).some((folder) => isChanged(storedAt(pathOf(folder))));
	const content = sketchText(current("sketches"), { battle: open.battle, map: open.map, columns: map.columns, rows: map.rows, units, isUnsaved });
	const field = byId<HTMLTextAreaElement>("copied");
	try {
		await navigator.clipboard.writeText(content);
		field.hidden = true;
		byId("copy").textContent = "Copied";
	} catch {
		Object.assign(field, { value: content, hidden: false }).select();
		byId("copy").textContent = "Selected below";
	}
	setTimeout(() => (byId("copy").textContent = "Copy for Claude"), 2000);
}

byId("brushes").replaceChildren(
	...[...Object.entries(BRUSHES), [NOTHING, { name: "Erase", color: "transparent" }] as const].map(([letter, { name, color }]) => {
		const swatch = element("span", { className: "legend" });
		swatch.style.background = color;
		const item = element("button", { type: "button", onclick: () => chooseBrush(letter) }, swatch, name);
		item.dataset.brush = letter;
		return item;
	})
);
for (const each of buttonsIn("pens")) {
	each.onclick = () => {
		pen = Number(each.dataset.pen);
		chooseBrush(brush || "f");
	};
}
byId("note-add").onclick = () => {
	chooseBrush("");
	report("Click on the map or drag a rectangle where the note belongs");
};
byId("idea").onchange = () => change("sketches", (target) => (target.idea = byId<HTMLTextAreaElement>("idea").value.trim()));
byId("note-text").onchange = () =>
	change("sketches", ({ notes }) => {
		if (notes[chosenNote]) notes[chosenNote].text = byId<HTMLTextAreaElement>("note-text").value.trim();
	});
byId("note-delete").onclick = deleteNote;
byId("copy").onclick = copySketch;

// --- Layers ---

/** The list of layers, the topmost first. */
function showLayers() {
	const rows = map.layers.map(({ name }, layer) => {
		const shown = element("input", { type: "checkbox", checked: !hiddenLayers.has(name), title: "Show", ariaLabel: `Show ${name}` });
		shown.onchange = () => {
			hiddenLayers[shown.checked ? "delete" : "add"](name);
			drawMap();
		};
		const select = button(name, () => {
			activeLayer = layer;
			showLayers();
			drawMap();
		});
		select.ariaPressed = String(layer === activeLayer);
		return element("li", {}, shown, select);
	});
	byId("layers").replaceChildren(...rows.reverse());
	input("layer-name").value = map.layers[activeLayer].name;
	buttonOf("layer-up").disabled = activeLayer === map.layers.length - 1;
	buttonOf("layer-down").disabled = activeLayer === 0;
	buttonOf("layer-delete").disabled = map.layers.length === 1;
}

/** Moves the active layer; the layer stays the active one. */
function shiftLayer(by: number) {
	const from = activeLayer;
	activeLayer += by;
	change("maps", (target) => moveLayer(target, from, from + by));
}

byId("layer-add").onclick = () => {
	const below = activeLayer;
	change("maps", (target) => addLayer(target, below));
	activeLayer = below + 1;
	refresh();
	input("layer-name").select();
};
byId("layer-up").onclick = () => shiftLayer(1);
byId("layer-down").onclick = () => shiftLayer(-1);
byId("layer-delete").onclick = () => {
	const layer = activeLayer;
	activeLayer = Math.max(0, layer - 1);
	change("maps", (target) => {
		target.layers.splice(layer, 1);
		settleMap(target, book);
	});
};
byId("layer-name").onchange = () => {
	const wanted = input("layer-name").value.trim();
	const before = map.layers[activeLayer].name;
	if (!wanted) return showLayers();
	const name = layerName(map, wanted, activeLayer);
	if (hiddenLayers.delete(before)) hiddenLayers.add(name);
	change("maps", (target) => (target.layers[activeLayer].name = name));
};

// --- Choosing tiles ---

function chooseTool(name = "stamp") {
	tool = name;
	for (const each of buttonsIn("tools")) each.ariaPressed = String(each.dataset.tool === name);
}

/** The rectangle of the tileset that is marked, or null when the stamp came from elsewhere. */
let marked: GridArea | null = null;

function choose(next: Choice, area: GridArea | null = null) {
	choice = next;
	marked = area;
	if (tool === "erase" || (next.house && tool === "fill")) chooseTool("stamp");
	for (const each of document.querySelectorAll<HTMLElement>("[data-choice]")) each.ariaPressed = String(each.dataset.choice === (next.family ?? next.house));
	drawTileset();
	drawMap();
	const { stamp, family, house } = next;
	const names = [...new Set((stamp?.frames ?? []).flatMap((frame) => book.at.get(frame)?.name ?? []))];
	byId("chosen").textContent = family
		? `Terrain ${family}: its edges join`
		: house
			? `House ${house}: drag a rectangle of at least ${SMALLEST_HOUSE.columns} × ${SMALLEST_HOUSE.rows}`
			: `${stamp?.columns} × ${stamp?.rows}: ${names.slice(0, 4).join(", ")}${names.length > 4 ? ", …" : ""}`;
}

/** Takes a rectangle of the tileset as the stamp. */
function chooseTiles(area: GridArea) {
	const frames = cellsOf(area).map(([column, row]) => {
		const frame = row * ATLAS.columns + column;
		return drawnFrames.has(frame) ? (firstPictures.get(frame) ?? frame) : EMPTY;
	});
	if (frames.some((frame) => frame !== EMPTY)) choose({ stamp: { columns: area.columns, rows: area.rows, frames } }, area);
}

/** The place of a named tile or object in the tileset. */
function areaOf(name: string): GridArea {
	const { index, width, height } = tileIndex[name];
	return { column: index % ATLAS.columns, row: Math.floor(index / ATLAS.columns), columns: width, rows: height };
}

const sheet = byId<HTMLCanvasElement>("tileset");
Object.assign(sheet, { width: atlas.naturalWidth, height: atlas.naturalHeight });
/** The corners of the rectangle that is being drawn over the tileset. */
let marking: [DeploymentSlot, DeploymentSlot] | null = null;

function drawTileset() {
	const context = contextOf(sheet);
	context.clearRect(0, 0, sheet.width, sheet.height);
	context.drawImage(atlas, 0, 0);
	context.fillStyle = "#00000040";
	for (let x = 1; x < ATLAS.columns; x++) context.fillRect(x * TILE, 0, 1, sheet.height);
	for (let y = 1; y < ATLAS.rows; y++) context.fillRect(0, y * TILE, sheet.width, 1);
	const area = marking ? rectangleOf(...marking) : marked;
	if (!area) return;
	context.fillStyle = "#4f8cff66";
	context.fillRect(area.column * TILE, area.row * TILE, area.columns * TILE, area.rows * TILE);
	context.strokeStyle = WHITE;
	context.lineWidth = 2;
	context.strokeRect(area.column * TILE + 1, area.row * TILE + 1, area.columns * TILE - 2, area.rows * TILE - 2);
}

function tileUnder(event: MouseEvent): DeploymentSlot {
	const box = sheet.getBoundingClientRect();
	const clamp = (value: number, length: number) => Math.max(0, Math.min(length - 1, Math.floor(value * length)));
	return { column: clamp((event.clientX - box.left) / box.width, ATLAS.columns), row: clamp((event.clientY - box.top) / box.height, ATLAS.rows) };
}

sheet.onpointerdown = (event) => {
	if (event.button !== 0) return;
	event.preventDefault();
	leaveField();
	sheet.setPointerCapture(event.pointerId);
	marking = [tileUnder(event), tileUnder(event)];
	drawTileset();
};
sheet.onpointermove = (event) => {
	const place = tileUnder(event);
	const frame = place.row * ATLAS.columns + place.column;
	const { name } = book.at.get(firstPictures.get(frame) ?? frame) ?? {};
	sheet.title = name ? `${name}, ${terrainOfFrames[firstPictures.get(frame) ?? frame] ?? "terrain of what lies below"}` : "";
	if (!marking || same(place, marking[1])) return;
	marking[1] = place;
	drawTileset();
};
sheet.onpointerup = sheet.onpointercancel = () => {
	if (!marking) return;
	const area = rectangleOf(...marking);
	marking = null;
	chooseTiles(area);
	drawTileset();
};
// A double click takes the whole object a tile belongs to.
sheet.ondblclick = (event) => {
	const { column, row } = tileUnder(event);
	const tile = book.at.get(row * ATLAS.columns + column);
	if (tile) chooseTiles(areaOf(tile.name));
};

function sizeTileset() {
	sheet.style.width = `${atlas.naturalWidth * Number(select("tileset-zoom").value)}px`;
}

function findTile(): void {
	const wanted = input("search").value.trim().toLowerCase();
	const names = Object.keys(tileIndex);
	const name = tileIndex[wanted] ? wanted : (names.find((each) => each.startsWith(wanted)) ?? names.find((each) => each.includes(wanted)));
	if (!wanted) return;
	if (!name) return report(`There is no tile "${wanted}"`, true);
	const area = areaOf(name);
	const size = TILE * Number(select("tileset-zoom").value);
	showSource("tileset");
	chooseTiles(area);
	byId("tileset-view").scrollTo({ left: (area.column - 3) * size, top: (area.row - 3) * size });
}

/** Shows the tileset, the terrains or the houses to choose from. */
function showSource(name = "tileset") {
	for (const each of buttonsIn("sources")) {
		each.ariaSelected = String(each.dataset.source === name);
		byId(`${each.dataset.source}-view`).hidden = each.dataset.source !== name;
	}
}

/** A button with a small picture for something that puts its tiles together by itself. */
function sampleButton(label: string, next: Choice, columns: number, rows: number, fill: (sample: Tiles) => void): HTMLButtonElement {
	const sample: Tiles = { columns, rows, layers: [{ name: "sample", tiles: new Array(columns * rows).fill(EMPTY) }] };
	fill(sample);
	const canvas = canvasOf(columns * TILE, rows * TILE);
	sample.layers[0].tiles.forEach((frame, i) => frame !== EMPTY && drawFrame(contextOf(canvas), frame, i % columns, Math.floor(i / columns)));
	const item = element("button", { type: "button", onclick: () => choose(next) }, canvas, label);
	item.dataset.choice = label;
	return item;
}

function showSamples() {
	const groups = [...new Set(Object.values(tileIndex).map(({ group }) => group))];
	const namesOf = (pattern: RegExp) => groups.flatMap((group) => group.match(pattern)?.[1] ?? []);
	const inner = cellsOf({ column: 1, row: 1, columns: 3, rows: 2 });
	byId("terrains-view").replaceChildren(...namesOf(/^(?:auto|line)_(.+)$/).map((family) => sampleButton(family, { family }, 5, 4, (sample) => placeTerrain(sample, book, 0, family, inner))));
	byId("houses-view").replaceChildren(
		...namesOf(/^house_(.+)$/).map((house) => sampleButton(house, { house }, 5, 4, (sample) => placeHouse(sample, book, 0, house, { column: 0, row: 0, columns: 5, rows: 4 })))
	);
}

// --- Levels ---

/** The list on the left: the campaign by its chapters, then the drafts. */
function showLevels() {
	const campaign = contentOf<Documents["campaign"]>(CAMPAIGN);
	const groups = new Map<string, HTMLElement[]>();
	const add = (heading: string, { battle }: LevelPlace, note: string) => {
		const item = element("button", { type: "button", onclick: () => openLevel(battle) }, battle, element("small", { textContent: note }));
		item.ariaPressed = String(battle === open.battle);
		groups.set(heading, [...(groups.get(heading) ?? []), item]);
	};
	for (const level of played()) add(`Chapter ${chapterNumber(campaign, level.battle)}`, level, chapterById(campaign, level.battle)?.title.en ?? "");
	for (const level of drafts()) add("Drafts", level, "not in the game");
	byId("battles").replaceChildren(...[...groups].flatMap(([heading, items]) => [element("h3", { textContent: heading }), element("div", { className: "list" }, ...items)]));
}

const dialog = byId<HTMLDialogElement>("new-level");
const grounds = groundsOf(tileIndex);

/** Shows the fields that belong to the chosen kind of map. */
function showNewFields() {
	for (const each of dialog.querySelectorAll<HTMLElement>("[data-for]")) each.hidden = !each.dataset.for?.split(" ").includes(select("new-kind").value);
}

function askForLevel() {
	const maps = namesIn("maps", "tilemap").filter((name) => contentOf<Documents["maps"]>(`maps/${name}.tilemap.json`).tileset === "vigilans-24");
	select("new-map").replaceChildren(...maps.map((name) => new Option(name, name, false, name === open.map)));
	input("new-id").value = "";
	byId("new-problem").textContent = "";
	showNewFields();
	dialog.showModal();
}

/** Makes the documents of a new level. Like every change, they become files when they are saved. */
function createLevel(): void {
	const complain = (problem: string) => void (byId("new-problem").textContent = problem);
	const battle = input("new-id").value.trim();
	const kind = select("new-kind").value;
	const mapName = kind === "shared" ? select("new-map").value : battle;
	const [columns, rows] = [Number(input("new-columns").value), Number(input("new-rows").value)];

	if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(battle)) return complain("Write the name in lower case with hyphens, such as sarvand-gate.");
	const made = newLevel(battle, mapName);
	if (Object.keys(made).some((path) => documents.has(path))) return complain(`There is a level "${battle}" already.`);
	if (kind !== "shared") {
		const path = `maps/${mapName}.tilemap.json`;
		if (documents.has(path)) return complain(`There is a map "${mapName}" already. Take another name, or use that map.`);
		if (kind === "empty" && ![columns, rows].every((length) => Number.isInteger(length) && length > 0 && length <= 200)) return complain("A map has 1 to 200 columns and rows.");
		made[path] = kind === "empty" ? newMap(book, select("new-ground").value, columns, rows) : copyOfMap(select("new-map").value);
	}

	for (const [path, data] of Object.entries(made)) documents.set(path, { version: "", data, saved: "" });
	dialog.close();
	openLevel(battle);
}

/** A map without the page of the wiki it was drawn for: the copy is another place. */
function copyOfMap(name: string): unknown {
	const copy = structuredClone(contentOf<object>(`maps/${name}.tilemap.json`));
	put(copy, "wiki", undefined);
	return copy;
}

select("new-ground").replaceChildren(...[...grounds.keys()].map((name) => new Option(name)));
select("new-kind").onchange = showNewFields;
byId("new").onclick = askForLevel;
byId("new-cancel").onclick = () => dialog.close();
byId("new-form").onsubmit = (event) => {
	event.preventDefault();
	createLevel();
};

function openLevel(battle: string) {
	const level = levels().find((each) => each.battle === battle) ?? levels()[0];
	open = level;
	ensureSketch();
	chosenNote = -1;
	selected = null;
	nextClick = null;
	pointer = null;
	activeLayer = 0;
	hiddenLayers.clear();
	byId("title").textContent = level.battle;
	history.replaceState(null, "", `#${level.battle}`);
	refresh();
}

byId("rewards").replaceChildren(...Object.keys({ ...known.weapons, ...known.items }).map((id) => new Option(id)));
byId("tile-names").replaceChildren(...Object.keys(tileIndex).map((name) => new Option(name)));

// --- The page ---

for (const each of buttonsIn("tabs")) each.onclick = () => chooseTab(each.dataset.tab);
for (const each of buttonsIn("tools")) each.onclick = () => chooseTool(each.dataset.tool);
for (const each of buttonsIn("sources")) each.onclick = () => showSource(each.dataset.source);
for (const id of ["light", "units", "grid", "highlight", "sketched"]) byId(id).onchange = drawMap;
byId("terrain").onchange = () => {
	showUnder();
	drawMap();
};
byId("zoom").onchange = sizeMap;
byId("search").onchange = findTile;
byId("tileset-zoom").onchange = sizeTileset;
byId("undo").onclick = undo;
byId("redo").onclick = redo;
byId("save").onclick = () => save();
byId("overwrite").onclick = () => save(true);
input("moving").checked = !matchMedia("(prefers-reduced-motion: reduce)").matches;

const TOOL_KEYS: Record<string, string> = { b: "stamp", r: "rectangle", f: "fill", e: "erase" };
addEventListener("keydown", (event) => {
	const key = event.key.toLowerCase();
	const command = event.ctrlKey || event.metaKey;
	if (command && key === "s") {
		event.preventDefault();
		leaveField();
		return save();
	}
	if (stroke || dialog.open || (event.target as Element).matches("input:not([type=checkbox]), textarea, select")) return;
	if (command && (key === "z" || key === "y")) {
		event.preventDefault();
		return key === "y" || event.shiftKey ? redo() : undo();
	}
	if (command || event.altKey) return;
	if (key === "delete") {
		if (tab === "sketch") deleteNote();
		else deleteSelected();
	}
	if (key === "escape") {
		nextClick = null;
		selected = null;
		refresh();
	}
	if (tab === "tiles" && TOOL_KEYS[key]) chooseTool(TOOL_KEYS[key]);
});
addEventListener("beforeunload", (event) => {
	if ([...documents.values()].some(isChanged)) event.preventDefault();
});

/** Opens the level named in the address, or the first one. */
function openAddress() {
	openLevel(decodeURIComponent(location.hash.slice(1)));
}
addEventListener("hashchange", openAddress);

// The edge between the map and the panels can be dragged, for more of the tileset.
byId("edge").onpointerdown = (event) => {
	event.preventDefault();
	byId("edge").setPointerCapture(event.pointerId);
	byId("edge").onpointermove = ({ clientX }) => document.body.style.setProperty("--panels", `${Math.max(340, Math.min(innerWidth - 420, innerWidth - clientX))}px`);
};
byId("edge").onpointerup = byId("edge").onpointercancel = () => (byId("edge").onpointermove = null);

for (const each of document.querySelectorAll<HTMLElement>("#sketch .section, #tiles .section")) foldable(each);
chooseTool("stamp");
showSource("tileset");
showSamples();
sizeTileset();
openAddress();
chooseTiles(areaOf("grass0"));
requestAnimationFrame(tick);
