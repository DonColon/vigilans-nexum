import { expect, suite, test } from "vitest";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { assetManifest } from "../../src/asset.manifest";
import { parseTileAnimations, tileAnimationsAsset } from "../../src/game/map/content/TileAnimations";
import { parseTileMapDocument } from "../../src/game/map/content/TileMapFormat";
import { WeaponType } from "../../src/game/units/content/UnitCatalog";
import { isFigure, SpriteAssets } from "../../src/game/units/content/SpriteLayers";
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

	test("the tileset's animations are shipped, stay inside the atlas, and move the fire and the water", () => {
		const animations = parseTileAnimations(read("src/assets/data/tilesets/vigilans-24.animations.json"));
		const index = read("tools/art-generator/tileset/tiled/vigilans-24.index.json");
		const png = readFileSync("src/assets/tilesets/vigilans-24.png");
		const tiles = (png.readUInt32BE(16) / 24) * (png.readUInt32BE(20) / 24);

		expect(Object.values(assetManifest.bundles).flat()).toContainEqual({ id: tileAnimationsAsset("vigilans-24"), type: "json", url: "/data/tilesets/vigilans-24.animations.json" });
		expect([...animations.values()].flatMap(({ frames }) => frames).filter((frame) => frame >= tiles)).toEqual([]);
		expect(animations.get(index.blaze.index)).toMatchObject({ scatter: true });
		expect(animations.get(index.water_255.index)).toMatchObject({ scatter: false });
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

	test("the manifest loads what every unit and placement wears, cut the way it is drawn", () => {
		const entries = Object.values(assetManifest.bundles).flatMap(
			(assets) => assets as { id: string; url: string; layout?: { tileWidth: number; tileHeight: number; columns: number; rows: number } }[]
		);
		const pictures = entries.filter(({ id }) => id.startsWith("sprite-") && id !== SpriteAssets.layers);
		const loaded = new Set(pictures.map(({ id }) => id));

		for (const { id, url, layout } of pictures) {
			const png = readFileSync(join("src/assets", url));

			expect([layout!.tileWidth * layout!.columns, layout!.tileHeight * layout!.rows], id).toEqual([png.readUInt32BE(16), png.readUInt32BE(20)]);
		}

		const { classes } = read(join(sprites, "modular/modular.json"));
		const units = entries.filter(({ id }) => id.startsWith("unit-")).map(({ url }) => read(join("src/assets", url)));
		const placements = readdirSync("src/assets/data/deployments").flatMap((file) => read(join("src/assets/data/deployments", file)).units as { unit: string; sprite?: string }[]);
		const placed = placements.filter(({ sprite }) => sprite !== undefined).map(({ unit, sprite }) => ({ ...units.find(({ id }) => id === unit), sprite }));

		const needed = [...units, ...placed].flatMap(({ sprite, class: worn }) =>
			isFigure(sprite) ? [SpriteAssets.figure(sprite)] : [SpriteAssets.head(sprite), SpriteAssets.body(classes[worn]?.body)]
		);

		expect(placed).not.toEqual([]);
		expect([...needed, ...Object.values(WeaponType).map(SpriteAssets.weapon)].filter((id) => !loaded.has(id))).toEqual([]);
	});

	test("the engine reads every map, and the generated ones bring their light", () => {
		const parsed = readdirSync(maps).map((file) => parseTileMapDocument(read(join(maps, file))));

		expect(parsed.filter(({ tileset, lighting }) => (tileset === "vigilans-24") !== (lighting !== null))).toEqual([]);
	});
});
