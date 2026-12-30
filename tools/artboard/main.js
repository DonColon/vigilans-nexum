import { lightLevels, lightPixels } from "../../src/game/lighting/rules/LightMap";
import { animatedFrame, parseTileAnimations } from "../../src/game/map/content/TileAnimations";
import { EMPTY_TILE, parseTileMapDocument } from "../../src/game/map/content/TileMapFormat";
import tileIndex from "../art-generator/tileset/tiled/vigilans-24.index.json";
import { createRequests } from "../soundboard/requests.js";
import { compose } from "../unit-builder/compose.js";
import { tileCards, unitCards } from "./catalog.js";
import { CAST, GROUNDS, SCENES, WALKERS } from "./scenes.js";

const STORAGE = "vigilans-artboard";
const TILE = 24;
const VIEWS = 4;
const STEPS = 4;
/** Pixels between the foot of a unit and the lower edge of its tile, as in the game's UnitTheme. */
const FOOT_GAP = 3;
/** Row of a sprite sheet for walking left; right is its mirror image. */
const WALK_LEFT = 2;
/** Milliseconds, as in the game. */
const PACE = { step: 190, flicker: 140, walk: 420 };
/** Order of the prepared light maps, as in the game's LightingComponent. */
const FLICKER = [0, 1, 0, 2, 1, 2];

const byId = (id) => document.getElementById(id);
const element = (tag, properties = {}, ...children) => {
	const node = Object.assign(document.createElement(tag), properties);
	node.append(...children);
	return node;
};
const title = (text) => (text[0].toUpperCase() + text.slice(1)).replaceAll("-", " ");
const canvasOf = (width, height) => element("canvas", { width, height });

const loadJson = async (path) => {
	const response = await fetch(path);
	if (!response.ok) throw new Error(`Could not load ${path}`);
	return response.json();
};

const pictures = new Map();
function loadImage(path) {
	if (!pictures.has(path)) {
		const image = new Image();
		image.src = path;
		pictures.set(
			path,
			image.decode().then(
				() => image,
				() => Promise.reject(new Error(`Could not load ${path}`))
			)
		);
	}
	return pictures.get(path);
}

const [atlas, moves, spriteList, modular] = await Promise.all([
	loadImage("./tilesets/vigilans-24.webp"),
	loadJson("./data/tilesets/vigilans-24.animations.json"),
	loadJson("./sprites/sprites.json"),
	loadJson("./sprites/modular/modular.json")
]);
const animations = parseTileAnimations(moves);
const atlasColumns = atlas.naturalWidth / TILE;
const cards = [...unitCards(spriteList, modular), ...tileCards(tileIndex)];
const spriteFrames = new Map(spriteList.sprites.map(({ id, frame }) => [id, frame]));

/** The tile and its card at every place of the atlas, for the click on a map. */
const tileAt = new Map();
for (const card of cards) {
	for (const { name } of card.pieces ?? []) {
		const { index, width, height } = tileIndex[name];
		for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) tileAt.set(index + y * atlasColumns + x, { name, card: card.id });
	}
}

// --- Notes, kept in this browser ---

function readNotes() {
	try {
		return JSON.parse(localStorage.getItem(STORAGE)) ?? {};
	} catch {
		return {};
	}
}

const notes = readNotes();
const isMarked = (id) => notes[id]?.change === true;

function saveNotes() {
	const count = cards.filter(({ id }) => isMarked(id)).length;
	const parts = [count && `${count} to change`, requests.count() && `${requests.count()} new`].filter(Boolean);
	byId("marked").textContent = parts.join(", ") || `${cards.length} cards`;

	try {
		localStorage.setItem(STORAGE, JSON.stringify(notes));
	} catch {
		// Without storage the notes last as long as the page.
	}
}

// --- Drawing ---

function drawTile(context, frame, x, y) {
	context.drawImage(atlas, (frame % atlasColumns) * TILE, Math.floor(frame / atlasColumns) * TILE, TILE, TILE, x * TILE, y * TILE, TILE, TILE);
}

