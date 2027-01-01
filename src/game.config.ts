import { GameConfiguration } from "@/core/Game";
import { assetManifest } from "@/asset.manifest";
import { StartState } from "@/game/campaign";
import { START_BUNDLE } from "@/game/campaign/content/Bundles";

const gameConfiguration: GameConfiguration = {
	id: "vigilans-nexum",
	maxFPS: 60,
	savegameSlots: 8,
	// The start screen first, with no more than the fonts it writes with, so that
	// it is up at once. The campaign feature fetches the rest behind it - the title
	// screen, then every chapter's content - and takes it from there to the title,
	// the chapter card and the battle map.
	initial: {
		state: StartState,
		bundle: START_BUNDLE
	},
	eventBus: {
		history: {
			enabled: true,
			maxSize: 100
		}
	},
	inputDevice: {
		gamepad: {
			axisThreshold: 0.5,
			deadZone: 0.1
		},
		buffer: {
			bufferFrames: 5,
			bufferTime: 200
		}
	},
	assetLoader: {
		manifest: assetManifest,
		useCache: true
	},
	// Version 3: one store, the framework's savegames keyed by their slot id;
	// the campaign's run is part of the same record (see src/database.schema.ts).
	// A store's key is fixed when it is created, so changing one is an upgrade,
	// and a store no longer listed here is dropped on the next.
	localDatabase: {
		version: 3,
		repositories: {
			savegames: {
				key: "id"
			}
		}
	},
	display: {
		// The title's dark ground (TitleTheme.background), for the moment before the first frame.
		background: "#0d1120",
		// 16:9, about 27x15 tiles at MapTheme.cellSize (48) - the view a 3DS Fire
		// Emblem has. A bigger map scrolls with the cursor, a smaller one is centred.
		dimension: {
			width: 1280,
			height: 720
		},
		layers: {
			1: "background",
			2: "gameplay",
			3: "ui"
		}
	},
	audioDevice: {
		channels: ["sound", "music", "voice"]
	},
	// The browser language picks the locale; German is the fallback for any key a
	// less complete translation is missing, and for a language we do not ship.
	i18n: {
		fallbackLocale: "de"
	}
};

export { gameConfiguration };
