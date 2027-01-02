import { AssetType } from "@/core/assets/Asset";
import { AssetManifest } from "@/core/assets/AssetManifest";
import { BATTLE_BUNDLE, START_BUNDLE, TITLE_BUNDLE } from "@/game/campaign/content/Bundles";
import { TITLE_STAGES, titleSceneAsset, titleSheetAsset } from "@/game/campaign/content/TitleScene";
import { MUSIC_LIST_ASSET, musicAsset, MusicId } from "@/game/sound/content/Music";
import { soundAsset, soundFiles, SoundId } from "@/game/sound/content/Sounds";
import { FIGURE_FRAME, SPRITE_ROWS, SPRITE_STEPS, SpriteAssets } from "@/game/units/content/SpriteLayers";

/** A picture of the unit sprites, cut into frames of `frame` pixels. */
function sprite(id: string, file: string, columns: number, rows: number, frame = 48): AssetType {
	return { id, type: "image", subtype: "spritesheet", url: `/sprites/${file}.png`, layout: { type: "grid", tileWidth: frame, tileHeight: frame, columns, rows } };
}

/** The sounds the game plays, every take of them, for the "sound" channel. */
const sounds = Object.values(SoundId)
	.flatMap(soundFiles)
	.map((file): AssetType => ({ id: soundAsset(file), type: "audio", subtype: "sound", url: `/audio/${file}.mp3` }));

/** The ones heard in a menu, which the title screen needs already. */
const menuSounds = sounds.filter(({ url }) => url.startsWith("/audio/ui/"));

/** A song of the game, for the "music" channel. */
function song(id: MusicId): AssetType {
	return { id: musicAsset(id), type: "audio", subtype: "music", url: `/audio/music/${id}.mp3` };
}

/** The title screen has its own, the battles share the rest. */
const titleSong = song(MusicId.TITLE);
const battleSongs = Object.values(MusicId)
	.filter((id) => id !== MusicId.TITLE)
	.map(song);

/** Bodies of the classes and heads the units and placements name, and a weapon for each weapon type. */
const bodies = [
	"citizen",
	...["dardan", "hasan", "ivan", "leona", "lina", "maksimo", "marven", "mikael", "elena"].map((figure) => `${figure}_citizen`),
	...["rich-boy", "rich-boy-blond", "rich-boy-dark", "rich-girl"].map((figure) => `${figure}_citizen`),
	"red-soldier_armored-knight"
];
const heads = [
	"dardan",
	"dardan-child",
	"elena",
	"generic-bearded",
	"generic-man",
	"generic-man-blond",
	"generic-woman",
	"generic-woman-short",
	"hasan",
	"hasan-child",
	"ivan",
	"leona",
	"lina",
	"maksimo",
	"maksimo-child",
	"marven",
	"marven-child",
	"mikael",
	"mikael-child",
	"red-soldier",
	"rich-boy",
	"rich-boy-blond",
	"rich-boy-dark",
	"rich-girl"
];
/** Figures that come finished: who is only seen in the cutscenes. */
const figures = ["enemies-npcs/merchant", "enemies-npcs/monk", "enemies-npcs/citizen-man", "enemies-npcs/citizen-woman", "enemies-npcs/market-woman", "story/silver-knight"];
const weapons = ["sword", "lance", "axe", "bow", "knife", "gauntlet", "battle-staff", "staff"];

/** How high the sheet of each title picture is; all are 640 pixels wide. */
const TITLE_SHEET_HEIGHTS: Record<(typeof TITLE_STAGES)[number], number> = { 1: 1174, 2: 1172 };

const titlePictures = TITLE_STAGES.flatMap((stage): AssetType[] => [
	{
		id: titleSheetAsset(stage),
		type: "image",
		subtype: "spritesheet",
		url: `/title/title-${stage}.png`,
		layout: { type: "grid", tileWidth: 640, tileHeight: TITLE_SHEET_HEIGHTS[stage], columns: 1, rows: 1 }
	},
	{ id: titleSceneAsset(stage), type: "json", url: `/data/title/title-${stage}.json` }
]);