function drawGround(context) {
	const frame = tileIndex[byId("ground").value]?.index;
	context.clearRect(0, 0, context.canvas.width, context.canvas.height);
	if (frame === undefined) return;

	for (let y = 0; y * TILE < context.canvas.height; y++) for (let x = 0; x * TILE < context.canvas.width; x++) drawTile(context, frame, x, y);
}

/** Puts a unit together from its layers, as a sheet laid out like a finished one. */
async function composeSheet(unit, team) {
	const folder = "./sprites/modular";
	const layer = async (group, id) => (id ? { [id]: await loadImage(`${folder}/${group}/${id}.png`) } : {});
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
	const single = canvasOf(size, size).getContext("2d", { willReadFrequently: true });

	for (let row = 0; row < VIEWS; row++) {
		for (let step = 0; step < STEPS; step++) {
			compose(single, modular, { bodies, heads, weapons, mounts, shadows }, { ...unit, team }, row, step);
			sheet.getContext("2d").drawImage(single.canvas, step * size, row * size);
		}
	}
	return sheet;
}

// --- Cards ---

const visible = new Set();
const views = new Map();

function drawCard({ card, canvas, sheet }, time) {
	const context = canvas.getContext("2d");
	drawGround(context);

	if (card.kind === "tile") {
		for (const { name, x, y } of card.pieces) {
			const { index, width, height } = tileIndex[name];
			for (let row = 0; row < height; row++) {
				for (let column = 0; column < width; column++) {
					const frame = index + row * atlasColumns + column;
					drawTile(context, animatedFrame(animations, frame, x + column, y + row, time), x + column, y + row);
				}
			}
		}
	} else if (sheet) {
		const size = canvas.height;
		const step = Math.floor(time / PACE.step) % STEPS;
		for (let row = 0; row < VIEWS; row++) context.drawImage(sheet, step * size, row * size, size, size, row * size, 0, size, size);
	}
}

async function loadSheet(view) {
	const { card } = view;
	const team = byId("team").value;
	if (card.kind !== "unit" || view.team === team || (view.sheet && !card.unit)) return;

	view.team = team;
	try {
		const sheet = await (card.unit ? composeSheet(card.unit, team) : loadImage(`./sprites/${card.id}.png`));
		if (view.team !== team) return;
		view.sheet = sheet;
		drawCard(view, clock);
	} catch (error) {
		view.team = null;
		view.text.textContent = error.message;
	}
}

const observer = new IntersectionObserver(
	(entries) => {
		for (const { target, isIntersecting } of entries) {
			const view = views.get(target.dataset.id);
			visible[isIntersecting ? "add" : "delete"](view);
			if (!isIntersecting) continue;
			loadSheet(view);
			drawCard(view, clock);
		}
	},
	{ rootMargin: "300px" }
);

/** The tile of a card under the pointer. */
function pieceUnder({ card, canvas }, event) {
	const box = canvas.getBoundingClientRect();
	const x = Math.floor(((event.clientX - box.left) / box.width) * card.columns);
	const y = Math.floor(((event.clientY - box.top) / box.height) * card.rows);
	return card.pieces.find(({ name, x: left, y: top }) => x >= left && x < left + tileIndex[name].width && y >= top && y < top + tileIndex[name].height)?.name;
}

function sizeCanvas(canvas) {
	canvas.style.width = `${canvas.width * byId("zoom").value}px`;
}

