import { expect, suite, test } from "vitest";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { assetManifest } from "../../src/asset.manifest";
import { TITLE_STAGES, titleSceneAsset, titleSheetAsset } from "../../src/game/campaign/content/TitleScene";
import { parseTileAnimations, tileAnimationsAsset } from "../../src/game/map/content/TileAnimations";
import { parseTileMapDocument } from "../../src/game/map/content/TileMapFormat";
import { WeaponType } from "../../src/game/units/content/UnitCatalog";
import { tileCards, unitCards } from "../../tools/artboard/catalog";
import { CAST, GROUNDS, SCENES } from "../../tools/artboard/scenes";
import { SEQUENCES } from "../../tools/soundboard/sequences";
import { MUSIC_LIST_ASSET, musicAsset, MusicId, musicLoop } from "../../src/game/sound/content/Music";
import { soundAsset, soundFiles, SoundId } from "../../src/game/sound/content/Sounds";
import { bodyOf, isFigure, SpriteAssets } from "../../src/game/units/content/SpriteLayers";
import { MapTheme } from "../../src/game/map/view/MapTheme";
import { SeizeMarkerTheme } from "../../src/game/objective/view/SeizeMarker";

/**
 * The generators under tools/ write their art and sounds into src/assets and delete
 * nothing there. The lists they write have to match the files that lie beside
 * them, in both directions.
 */
