// @vitest-environment node
import { afterEach, beforeEach, expect, suite, test } from "vitest";
import { cpSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, join } from "node:path";
import { parseTileMapDocument } from "../../src/game/map/content/TileMapFormat";
import { findProblems, freeId, looksOf, newLevel, refusalOf } from "../../tools/level-editor/level";
import { drawnAt, drawSketch, emptySketch, noteAt, sketchText, underPen } from "../../tools/level-editor/sketch";
import { ConflictError, manifestWith, mapText, type Places, readDocuments, writeDocuments } from "../../tools/level-editor/store";
import {
	addLayer,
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
	stampFrom,
	tileBook
} from "../../tools/level-editor/tiles";

const DATA = "src/assets/data";
const read = (path: string) => JSON.parse(readFileSync(path, "utf8"));
const unix = (text: string) => text.replaceAll("\r\n", "\n");

/** The page that edits levels: what it does to a map, what it complains about, and how it writes files. */
suite("Level Editor Test Suite", () => {
	const index = read("tools/art-generator/tileset/tiled/vigilans-24.index.json");
	const tiled = readFileSync("tools/art-generator/tileset/tiled/vigilans-24.tsx", "utf8");
	const terrain = Object.fromEntries([...tiled.matchAll(/<tile id="(\d+)">.*?name="terrain" value="(\w+)"/g)].map(([, frame, kind]) => [frame, kind]));
	const book = tileBook({ index, columns: 48, terrain });

	const meadow = (columns = 6, rows = 5): any => ({
		format: "vigilans-tilemap",
		version: 1,
		columns,
		rows,
		tileWidth: 24,
		tileHeight: 24,
		tileset: "vigilans-24",
		layers: [{ name: "ground", tiles: new Array(columns * rows).fill(index.grass0.index) }],
		tileTerrain: {},
		defaultTerrain: "wall",
		lighting: { ambient: "#ffffff", lights: [] }
	});
	/** Two layers, the ground covered with grass and nothing above it. */
	const layered = (columns = 6, rows = 5): any => {
		const map = meadow(columns, rows);
		addLayer(map, 0);
		return map;
	};
	const nameAt = (map: any, layer: number, column: number, row: number) => book.at.get(map.layers[layer].tiles[row * map.columns + column])?.name;
	const terrainAt = (map: any, column: number, row: number) => parseTileMapDocument(map).terrain[row * map.columns + column];
	/** An object as it is marked in the tileset. */
	const stampOf = (name: string) => {
		const { index: first, width, height } = index[name];
		return { columns: width, rows: height, frames: Array.from({ length: width * height }, (_, i) => first + Math.floor(i / width) * 48 + (i % width)) };
	};
	const cells = (column: number, row: number, columns: number, rows: number) => Array.from({ length: columns * rows }, (_, i) => [column + (i % columns), row + Math.floor(i / columns)]);

	suite("Tiles", () => {
		test("A stamp goes onto its layer only, and brings its terrain", () => {
			const map = layered();
			placeStamp(map, 1, stampOf("well"), cells(1, 1, 2, 2), [1, 1]);
			settleMap(map, book);

			expect([nameAt(map, 0, 1, 1), nameAt(map, 1, 1, 1), nameAt(map, 1, 2, 2), nameAt(map, 1, 3, 1)]).toEqual(["grass0", "well", "well", undefined]);
			expect([terrainAt(map, 2, 2), terrainAt(map, 0, 0)]).toEqual([index.well.terrain, "plain"]);
		});

		test("A stamp repeats over a larger area, leaves gaps where it is empty, and is cut off at the edge", () => {
			const map = layered(4, 2);
			placeStamp(map, 1, { columns: 2, rows: 1, frames: [index.crate.index, EMPTY] }, cells(0, 0, 5, 1), [0, 0]);

			expect(map.layers[1].tiles).toEqual([index.crate.index, EMPTY, index.crate.index, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY]);
		});

		test("At random every cell gets one of the tiles, the same one each time", () => {
			const stamp = { columns: 3, rows: 1, frames: [index.sand0.index, EMPTY, index.sand1.index] };
			const [first, second] = [meadow(9, 9), meadow(9, 9)];
			placeStamp(first, 0, stamp, cells(0, 0, 9, 9), [0, 0], true);
			placeStamp(second, 0, stamp, cells(0, 0, 9, 9), [4, 4], true);

			expect(new Set(first.layers[0].tiles)).toEqual(new Set([index.sand0.index, index.sand1.index]));
			expect(second.layers[0].tiles).toEqual(first.layers[0].tiles);
		});

		test("What is taken from the map can be put down elsewhere", () => {
			const map = layered();
			placeStamp(map, 1, stampOf("well"), cells(0, 0, 2, 2), [0, 0]);
			const stamp = stampFrom(map, 1, { column: 0, row: 0, columns: 2, rows: 2 });

			expect(stamp).toEqual(stampOf("well"));
			expect(stampFrom(map, 1, { column: 5, row: 4, columns: 2, rows: 1 }).frames).toEqual([EMPTY, EMPTY]);
		});

		test("Water finds its edges, runs on over the edge of the map, and closes again where it is erased", () => {
			const map = layered();
			placeTerrain(map, book, 1, "water", [
				[2, 2],
				[3, 2],
				[0, 4]
			]);
			expect([nameAt(map, 1, 2, 2), nameAt(map, 1, 3, 2), nameAt(map, 1, 0, 4)]).toEqual(["water_4", "water_64", "water_112"]);

			eraseCells(map, book, 1, [[3, 2]], "water");
			expect([nameAt(map, 1, 2, 2), nameAt(map, 1, 3, 2), nameAt(map, 0, 3, 2)]).toEqual(["water_0", undefined, "grass0"]);
		});

		test("A wall ends at the edge of the map", () => {
			const map = layered();
			placeTerrain(map, book, 1, "stonewall", [
				[0, 0],
				[1, 0]
			]);

			expect([nameAt(map, 1, 0, 0), nameAt(map, 1, 1, 0)]).toEqual(["stonewall_2", "stonewall_8"]);
		});

		test("Filling covers what is connected on the layer, variants included", () => {
			const map = layered(5, 3);
			map.layers[0].tiles[1] = index.grass1.index;
			for (const row of [0, 1, 2]) placeStamp(map, 0, stampOf("crate"), [[2, row]], [2, row]);

			expect(connectedCells(map, book, 0, 0, 0)).toHaveLength(6);
			expect(connectedCells(map, book, 1, 0, 0)).toHaveLength(15);
		});

		test("A house has a roof and a door that is drawn", () => {
			const map = layered(8, 7);
			placeHouse(map, book, 1, "bellum", { column: 1, row: 1, columns: 5, rows: 4 });

			expect([nameAt(map, 1, 1, 1), nameAt(map, 1, 5, 2), nameAt(map, 1, 3, 4)]).toEqual(["bellum_roof_tl", "bellum_roof_br", "bellum_doorway"]);
		});

		test("Every style of house has all the parts one is built of", () => {
			const styles = new Set(Object.values(index).flatMap(({ group }: any) => group.match(/^house_(.+)$/)?.[1] ?? []));

			for (const style of styles) {
				for (const columns of [3, 4, 9]) for (const rows of [3, 4, 7]) placeHouse(meadow(12, 10), book, 0, style, { column: 0, row: 0, columns, rows });
			}
			expect(styles.size).toBeGreaterThan(5);
		});

		test("Layers are added above another, moved, and named so that no two are the same", () => {
			const map = layered();
			addLayer(map, 0);
			expect(map.layers.map(({ name }: any) => name)).toEqual(["ground", "layer 2", "layer"]);

			moveLayer(map, 1, 2);
			expect(map.layers.map(({ name }: any) => name)).toEqual(["ground", "layer", "layer 2"]);
			expect([layerName(map, "ground"), layerName(map, "ground", 0), layerName(map, "trees")]).toEqual(["ground 2", "ground", "trees"]);

			settleMap(map, book);
			expect(parseTileMapDocument(map).layers).toHaveLength(3);
		});

		test("A larger map continues its ground, a smaller one loses the lights outside", () => {
			const map = layered(4, 3);
			map.lighting.lights.push({ column: 3, row: 0, radius: 2, color: "#ffffff", strength: 1 });
			placeStamp(map, 1, stampOf("crate"), [[1, 1]], [1, 1]);
			resizeMap(map, 6, 4);
			expect([nameAt(map, 0, 5, 3), nameAt(map, 1, 1, 1), nameAt(map, 1, 5, 3)]).toEqual(["grass0", "crate", undefined]);

			resizeMap(map, 2, 2);
			settleMap(map, book);
			expect(parseTileMapDocument(map)).toMatchObject({ columns: 2, rows: 2, lighting: { lights: [] } });
		});

		test("Settling a shipped map changes nothing", () => {
			for (const file of readdirSync(join(DATA, "maps"))) {
				const map = read(join(DATA, "maps", file));
				const settled = structuredClone(map);
				settleMap(settled, map.tileset === "vigilans-24" ? tileBook({ index, columns: 48, terrain: {} }) : tileBook({ index: {}, columns: 49, terrain: {} }));
				expect(parseTileMapDocument(settled), file).toEqual(parseTileMapDocument(map));

				// The same terrain comes out of the tileset alone, so a new tile gets the right one.
				if (map.tileset !== "vigilans-24") continue;
				const fresh = { ...structuredClone(map), tileTerrain: {} };
				settleMap(fresh, book);
				expect(fresh.tileTerrain, file).toEqual(map.tileTerrain);
			}
		});
	});

	suite("Levels", () => {
		const known = {
			units: Object.fromEntries(readdirSync(join(DATA, "units")).map((file) => [file.replace(".unit.json", ""), read(join(DATA, "units", file))])),
			weapons: read(join(DATA, "catalog/weapons.json")).weapons,
			items: read(join(DATA, "catalog/items.json")).items
		};
		const levelOf = (battle: string) => {
			const deployment = read(join(DATA, `deployments/${battle}.deployment.json`));
			return {
				map: read(join(DATA, `maps/${deployment.map}.tilemap.json`)),
				deployment,
				houses: read(join(DATA, `houses/${battle}.houses.json`)),
				locks: read(join(DATA, `locks/${battle}.locks.json`))
			};
		};
		const battles = read(join(DATA, "campaign/campaign.json")).chapters.map(({ id }: { id: string }) => id);

		test("The shipped battles have no problems, and everyone in them has a figure", () => {
			const modular = read("src/assets/sprites/modular/modular.json");

			for (const battle of battles) {
				const level = levelOf(battle);
				expect(findProblems(level, known), battle).toEqual([]);
				for (const placement of level.deployment.units) expect(looksOf(placement, known.units[placement.unit], known.weapons, modular), placement.unit).not.toBeNull();
			}
		});

		test("It names units off the map or on one tile, a missing target, and a reward nobody knows", () => {
			const level = levelOf("bellum-duel");
			const [first, second, third, fourth] = level.deployment.units;
			first.column = 99;
			Object.assign(fourth, { column: third.column, row: third.row });
			level.deployment.units.splice(1, 1);
			level.locks.chests.push({ id: "chest", column: 15, row: 15, openFrame: 0, reward: "moon" });
			const texts = findProblems(level, known).map(({ text }: any) => text);

			expect(second.unit).toBe("hasan-duel");
			expect(texts).toEqual([
				'chest gives "moon", which is in no catalog',
				"dardan-niveli stands outside the map",
				`${fourth.unit} and ${third.unit} share ${third.column},${third.row}`,
				"There is no enemy on the map",
				"The objective names hasan-duel, who is not on the map"
			]);
		});

		test("The game reads a new level, which says what it still lacks", () => {
			const made: any = newLevel("harbor", "harbor");
			const map = newMap(book, "sand", 12, 9);
			const [deployment, conversations, houses, locks] = Object.values(made) as any[];

			expect(Object.keys(made)).toEqual(["deployments", "conversations", "houses", "locks"].map((folder) => `${folder}/harbor.${folder.replace("deployments", "deployment")}.json`));
			expect(conversations.conversations).toEqual([]);
			expect(refusalOf("maps", map)).toBeNull();
			expect(parseTileMapDocument(map).terrain.every((each) => each === "plain")).toBe(true);
			expect(new Set(map.layers[0].tiles).size).toBe(groundsOf(index).get("sand")?.length);
			expect(findProblems({ map, deployment, houses, locks }, known)).toEqual([
				{ text: "Nobody of the player's is on the map, and there is no deploy tile", blocks: false },
				{ text: "There is no enemy on the map", blocks: false }
			]);
		});

		test("What the game refuses to load blocks", () => {
			const level = levelOf("bellum-duel");
			level.deployment.units.push(level.deployment.units[0]);

			expect(findProblems(level, known)).toEqual([{ text: expect.stringContaining("twice"), blocks: true }]);
		});

		test("A new id is one that is free", () => {
			expect([freeId("chest", []), freeId("chest", ["chest", "chest-2"])]).toEqual(["chest", "chest-3"]);
		});
	});

	suite("Sketches", () => {
		const size = { columns: 5, rows: 3 };

		test("A pen draws around its place and stops at the edge of the map, and erasing all leaves nothing", () => {
			const sketch = emptySketch();
			drawSketch(sketch, size, underPen(0, 0, 3), "w");
			drawSketch(sketch, size, underPen(4, 2, 1), "f");
			expect(sketch.ground).toEqual(["ww...", "ww...", "....f"]);

			drawSketch(sketch, size, underPen(2, 1, 5), ".");
			expect(sketch.ground).toEqual([]);
		});

		test("The sketch follows a map that changes its size", () => {
			const sketch = { ...emptySketch(), ground: ["ww", "ww"] };
			expect([drawnAt(sketch, 1, 1), drawnAt(sketch, 4, 4)]).toEqual(["w", "."]);

			drawSketch(sketch, { columns: 3, rows: 1 }, [[2, 0]], "p");
			expect(sketch.ground).toEqual(["wwp"]);
		});

		test("The note added last lies on top", () => {
			const note = { column: 0, row: 0, columns: 3, rows: 3, text: "" };
			const sketch = { ...emptySketch(), notes: [note, { ...note, columns: 1, rows: 1 }] };
			expect([noteAt(sketch, 0, 0), noteAt(sketch, 2, 2), noteAt(sketch, 3, 0)]).toEqual([1, 0, -1]);
		});

		test("The text to hand over names the files, and holds only what was sketched", () => {
			const context = { battle: "harbor", map: "quay", ...size, units: [], isUnsaved: false };
			const empty = sketchText(emptySketch(), context);
			expect(empty).toMatch(/^Level sketch: harbor\n/);
			expect(empty).toContain("sketches/harbor.sketch.json");
			expect(empty).not.toMatch(/Idea|Notes|Units|Drawing|saved/);

			const sketch = { ...emptySketch(), idea: "A raid at dawn", ground: ["ww...", ".....", "....."], notes: [{ column: 1, row: 0, columns: 2, rows: 1, text: "bridge" }] };
			const full = sketchText(sketch, { ...context, units: [{ id: "dardan-niveli", side: "player", column: 4, row: 2 }], isUnsaved: true });
			for (const part of ["Not everything is saved", "A raid at dawn", "1. Columns 1-2, rows 0: bridge", "- dardan-niveli (player): 4, 2", "Drawing (w water, . not drawn)", "ww...\n"])
				expect(full).toContain(part);
		});
	});

	suite("Files", () => {
		let root: string;
		let manifest: string;
		let places: Places;

		beforeEach(() => {
			root = mkdtempSync(join(tmpdir(), "vn-levels-"));
			cpSync(DATA, root, { recursive: true });
			manifest = join(root, "asset.manifest.ts");
			cpSync("src/asset.manifest.ts", manifest);
			places = { data: root, sketches: join(root, "../", `${basename(root)}-sketches`), manifest };
		});
		afterEach(() => {
			for (const folder of [root, places.sketches]) rmSync(folder, { recursive: true, force: true });
		});

		const textOf = (path: string) => readFileSync(join(root, path), "utf8");

		test("A document that was not changed is written as it was", async () => {
			const documents = readDocuments(places);
			const paths = Object.keys(documents).filter((path) => /^(deployments|houses|locks)\//.test(path));
			const before = paths.map(textOf);
			await writeDocuments(
				places,
				paths.map((path) => ({ path, ...documents[path] }))
			);

			expect(paths.map(textOf)).toEqual(before);
		});

		test("A map keeps its content and gets a line for each row", () => {
			for (const file of readdirSync(join(root, "maps"))) {
				const map = read(join(root, "maps", file));
				expect(JSON.parse(mapText(map)), file).toEqual(map);
			}
			expect(mapText(read(join(root, "maps/bellum-market.tilemap.json")))).toBe(unix(textOf("maps/bellum-market.tilemap.json")));
		});

		test("The line endings of a file stay, and its new version is the one read next", async () => {
			const path = "locks/bellum-duel.locks.json";
			writeFileSync(join(root, path), unix(textOf(path)).replaceAll("\n", "\r\n"));
			const { version, data } = readDocuments(places)[path];
			const versions = await writeDocuments(places, [{ path, version, data }]);

			expect(textOf(path)).toMatch(/^\{\r\n/);
			expect(versions).toEqual({ [path]: readDocuments(places)[path].version });
		});

		test("Nothing is written when one of the files was changed meanwhile or is not the editor's", async () => {
			const documents = readDocuments(places);
			const [good, bad] = ["locks/bellum-duel.locks.json", "houses/bellum-duel.houses.json"];
			const change = { path: good, version: documents[good].version, data: { ...(documents[good].data as object), doors: [1] } };
			const before = textOf(good);

			await expect(writeDocuments(places, [change, { ...documents[bad], path: bad, version: "old" }])).rejects.toThrow(ConflictError);
			for (const path of ["units/dardan-niveli.unit.json", "../package.json", "maps/../../new.tilemap.json", "maps/New Map.tilemap.json"]) {
				await expect(writeDocuments(places, [change, { path, version: "", data: {} }])).rejects.toThrow("not a document");
			}
			// A new file does not take the place of one that is there.
			await expect(writeDocuments(places, [{ ...change, version: "" }])).rejects.toThrow(ConflictError);
			expect(textOf(good)).toBe(before);
		});

		test("A new level becomes files, and the game learns of it with the campaign", async () => {
			const campaign = "campaign/campaign.json";
			const { version, data } = readDocuments(places)[campaign] as any;
			const made = { ...newLevel("harbor", "harbor"), "maps/harbor.tilemap.json": newMap(book, "sand", 4, 3) };
			const files = Object.entries(made).map(([path, document]) => ({ path, version: "", data: document }));
			const before = readFileSync(manifest, "utf8");

			await writeDocuments(places, files);
			expect(readDocuments(places)["maps/harbor.tilemap.json"].data).toEqual(made["maps/harbor.tilemap.json"]);
			expect(readFileSync(manifest, "utf8")).toBe(before);

			data.chapters.push({ id: "harbor", title: { de: "Hafen", en: "Harbor" }, map: "harbor" });
			await writeDocuments(places, [{ path: campaign, version, data }]);
			const urls = [...readFileSync(manifest, "utf8").matchAll(/url: "\/data\/(.*harbor.*)"/g)].map(([, url]) => url);
			expect(urls.sort()).toEqual(Object.keys(made).sort());
		});

		test("A sketch lies apart from the documents of the game", async () => {
			const path = "sketches/harbor.sketch.json";
			await writeDocuments(places, [{ path, version: "", data: emptySketch() }]);

			expect(readdirSync(places.sketches)).toEqual(["harbor.sketch.json"]);
			expect(readdirSync(root)).not.toContain("sketches");
			expect(readDocuments(places)[path].data).toEqual(emptySketch());
		});

		test("The manifest stays as it is when it names everything the campaign needs", () => {
			const text = readFileSync("src/asset.manifest.ts", "utf8");
			expect(manifestWith(text, read(join(DATA, "campaign/campaign.json")).chapters)).toBe(text);
		});
	});
});