function cardView(card) {
	const canvas = card.kind === "tile" ? canvasOf(card.columns * TILE, card.rows * TILE) : canvasOf((card.frame ?? modular.frame) * VIEWS, card.frame ?? modular.frame);
	const text = element("p", { textContent: card.description });
	const field = element("input", { type: "text", placeholder: "What should look different?", ariaLabel: `Note on ${card.id}` });
	const change = element("button", { className: "change", textContent: "Change", ariaLabel: `Change ${card.id}` });
	const item = element("li", { id: card.id }, element("b", { textContent: card.id }), element("div", { className: "art" }, canvas), element("div", { className: "row" }, text, change), field);
	const view = { card, canvas, text, item, paces: pacesOf(card), sheet: null, team: null };
	Object.assign(item.dataset, { id: card.id, kind: card.kind, search: `${card.id} ${card.section} ${card.description} ${card.search}`.toLowerCase() });

	const show = () => {
		change.ariaPressed = String(isMarked(card.id));
		field.hidden = !isMarked(card.id);
		field.value = notes[card.id]?.text ?? "";
	};
	const update = (changes) => {
		notes[card.id] = { change: false, text: "", ...notes[card.id], ...changes };
		show();
		saveNotes();
	};

	change.onclick = () => {
		update({ change: !isMarked(card.id) });
		if (isMarked(card.id)) field.focus();
	};
	field.oninput = () => update({ text: field.value });

	if (card.kind === "tile") {
		canvas.onpointermove = (event) => (canvas.title = pieceUnder(view, event) ?? "");
		canvas.onclick = (event) => {
			const name = pieceUnder(view, event);
			if (!name) return;
			const before = notes[card.id]?.text ?? "";
			const named = before.split(/[\s,:]+/).includes(name);
			update({ change: true, text: named ? before : [before.trim(), `${name}: `].filter(Boolean).join(", ") });
			field.focus();
		};
	}

	show();
	sizeCanvas(canvas);
	views.set(card.id, view);
	observer.observe(item);
	return item;
}

let kind = "";

function filterCards() {
	const wanted = byId("search").value.toLowerCase().trim();

	for (const { card, item } of views.values()) {
		const fits = kind === "marked" ? isMarked(card.id) : !kind || card.kind === kind;
		item.hidden = !fits || !item.dataset.search.includes(wanted);
	}
	for (const section of byId("groups").children) section.hidden = !section.querySelector("li:not([hidden])");
	for (const button of byId("kinds").children) button.ariaPressed = String(button.dataset.kind === kind);
	byId("none").hidden = Boolean(byId("groups").querySelector("section:not([hidden])"));
	// Tiles have no team colours.
	byId("teams").hidden = kind === "tile";
}

function showCard(id) {
	kind = "";
	byId("search").value = "";
	filterCards();
	for (const { item } of views.values()) item.classList.toggle("found", item.id === id);
	views.get(id).item.scrollIntoView({ block: "center" });
}

async function copyFeedback() {
	const marked = cards.filter(({ id }) => isMarked(id)).map(({ id }) => `- ${id}: ${notes[id].text.trim() || "no note"}`);
	const list = (heading, lines) => [heading, "", ...(lines.length ? lines : ["- none"])];
	const text = [...list("Art to change", marked), "", ...list("Art to add", requests.lines())].join("\n");

	try {
		await navigator.clipboard.writeText(text);
		byId("copy").textContent = "Copied";
	} catch {
		Object.assign(byId("feedback"), { value: text, hidden: false }).select();
		byId("copy").textContent = "Selected below";
	}

	setTimeout(() => (byId("copy").textContent = "Copy feedback"), 2000);
}

// --- Maps ---

let scene = null;
let chosen = SCENES[0];

function lightOf(map) {
	if (!map.lighting) return [];
	const size = { columns: map.columns, rows: map.rows, tileSize: TILE };

	return lightLevels(map.lighting, size).map((levels) => {
		const { width, height, shade, glow } = lightPixels(levels, size);
		return [shade, glow].map((pixels) => {
			if (!pixels) return null;
			const canvas = canvasOf(width, height);
			canvas.getContext("2d").putImageData(new ImageData(pixels, width, height), 0, 0);
			return canvas;
		});
	});
}

/** Spreads the cast over the open ground of a map; the first ones get a stretch to walk on. */
function placeCast(map, sheets) {
	const open = (column, row) => column < map.columns && map.terrain[row * map.columns + column] === "plain";
	const taken = new Set();
	const units = [];
	const total = map.columns * map.rows;

	CAST.forEach((id, i) => {
		const walk = i < WALKERS ? 3 : 0;
		const start = Math.floor(((i + 0.5) / CAST.length) * total);
		for (let offset = 0; offset < total; offset++) {
			const cell = (start + offset * 7) % total;
			const column = cell % map.columns;
			const row = Math.floor(cell / map.columns);
			const cells = Array.from({ length: walk + 1 }, (_, step) => [column + step, row]);
			if (!cells.every(([x, y]) => open(x, y) && !taken.has(`${x},${y}`))) continue;
			for (const [x, y] of cells) taken.add(`${x},${y}`);
			units.push({ id, column, row, walk, sheet: sheets[i], frame: spriteFrames.get(id) });
			return;
		}
	});
	return units.sort((a, b) => a.row - b.row);
}

