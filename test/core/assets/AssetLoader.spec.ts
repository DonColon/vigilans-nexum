import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { AssetLoader } from "@/core/assets/AssetLoader";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { BundleProgressEvent } from "@/core/assets/BundleEvents";
import { EventBus } from "@/core/events/EventBus";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";

/** Fetching a bundle: what arrives in storage, and how its progress is told. */
suite("Asset Loader Test Suite", () => {
	const events = ServiceRegistry.get<EventBus>(EventBus);
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
	const manifest = {
		bundles: {
			two: [
				{ id: "loader-one", type: "json" as const, url: "/one.json" },
				{ id: "loader-two", type: "json" as const, url: "/two.json" }
			]
		}
	};
	const answer = (url: unknown) => new Response(JSON.stringify({ url }));

	let progress: BundleProgressEvent[] = [];
	let loaded: string[] = [];
	let stop: (() => void)[] = [];

	beforeEach(() => {
		progress = [];
		loaded = [];
		stop = [events.subscribe("bundleProgress", (event) => progress.push(event)), events.subscribe("bundleLoaded", (event) => loaded.push(event.bundle))];
	});

	afterEach(() => {
		stop.forEach((unsubscribe) => unsubscribe());
		assets.deleteJson("loader-one");
		assets.deleteJson("loader-two");
		vi.unstubAllGlobals();
	});

	const expectWhole = () => {
		events.processQueue();

		expect(assets.getJson("loader-one")).toStrictEqual({ url: "/one.json" });
		expect(assets.getJson("loader-two")).toStrictEqual({ url: "/two.json" });
		expect(progress.map((event) => event.progress)).toStrictEqual([25, 50, 75, 100]);
		expect(loaded).toStrictEqual(["two"]);
	};

	test("Every asset counts twice towards the progress: fetched, then set up", async () => {
		vi.stubGlobal(
			"fetch",
			vi.fn((url) => Promise.resolve(answer(url)))
		);

		await new AssetLoader("loader-test", { manifest, useCache: false }).load("two");

		expectWhole();
	});

	test("Through the cache the progress is the same", async () => {
		const stored = new Map<unknown, Response>();
		const cache = {
			add: (url: unknown) => Promise.resolve(void stored.set(url, answer(url))),
			match: (url: unknown) => Promise.resolve(stored.get(url))
		};
		vi.stubGlobal("caches", { open: () => Promise.resolve(cache) });

		await new AssetLoader("loader-test", { manifest, useCache: true }).load("two");

		expectWhole();
	});

	test("A file that cannot be fetched fails the bundle", async () => {
		vi.stubGlobal(
			"fetch",
			vi.fn(() => Promise.reject(new TypeError("offline")))
		);

		await expect(new AssetLoader("loader-test", { manifest, useCache: false }).load("two")).rejects.toThrow("offline");

		events.processQueue();
		expect(loaded).toStrictEqual([]);
	});
});