const assetManifest: AssetManifest = {
	bundles: {
		// What the start screen shows: its emblem and the fonts it writes with. The game waits for this one before its
		// first frame, so nothing else belongs here.
		[START_BUNDLE]: [
			// Pixel fonts for the UI text. AssetLoader registers each as
			// `new FontFace("<id>", ...)`, so the CSS family name is the asset id.
			// UITheme picks which one is active - see src/game/ui/view/UITheme.ts.
			{
				id: "kenney-mini",
				type: "font",
				url: "/fonts/kenney-mini.ttf"
			},
			{
				id: "kenney-pixel",
				type: "font",
				url: "/fonts/kenney-pixel.ttf"
			},
			// Light, unlit and gold, side by side - see src/game/campaign/view/StartScreen.ts.
			{
				id: "start-emblem",
				type: "image",
				subtype: "spritesheet",
				url: "/title/emblem.png",
				layout: { type: "grid", tileWidth: 256, tileHeight: 256, columns: 3, rows: 1 }
			}
		],
		// The title screen, its menus and the settings - fetched behind the start
		// screen, which asks for a press once it is there.
		[TITLE_BUNDLE]: [
			// Kenney "Fantasy UI Borders", 1-bit alpha masks the UI feature tints and
			// nine-slices. Loaded as single-frame spritesheets so the raw image stays
			// reachable - a plain sprite hides it. See src/game/ui/view/NineSlice.ts.
			{
				id: "ui-frame",
				type: "image",
				subtype: "spritesheet",
				url: "/ui/default/border/panel-border-028.png",
				layout: { type: "grid", tileWidth: 48, tileHeight: 48, columns: 1, rows: 1 }
			},
			// The border nine-sliced around the selected row of a bare menu (the
			// title screen's) - see drawMenuFrame in src/game/ui/view/UIPanel.ts.
			{
				id: "ui-select",
				type: "image",
				subtype: "spritesheet",
				url: "/ui/default/transparent-center/panel-transparent-center-028.png",
				layout: { type: "grid", tileWidth: 48, tileHeight: 48, columns: 1, rows: 1 }
			},
			// The same flourish with its tail fading out - one on each side of the
			// phase banner (see src/game/turn/view/PhaseBanner.ts). Not 1-bit: the
			// fade is a real alpha ramp, which the tint keeps.
			{
				id: "ui-divider-fade",
				type: "image",
				subtype: "spritesheet",
				url: "/ui/default/divider-fade/divider-fade-000.png",
				layout: { type: "grid", tileWidth: 96, tileHeight: 22, columns: 1, rows: 1 }
			},
			// The chapters in order, each naming its scenario and map - see
			// src/game/campaign.
			{
				id: "campaign",
				type: "json",
				url: "/data/campaign/campaign.json"
			},
			// The title picture, one sheet of parts and one list of them per stage,
			// drawn by tools/art-generator/title - see src/game/campaign.
			...titlePictures,
			// What the menus sound like, the title's song, and the list that says where
			// each song wraps.
			...menuSounds,
			{ id: MUSIC_LIST_ASSET, type: "json", url: "/audio/music.json" },
			titleSong
		],
		// Everything a battle needs - fetched behind the title.
		[BATTLE_BUNDLE]: [
			{
				// The tileset of the chapters' maps, drawn by tools/art-generator/tileset,
				// which also writes this layout to its output/asset-manifest-entry.json.
				id: "vigilans-24",
				type: "image",
				subtype: "spritesheet",
				url: "/tilesets/vigilans-24.webp",
				layout: {
					type: "grid",
					tileWidth: 24,
					tileHeight: 24,
					columns: 48,
					rows: 103
				}
			},
			// Which of its tiles move, and how - see src/game/map/content/TileAnimations.ts.
			{
				id: "animations-vigilans-24",
				type: "json",
				url: "/data/tilesets/vigilans-24.animations.json"
			},
			{
				// Packed 1-bit tilesheet: 49 columns, no gutter, art on transparency.
				// The turn counter's digits and the unused Level-01 sketches.
				id: "kenney-1bit",
				type: "image",
				subtype: "spritesheet",
				url: "/tilesets/kenney-1bit-packed.png",
				layout: {
					type: "grid",
					tileWidth: 16,
					tileHeight: 16,
					columns: 49,
					rows: 22
				}
			},
			// How the units look, drawn by tools/art-generator/sprites: layers that are
			// put together per unit, and figures that come finished - see
			// src/game/units/content/SpriteLayers.ts. Only what the game's units wear is
			// loaded; test/tools/GeneratedAssets.spec.ts finds what is missing. Finished
			// figures are SPRITE_STEPS by SPRITE_ROWS frames of FIGURE_FRAME pixels.
			{ id: SpriteAssets.layers, type: "json", url: "/sprites/modular/modular.json" },
			sprite(SpriteAssets.shadow, "modular/shadow-small", 1, 1),
			...bodies.map((id) => sprite(SpriteAssets.body(id), `modular/bodies/${id}`, SPRITE_STEPS, 10)),
			...heads.map((id) => sprite(SpriteAssets.head(id), `modular/heads/${id}`, 3, 1)),
			...figures.map((id) => sprite(SpriteAssets.figure(id), id, SPRITE_STEPS, SPRITE_ROWS, FIGURE_FRAME)),
			...weapons.map((id) => sprite(SpriteAssets.weapon(id), `modular/weapons/${id}`, 4, 1)),
			// Made by tools/sound-generator; which ones, and when they are heard, is
			// src/game/sound.
			...sounds.filter((sound) => !menuSounds.includes(sound)),
			// The battles' songs.
			...battleSongs,
			// The game's rulebook: the shared catalogs every unit sheet resolves
			// against. Seeded into the catalog registry by the UnitsFeature - see
			// src/game/units/content/UnitCatalog.ts.
			{
				id: "catalog-classes",
				type: "json",
				url: "/data/catalog/classes.json"
			},
			{
				id: "catalog-weapons",
				type: "json",
				url: "/data/catalog/weapons.json"
			},
			{
				id: "catalog-items",
				type: "json",
				url: "/data/catalog/items.json"
			},
			// Scenario content, one document of each kind per scenario under
			// `<kind>-<scenario>`. A deployment names the units it puts on the map, and
			// each is looked up as `unit-<id>`, so a new character is a sheet plus an
			// entry here - no TypeScript changes.
			{
				id: "deployment-bellum-duel",
				type: "json",
				url: "/data/deployments/bellum-duel.deployment.json"
			},
			{
				id: "deployment-bellum-brawl",
				type: "json",
				url: "/data/deployments/bellum-brawl.deployment.json"
			},
			{
				id: "deployment-bellum-soldier",
				type: "json",
				url: "/data/deployments/bellum-soldier.deployment.json"
			},
			// The scenes before and after the battles - only the scenarios that have any.
			{
				id: "cutscenes-bellum-duel",
				type: "json",
				url: "/data/cutscenes/bellum-duel.cutscenes.json"
			},
			{
				id: "cutscenes-bellum-brawl",
				type: "json",
				url: "/data/cutscenes/bellum-brawl.cutscenes.json"
			},
			{
				id: "cutscenes-bellum-soldier",
				type: "json",
				url: "/data/cutscenes/bellum-soldier.cutscenes.json"
			},
			// The eight Vigilant Knights, keyed by their wiki slug, and their enemies. A
			// deployment can place one sheet several times (see the `id` on a placement).
			{
				id: "unit-dardan-niveli",
				type: "json",
				url: "/data/units/dardan-niveli.unit.json"
			},
			{
				id: "unit-hasan-eyletmez",
				type: "json",
				url: "/data/units/hasan-eyletmez.unit.json"
			},
			{
				id: "unit-maksimo-auditore",
				type: "json",
				url: "/data/units/maksimo-auditore.unit.json"
			},
			{
				id: "unit-ivan-grussinskin",
				type: "json",
				url: "/data/units/ivan-grussinskin.unit.json"
			},
			{
				id: "unit-leona-kaori",
				type: "json",
				url: "/data/units/leona-kaori.unit.json"
			},
			{
				id: "unit-lina-yukari",
				type: "json",
				url: "/data/units/lina-yukari.unit.json"
			},
			{
				id: "unit-mikael-flaco",
				type: "json",
				url: "/data/units/mikael-flaco.unit.json"
			},
			{
				id: "unit-marven-camini",
				type: "json",
				url: "/data/units/marven-camini.unit.json"
			},
			{
				id: "unit-hasan-duel",
				type: "json",
				url: "/data/units/hasan-duel.unit.json"
			},
			{
				id: "unit-older-child",
				type: "json",
				url: "/data/units/older-child.unit.json"
			},
			{
				id: "unit-older-child-leader",
				type: "json",
				url: "/data/units/older-child-leader.unit.json"
			},
			{
				id: "unit-red-soldier",
				type: "json",
				url: "/data/units/red-soldier.unit.json"
			},
			// The houses on the map, who is in and what they hand over - see
			// src/game/visit.
			{
				id: "houses-bellum-duel",
				type: "json",
				url: "/data/houses/bellum-duel.houses.json"
			},
			{
				id: "houses-bellum-brawl",
				type: "json",
				url: "/data/houses/bellum-brawl.houses.json"
			},
			{
				id: "houses-bellum-soldier",
				type: "json",
				url: "/data/houses/bellum-soldier.houses.json"
			},
			// The locked doors and chests on the map, and what the chests hold - see
			// src/game/locks.
			{
				id: "locks-bellum-duel",
				type: "json",
				url: "/data/locks/bellum-duel.locks.json"
			},
			{
				id: "locks-bellum-brawl",
				type: "json",
				url: "/data/locks/bellum-brawl.locks.json"
			},
			{
				id: "locks-bellum-soldier",
				type: "json",
				url: "/data/locks/bellum-soldier.locks.json"
			},
			// Who may talk to whom, and the script they speak - see src/game/talk.
			{
				id: "conversations-bellum-duel",
				type: "json",
				url: "/data/conversations/bellum-duel.conversations.json"
			},
			{
				id: "conversations-bellum-brawl",
				type: "json",
				url: "/data/conversations/bellum-brawl.conversations.json"
			},
			{
				id: "conversations-bellum-soldier",
				type: "json",
				url: "/data/conversations/bellum-soldier.conversations.json"
			},
			// The tile maps the chapters are fought on, `map-<name>` as the campaign
			// sheet names them; MapState builds whichever the chapter asks for.
			// Chapter 01 "Every End...": fights 1 and 2 are fought on the market
			// square. Both chapter maps come from tools/art-generator/tileset/chapters.py.
			{
				id: "map-market-square",
				type: "json",
				url: "/data/maps/market-square.tilemap.json"
			},
			// Fight 3 is fought in the burning orphanage's yard.
			{
				id: "map-bellum-orphanage-war",
				type: "json",
				url: "/data/maps/bellum-orphanage-war.tilemap.json"
			},
			// Only a scene plays here: the way through the burning town to the orphanage.
			{
				id: "map-bellum-burning-streets",
				type: "json",
				url: "/data/maps/bellum-burning-streets.tilemap.json"
			},
			// Only a scene plays here: the bunker under the town.
			{
				id: "map-bellum-bunker",
				type: "json",
				url: "/data/maps/bellum-bunker.tilemap.json"
			},
			// Only a scene plays here: the market square on the morning after.
			{
				id: "map-bellum-ruins",
				type: "json",
				url: "/data/maps/bellum-ruins.tilemap.json"
			},
			// The Level-01 sketches of the market and of the orphanage, unused.
			{
				id: "map-bellum-market",
				type: "json",
				url: "/data/maps/bellum-market.tilemap.json"
			},
			{
				id: "map-bellum-orphanage",
				type: "json",
				url: "/data/maps/bellum-orphanage.tilemap.json"
			}
		]
	}
};

export { assetManifest };