/** Where a unit is at a time, which row of its sheet it shows, and whether mirrored. */
function poseOf({ column, walk }, time) {
	if (!walk) return { column, row: 0, mirrored: false };
	const way = (time / PACE.walk) % (walk * 2);
	return { column: column + (way < walk ? way : walk * 2 - way), row: WALK_LEFT, mirrored: way < walk };
}

function drawUnit(context, unit, time) {
	const { sheet, frame } = unit;
	const { column, row, mirrored } = poseOf(unit, time);
	const step = Math.floor(time / PACE.step) % STEPS;
	const foot = spriteList.footY[frame];

	context.save();
	context.translate(Math.round((column + 0.5) * TILE), (unit.row + 1) * TILE - FOOT_GAP - foot);
	if (mirrored) context.scale(-1, 1);
	context.drawImage(sheet, step * frame, row * frame, frame, frame, -frame / 2, 0, frame, frame);
	context.restore();
}

function drawScene(time) {
	if (!scene) return;
	const { map, light, units } = scene;
	const context = byId("map").getContext("2d");
	context.fillStyle = map.background ?? "#000";
	context.fillRect(0, 0, context.canvas.width, context.canvas.height);

	for (const { tiles } of map.layers) {
		tiles.forEach((frame, cell) => {
			if (frame === EMPTY_TILE) return;
			const column = cell % map.columns;
			const row = Math.floor(cell / map.columns);
			drawTile(context, animatedFrame(animations, frame, column, row, time), column, row);
		});
	}

	if (byId("units").checked) for (const unit of units) drawUnit(context, unit, time);

	if (byId("light").checked && light.length) {
		const [shade, glow] = light[FLICKER[Math.floor(time / PACE.flicker) % FLICKER.length] % light.length];
		context.globalCompositeOperation = "multiply";
		context.drawImage(shade, 0, 0);
		context.globalCompositeOperation = "lighter";
		if (glow) context.drawImage(glow, 0, 0);
		context.globalCompositeOperation = "source-over";
	}

	if (byId("grid").checked) {
		context.fillStyle = "#ffffff50";
		for (let x = 1; x < map.columns; x++) context.fillRect(x * TILE, 0, 1, context.canvas.height);
		for (let y = 1; y < map.rows; y++) context.fillRect(0, y * TILE, context.canvas.width, 1);
	}
}

async function openScene(name) {
	chosen = name;
	for (const button of byId("scenes").children) button.ariaPressed = String(button.dataset.scene === name);

	try {
		const [document, sheets] = await Promise.all([loadJson(`./data/maps/${name}.tilemap.json`), Promise.all(CAST.map((id) => loadImage(`./sprites/${id}.png`)))]);
		if (chosen !== name) return;
		const map = parseTileMapDocument(document);
		scene = { map, light: lightOf(map), units: placeCast(map, sheets) };
		Object.assign(byId("map"), { width: map.columns * TILE, height: map.rows * TILE });
		sizeCanvas(byId("map"));
		byId("found").replaceChildren("Click on the map to see what lies there.");
		drawScene(clock);
	} catch (error) {
		byId("found").replaceChildren(error.message);
	}
}

