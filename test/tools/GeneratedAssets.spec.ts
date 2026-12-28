import { expect, suite, test } from "vitest";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { assetManifest } from "../../src/asset.manifest";
import { parseTileMapDocument } from "../../src/game/map/content/TileMapFormat";
import { SeizeMarkerTheme } from "../../src/game/objective/view/SeizeMarker";

/**
 * The generators under tools/ write their art into src/assets and delete
 * nothing there. The lists they write have to match the files that lie beside
 * them, in both directions.
 */
suite("Generated Assets Test Suite", () => {
	const sprites = "src/assets/sprites";
	const maps = "src/assets/data/maps";

	const read = (path: string) => JSON.parse(readFileSync(path, "utf8"));

	const pngsIn = (directory: string) =>
		readdirSync(directory, { recursive: true, encoding: "utf8" })
			.filter((path) => path.endsWith(".png"))
			.map((path) => path.replaceAll("\\", "/").slice(0, -".png".length))
			.sort();

	test("sprites.json lists exactly the finished sprites", () => {
		const listed = read(join(sprites, "sprites.json")).sprites.map(({ id }: { id: string }) => id);

		expect(pngsIn(sprites).filter((id) => !id.startsWith("modular/"))).toEqual(listed.sort());
	});

	test("modular.json lists exactly the layers", () => {
		const { bodies, heads, mounts, weapons } = read(join(sprites, "modular/modular.json"));

		expect(pngsIn(join(sprites, "modular/bodies"))).toEqual(Object.keys(bodies).sort());
		expect(pngsIn(join(sprites, "modular/heads"))).toEqual(Object.keys(heads).sort());
		expect(pngsIn(join(sprites, "modular/mounts"))).toEqual(Object.keys(mounts).sort());
		expect(pngsIn(join(sprites, "modular/weapons"))).toEqual([...weapons].sort());
	});

	test("every class wears layers that exist", () => {
		const { bodies, classes, mounts, uniques, weapons } = read(join(sprites, "modular/modular.json"));
		const entries = Object.values(classes) as { body: string; mount: string | null; weapon: string }[];

		expect(entries.filter(({ body, mount, weapon }) => !(body in bodies) || !weapons.includes(weapon) || (mount !== null && !(mount in mounts)))).toEqual([]);
		expect((Object.values(uniques) as Record<string, string>[]).flatMap(Object.values).filter((body) => !(body in bodies))).toEqual([]);
	});

	test("the manifest cuts the atlas the way it was packed, and the seize flag is its flag", () => {
		const atlas = readFileSync("src/assets/tilesets/vigilans-24.png");
		const [width, height] = [atlas.readUInt32BE(16), atlas.readUInt32BE(20)];
		const entry = Object.values(assetManifest.bundles)
			.flatMap((assets) => assets as { id: string; layout?: Record<string, unknown> }[])
			.find(({ id }) => id === "vigilans-24");

		expect(entry?.layout).toEqual({ type: "grid", tileWidth: 24, tileHeight: 24, columns: width / 24, rows: height / 24 });
		expect(SeizeMarkerTheme.frame).toBe(read("tools/art-generator/tileset/tiled/vigilans-24.index.json").ui_target.index);
	});

	test("the engine reads every map and has a light layer for the generated ones", () => {
		const documents = readdirSync(maps).map((file) => ({ file, document: read(join(maps, file)) }));
		const generated = documents.filter(({ document }) => document.tileset === "vigilans-24");

		documents.forEach(({ document }) => expect(() => parseTileMapDocument(document)).not.toThrow());
		expect(generated.map(({ file }) => file.replace(".tilemap.json", ""))).toEqual(pngsIn("src/assets/lighting"));
	});
});
