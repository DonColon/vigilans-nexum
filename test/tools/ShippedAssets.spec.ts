// @vitest-environment node
import { afterEach, beforeEach, expect, suite, test } from "vitest";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { AssetManifest } from "../../src/core/assets/AssetManifest";
import { shippedAssets } from "../../tools/shippedAssets";

/** The build step that leaves out what the game does not load. */
suite("Shipped Assets Test Suite", () => {
	let assets: string;

	const manifest = (...urls: string[]): AssetManifest => ({ bundles: { Spec: urls.map((url) => ({ id: url, type: "json", url })) } });

	beforeEach(() => {
		assets = mkdtempSync(join(tmpdir(), "vn-assets-"));

		for (const path of ["ui/panel.png", "ui/unused.png", "ui/CREDITS.txt", "tilesets/index.png", "tilesets/CREDITS.txt", "icons/icon.png", "manifest.json"]) {
			mkdirSync(join(assets, path, ".."), { recursive: true });
			writeFileSync(join(assets, path), "");
		}
	});

	afterEach(() => rmSync(assets, { recursive: true, force: true }));

	test("A build takes what the manifest loads with its credits, and what the page needs", () => {
		expect(shippedAssets(manifest("/ui/panel.png"), assets)).toStrictEqual(["icons", "manifest.json", "ui/CREDITS.txt", "ui/panel.png"]);
	});

	test("A file loaded under two ids is taken once", () => {
		expect(shippedAssets(manifest("/ui/panel.png", "/ui/panel.png"), assets).filter((path) => path === "ui/panel.png")).toHaveLength(1);
	});

	test("A file the manifest names but nobody made stops the build", () => {
		expect(() => shippedAssets(manifest("/ui/panel.png", "/ui/missing.png"), assets)).toThrow(/ui\/missing\.png/);
	});
});