/** Lists the units and tiles on the clicked place, topmost first. */
function inspect(event) {
	if (!scene) return;
	const { map, units } = scene;
	const box = byId("map").getBoundingClientRect();
	const column = Math.floor(((event.clientX - box.left) / box.width) * map.columns);
	const row = Math.floor(((event.clientY - box.top) / box.height) * map.rows);
	const cell = row * map.columns + column;
	const standing = byId("units").checked ? units.filter((unit) => unit.row === row && Math.round(poseOf(unit, clock).column) === column) : [];
	const lying = map.layers.map(({ tiles }) => tileAt.get(tiles[cell])).filter(Boolean);
	const things = [...standing.map(({ id }) => ({ name: id, card: id })), ...lying.reverse()];

	byId("found").replaceChildren(
		`Column ${column}, row ${row}, ${map.terrain[cell]}:`,
		...things.map(({ name, card }) => {
			const button = element("button", { textContent: name });
			button.onclick = () => showCard(card);
			return button;
		})
	);
}

// --- The page ---

/** The time the art moves by; it stands still while "Animate" is off. */
let clock = 0;
let last = null;

/** How long the pictures of a card stand, in milliseconds. A card without moving tiles has no paces. */
function pacesOf(card) {
	if (card.kind === "unit") return [PACE.step];

	const frames = card.pieces.flatMap(({ name }) => {
		const { index, width, height } = tileIndex[name];
		return Array.from({ length: width * height }, (_, i) => index + Math.floor(i / width) * atlasColumns + (i % width));
	});
	return [...new Set(frames.map((frame) => animations.get(frame)?.duration).filter(Boolean))];
}

function tick(now) {
	const before = clock;

	if (last !== null && byId("moving").checked) {
		clock += now - last;
		if (sceneVisible) drawScene(clock);
		for (const view of visible) {
			if (view.paces.some((pace) => Math.floor(before / pace) !== Math.floor(clock / pace))) drawCard(view, clock);
		}
	}

	last = now;
	requestAnimationFrame(tick);
}

function redraw() {
	drawScene(clock);
	for (const view of visible) drawCard(view, clock);
}

let sceneVisible = true;
new IntersectionObserver(([{ isIntersecting }]) => (sceneVisible = isIntersecting)).observe(byId("map"));

byId("ground").replaceChildren(...Object.entries(GROUNDS).map(([name, tile]) => new Option(name, tile)), new Option("None", ""));
byId("team").replaceChildren(...Object.keys(modular.colors.team).map((team) => new Option(title(team), team)));
byId("moving").checked = !matchMedia("(prefers-reduced-motion: reduce)").matches;
byId("scenes").replaceChildren(
	...SCENES.map((name) => {
		const button = element("button", { textContent: title(name), onclick: () => openScene(name) });
		button.dataset.scene = name;
		return button;
	})
);
byId("groups").replaceChildren(
	...[...Map.groupBy(cards, ({ section }) => section)].map(([section, members]) =>
		element("section", {}, element("h2", { textContent: section }), element("ul", { className: "cards" }, ...members.map(cardView)))
	)
);

for (const button of byId("kinds").children) {
	button.onclick = () => {
		kind = button.dataset.kind;
		filterCards();
	};
}
for (const id of ["light", "units", "grid", "ground"]) byId(id).onchange = redraw;
byId("team").onchange = () => visible.forEach(loadSheet);
byId("zoom").onchange = () => [byId("map"), ...[...views.values()].map(({ canvas }) => canvas)].forEach(sizeCanvas);
byId("search").oninput = filterCards;
byId("map").onclick = inspect;
byId("copy").onclick = copyFeedback;

/** Every id in use, a single tile of a family and a map included. Tiles are written with _, units with -, which is easy to mix up. */
const plain = (id) => id.replaceAll("_", "-");
const existing = new Set([...cards.map(({ id }) => id), ...Object.keys(tileIndex).map((name) => `tile/${name}`), ...SCENES.map((name) => `map/${name}`)].map(plain));
const requests = createRequests({
	storage: "vigilans-artboard-new",
	pattern: /^[a-z0-9]+([-_][a-z0-9]+)*(\/[a-z0-9]+([-_][a-z0-9]+)*)+$/,
	hint: "Write it as category/name, such as tile/beehive: lower case, no spaces.",
	exists: (id) => existing.has(plain(id)),
	categories: [...new Set(cards.map(({ id }) => id.split("/")[0])), "map"],
	changed: saveNotes
});

filterCards();
saveNotes();
openScene(chosen);
requestAnimationFrame(tick);