suite("Generated Assets Test Suite", () => {
	const sprites = "src/assets/sprites";
	const maps = "src/assets/data/maps";

	const read = (path: string) => JSON.parse(readFileSync(path, "utf8"));

	/** Width and height of a PNG or a lossless WebP, out of its header. */
	const sizeOf = (path: string): [number, number] => {
		const file = readFileSync(path);

		if (file.toString("latin1", 12, 16) !== "VP8L") {
			return [file.readUInt32BE(16), file.readUInt32BE(20)];
		}

		// Two numbers of 14 bits, each one less than the size.
		const bits = file.readUInt32LE(21);
		return [(bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1];
	};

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

	test("sounds.json lists exactly the sound files, and the soundboard plays only listed sounds", () => {
		const { sounds } = read("src/assets/audio/sounds.json") as { sounds: { id: string; files: string[] }[] };
		const shipped = readdirSync("src/assets/audio", { recursive: true, encoding: "utf8" })
			.filter((path) => path.endsWith(".mp3"))
			.map((path) => path.replaceAll("\\", "/").slice(0, -".mp3".length))
			.filter((path) => !path.startsWith("music/"));
		const played = Object.values(SEQUENCES as Record<string, [number, string][]>).flatMap((sequence) => sequence.map(([, id]) => id));

		expect(shipped.sort()).toEqual(sounds.flatMap(({ files }) => files).sort());
		expect(played.filter((id) => !sounds.some((sound) => sound.id === id))).toEqual([]);
	});

	test("the manifest loads exactly the sounds the game plays, with every take the generator made", () => {
		const { sounds } = read("src/assets/audio/sounds.json") as { sounds: { id: string; files: string[] }[] };
		const used = Object.values(SoundId);
		const loaded = Object.values(assetManifest.bundles)
			.flat()
			.filter((asset) => asset.type === "audio" && asset.subtype === "sound");

		expect(used.map((id) => sounds.find((sound) => sound.id === id)?.files)).toEqual(used.map(soundFiles));
		expect(loaded.map(({ id, url }) => ({ id, url }))).toEqual(used.flatMap(soundFiles).map((file) => ({ id: soundAsset(file), url: `/audio/${file}.mp3` })));
	});

	test("music.json lists exactly the songs of the soundboard, and the manifest loads the ones the game plays", () => {
		const { songs } = read("src/assets/audio/music.json") as { songs: { id: string }[] };
		const written = readdirSync("tools/soundboard/songs").map((file) => file.slice(0, -".song.json".length));
		const files = readdirSync("src/assets/audio/music").map((file) => file.slice(0, -".mp3".length));
		const assets = Object.values(assetManifest.bundles).flat();

		// A sketch waits for its export; what was exported has a song and a file.
		expect(songs.map(({ id }) => id).filter((id) => !written.includes(id))).toEqual([]);
		expect(files.sort()).toEqual(songs.map(({ id }) => id).sort());
		expect(assets).toContainEqual({ id: MUSIC_LIST_ASSET, type: "json", url: "/audio/music.json" });
		expect(assets.filter((asset) => asset.type === "audio" && asset.subtype === "music").map(({ id, url }) => ({ id, url }))).toEqual(
			Object.values(MusicId).map((id) => ({ id: musicAsset(id), url: `/audio/music/${id}.mp3` }))
		);
	});

	test("the loop of a song is as long as its bars", () => {
		for (const id of Object.values(MusicId)) {
			const { tempo, beats, bars, loopFrom } = read(`tools/soundboard/songs/${id}.song.json`);
			const { loopStart, loopEnd } = musicLoop(read("src/assets/audio/music.json"), id);

			expect(loopEnd - loopStart).toBeCloseTo((60 / tempo) * beats * (bars - loopFrom + 1), 2);
		}
	});

	test("the artboard shows every tile, every sprite and every map of the tileset", () => {
		const index = read("tools/art-generator/tileset/tiled/vigilans-24.index.json");
		const list = read(join(sprites, "sprites.json"));
		const modular = read(join(sprites, "modular/modular.json"));
		const tiles = tileCards(index);
		const units = unitCards(list, modular);
		const ids = [...tiles, ...units].map(({ id }) => id);
		const finished = list.sprites.map(({ id }: { id: string }) => id);
		const drawn = readdirSync(maps).filter((file) => read(join(maps, file)).tileset === "vigilans-24");

		expect(ids).toHaveLength(new Set(ids).size);
		expect([...new Set(tiles.flatMap(({ pieces }) => pieces.map(({ name }) => name)))].sort()).toEqual(Object.keys(index).sort());
		expect(ids).toEqual(expect.arrayContaining([...finished, ...Object.keys(modular.heads).map((id) => `head/${id}`)]));
		expect(units.filter(({ unit }) => unit && !(unit.body in modular.bodies))).toEqual([]);
		// The maps of levels made by hand are in the level editor.
		const played = readdirSync("src/assets/data/deployments").map((file) => `${read(join("src/assets/data/deployments", file)).map}.tilemap.json`);
		const scenes = SCENES.map((name) => `${name}.tilemap.json`);
		expect(scenes.filter((file) => !drawn.includes(file))).toEqual([]);
		expect(drawn.filter((file) => !scenes.includes(file) && !played.includes(file))).toEqual([]);
		expect(CAST.filter((id) => !finished.includes(id))).toEqual([]);
		expect(Object.values(GROUNDS).filter((name) => !(name in index))).toEqual([]);
	});

	test("every class wears layers that exist", () => {
		const { bodies, classes, mounts, uniques, weapons } = read(join(sprites, "modular/modular.json"));
		const entries = Object.values(classes) as { body: string; mount: string | null; weapon: string }[];

		expect(entries.filter(({ body, mount, weapon }) => !(body in bodies) || !weapons.includes(weapon) || (mount !== null && !(mount in mounts)))).toEqual([]);
		expect((Object.values(uniques) as Record<string, string>[]).flatMap(Object.values).filter((body) => !(body in bodies))).toEqual([]);
	});

	test("the tileset's animations are shipped, stay inside the atlas, and move the fire, the water and the cursor", () => {
		const animations = parseTileAnimations(read("src/assets/data/tilesets/vigilans-24.animations.json"));
		const index = read("tools/art-generator/tileset/tiled/vigilans-24.index.json");
		const [width, height] = sizeOf("src/assets/tilesets/vigilans-24.webp");
		const tiles = (width / 24) * (height / 24);

		expect(Object.values(assetManifest.bundles).flat()).toContainEqual({ id: tileAnimationsAsset("vigilans-24"), type: "json", url: "/data/tilesets/vigilans-24.animations.json" });
		expect([...animations.values()].flatMap(({ frames }) => frames).filter((frame) => frame >= tiles)).toEqual([]);
		expect(animations.get(index.blaze.index)).toMatchObject({ scatter: true });
		expect(MapTheme.cursor.frame).toBe(index.ui_cursor.index);
		expect(new Set(animations.get(MapTheme.cursor.frame)?.frames).size).toBeGreaterThan(1);
		expect(animations.get(index.water_255.index)).toMatchObject({ scatter: false });
	});

	test("the manifest cuts the atlas the way it was packed, and the seize flag is its flag", () => {
		const [width, height] = sizeOf("src/assets/tilesets/vigilans-24.webp");
		const entry = Object.values(assetManifest.bundles)
			.flatMap((assets) => assets as { id: string; layout?: Record<string, unknown> }[])
			.find(({ id }) => id === "vigilans-24");

		expect(entry?.layout).toEqual({ type: "grid", tileWidth: 24, tileHeight: 24, columns: width / 24, rows: height / 24 });
		expect(SeizeMarkerTheme.frame).toBe(read("tools/art-generator/tileset/tiled/vigilans-24.index.json").ui_target.index);
	});

	test("the manifest cuts each sheet of the title picture as large as it is drawn, and its list agrees", () => {
		const files = Object.values(assetManifest.bundles).flat();

		for (const stage of TITLE_STAGES) {
			const sheet = files.find(({ id }) => id === titleSheetAsset(stage)) as { url: string; layout: { tileWidth: number; tileHeight: number } };
			const size = sizeOf(join("src/assets", sheet.url));

			expect([sheet.layout.tileWidth, sheet.layout.tileHeight]).toEqual(size);
			expect(read(join("src/assets", files.find(({ id }) => id === titleSceneAsset(stage))!.url!)).sheet).toEqual(size);
		}
	});

	test("the manifest loads what every unit and placement wears, cut the way it is drawn", () => {
		const entries = Object.values(assetManifest.bundles).flatMap(
			(assets) => assets as { id: string; url: string; layout?: { tileWidth: number; tileHeight: number; columns: number; rows: number } }[]
		);
		const pictures = entries.filter(({ id }) => id.startsWith("sprite-") && id !== SpriteAssets.layers);
		const loaded = new Set(pictures.map(({ id }) => id));

		for (const { id, url, layout } of pictures) {
			expect([layout!.tileWidth * layout!.columns, layout!.tileHeight * layout!.rows], id).toEqual(sizeOf(join("src/assets", url)));
		}

		const layers = read(join(sprites, "modular/modular.json"));
		const units = entries.filter(({ id }) => id.startsWith("unit-")).map(({ url }) => read(join("src/assets", url)));
		const placements = readdirSync("src/assets/data/deployments").flatMap((file) => read(join("src/assets/data/deployments", file)).units as { unit: string; sprite?: string }[]);
		const placed = placements.filter(({ sprite }) => sprite !== undefined).map(({ unit, sprite }) => ({ ...units.find(({ id }) => id === unit), sprite }));

		const needed = [...units, ...placed].flatMap(({ sprite, class: worn }) =>
			isFigure(sprite) ? [SpriteAssets.figure(sprite)] : [SpriteAssets.head(sprite), SpriteAssets.body(bodyOf(layers, sprite, worn) ?? "none")]
		);

		expect(placed).not.toEqual([]);
		expect([...needed, ...Object.values(WeaponType).map(SpriteAssets.weapon)].filter((id) => !loaded.has(id))).toEqual([]);
	});

	test("the engine reads every map, and the generated ones bring their light", () => {
		const parsed = readdirSync(maps).map((file) => parseTileMapDocument(read(join(maps, file))));

		expect(parsed.filter(({ tileset, lighting }) => (tileset === "vigilans-24") !== (lighting !== null))).toEqual([]);
	});
});
