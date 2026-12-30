import { cpSync, existsSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { runnerImport } from "vite";
import type { Plugin } from "vite";
import type { AssetManifest } from "../src/core/assets/AssetManifest.ts";

/** What the page itself needs, next to what the game loads: the web app manifest and its icons. */
const PAGE_FILES = ["manifest.json", "icons"];

/** The licence of a folder's art, shipped with whatever is taken from that folder. */
const CREDITS = "CREDITS.txt";

/**
 * What a build takes out of `assets`, relative to it: the files the manifest
 * loads, the credits beside them, and what the page needs. Everything else
 * there waits for its use, or is a picture to look things up in. Throws when a
 * file the manifest names is missing.
 */
export function shippedAssets(manifest: AssetManifest, assets: string): string[] {
	const loaded = Object.values(manifest.bundles)
		.flat()
		.map(({ url }) => url.replace(/^\//, ""));
	const missing = loaded.filter((path) => !existsSync(join(assets, path)));

	if (missing.length > 0) {
		throw new Error(`The asset manifest names files that do not exist: ${missing.join(", ")}`);
	}

	const folders = new Set(loaded.map((path) => path.split("/")[0]));
	const credits = readdirSync(assets, { withFileTypes: true })
		.filter((entry) => entry.isDirectory() && folders.has(entry.name) && existsSync(join(assets, entry.name, CREDITS)))
		.map(({ name }) => `${name}/${CREDITS}`);

	return [...new Set([...loaded, ...credits, ...PAGE_FILES])].sort();
}

/**
 * Vite plugin: copies only the shipped assets into a build, in place of the
 * whole public directory (`build.copyPublicDir` has to be off). The service
 * worker stores every file of the build, so each one left out is one no player
 * downloads. The dev server is not touched and serves everything.
 */
export function shipAssets(): Plugin {
	let assets = "";
	let outDir = "";

	return {
		name: "vigilans-shipped-assets",
		apply: "build",
		configResolved(config) {
			assets = config.publicDir;
			outDir = resolve(config.root, config.build.outDir);
		},
		// Before closeBundle, where the service worker lists what the build holds.
		async writeBundle() {
			const { module } = await runnerImport<{ assetManifest: AssetManifest }>(resolve(assets, "../asset.manifest.ts"), { resolve: { tsconfigPaths: true } });
			const files = shippedAssets(module.assetManifest, assets);

			for (const file of files) {
				cpSync(join(assets, file), join(outDir, file), { recursive: true });
			}

			this.info?.(`${files.length} assets copied`);
		}
	};
}
