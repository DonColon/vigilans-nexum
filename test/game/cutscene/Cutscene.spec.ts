import { afterEach, expect, suite, test, vi } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { Display } from "@/core/graphics/Display";
import { getI18n } from "@/core/i18n/I18n";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { ActorData, CutsceneComponent, CutsceneData } from "@/game/cutscene/components/CutsceneComponent";
import { CutsceneScript, CutscenesDocument, CutsceneStep, isSpoken, parseCutscenes, SceneKind, sceneOf, WALK_PACE } from "@/game/cutscene/content/Cutscenes";
import { castOf } from "@/game/cutscene/rules/Cast";
import { aged, begun, durationOf, EXCHANGE_MS, HOP_MS, linesFrom, opensDark, pathThrough, SKIP_HOLD_MS, walkProgress } from "@/game/cutscene/rules/Staging";
import { actorPose, actorTile, CutsceneTheme, drawSkipHint, hopRise, sceneDialog, trembleShift } from "@/game/cutscene/view/CutsceneView";
import { GridComponent } from "@/game/map/components/GridComponent";
import { mapAsset } from "@/game/map/content/Scenario";
import { isPassable } from "@/game/map/content/Terrain";
import { parseTileMapDocument, TileMapDocument } from "@/game/map/content/TileMapFormat";
import { UnitFaction } from "@/game/units/components/UnitComponent";
import { deploymentAsset, parseDeployment } from "@/game/units/content/Deployments";
import { Facing } from "@/game/units/content/Facing";
import { SpriteAssets } from "@/game/units/content/SpriteLayers";
import { loadUnitCatalogs } from "@/game/units/content/UnitCatalog";
import { buildUnit, placedUnit, UnitDocument } from "@/game/units/content/UnitSheets";
import { DialogSide } from "@/game/ui/view/UILayout";
import { PoseRow } from "@/game/units/view/UnitPose";
import layers from "@/assets/sprites/modular/modular.json";

/** What a scene is made of and what its steps do to it - all pure - and the scenes the game ships. */
suite("Cutscene Test Suite", () => {
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);

	const actor = (change: Partial<ActorData> = {}): ActorData =>
		({
			id: "dardan",
			name: "Dardan",
			calledBy: "Dardan",
			sprite: "dardan",
			className: "citizen",
			faction: UnitFaction.PLAYER,
			weapon: "",
			column: 2,
			row: 3,
			facing: Facing.DOWN,
			hidden: false,
			lying: false,
			path: [],
			walked: 0,
			pace: 0,
			gaze: "",
			hopping: 0,
			trembling: 0,
			exchange: [],
			exchanged: 0,
			exchangeFacing: "down",
			...change
		}) as ActorData;
	const scene = (...actors: ActorData[]): CutsceneData => CutsceneComponent.opening("duel", SceneKind.OPENING, actors);
	const walk = (to: [number, number][], more = {}): CutsceneStep => ({ type: "walk", actor: "dardan", to, ...more });

	afterEach(() => {
		vi.restoreAllMocks();
	});

	suite("The steps", () => {
		test("A walk goes tile by tile through its corners and ends looking the way it went", () => {
			const step = walk([
				[4, 3],
				[4, 2]
			]);
			const going = begun(scene(actor()), step);

			expect(pathThrough({ column: 2, row: 3 }, [[3, 4]])).toStrictEqual([
				{ column: 2, row: 3 },
				{ column: 3, row: 3 },
				{ column: 3, row: 4 }
			]);
			expect(durationOf(step, [actor()])).toBe(3 * WALK_PACE);

			const half = aged(going, 1.5 * WALK_PACE).actors[0];
			expect(walkProgress(half)).toBeCloseTo(0.5);
			expect(actorTile(half)).toStrictEqual({ column: 3.5, row: 3 });
			expect(actorPose(half, 0).row).toBe(PoseRow.WALK_RIGHT);

			expect(aged(going, 3 * WALK_PACE).actors[0]).toMatchObject({ column: 4, row: 2, facing: Facing.UP, path: [] });
		});

		test("A step back keeps looking where it is told to", () => {
			const back = begun(scene(actor()), walk([[3, 3]], { facing: Facing.LEFT, pace: 100 }));

			expect(actorPose(aged(back, 50).actors[0], 0).row).toBe(PoseRow.IDLE);
			expect(aged(back, 100).actors[0]).toMatchObject({ column: 3, facing: Facing.LEFT });
		});

		test("A walk to where somebody stands already is none", () => {
			expect(begun(scene(actor()), walk([[2, 3]])).actors[0].path).toStrictEqual([]);
			expect(durationOf(walk([[2, 3]]), [actor()])).toBe(0);
			expect(durationOf(walk([[2, 3]]), [])).toBe(0);
		});

		test("Facing, hopping, showing and arming change only whom they name", () => {
			const steps: CutsceneStep[] = [
				{ type: "face", actors: ["dardan"], facing: Facing.UP },
				{ type: "hop", actors: ["dardan"], times: 2 },
				{ type: "show", actors: ["dardan"], shown: false },
				{ type: "arm", actor: "dardan", weapon: "axe" }
			];
			const together: CutsceneStep = { type: "together", steps: steps as never };
			const after = begun(scene(actor(), actor({ id: "hasan" })), together);

			expect(after.actors[0]).toMatchObject({ facing: Facing.UP, hopping: 2 * HOP_MS, hidden: true, weapon: "axe" });
			expect(after.actors[1]).toStrictEqual(actor({ id: "hasan" }));
			expect(durationOf(together, after.actors)).toBe(2 * HOP_MS);
			expect(aged(after, HOP_MS).actors[0].hopping).toBe(HOP_MS);
		});

		test("The curtain falls over its time, and at once when it has none", () => {
			const falling = begun(scene(), { type: "fade", to: "black", duration: 400 });

			expect(aged(falling, 100).dark).toBeCloseTo(0.25);
			expect(aged(falling, 500).dark).toBe(1);
			expect(begun(scene(), { type: "fade", to: "black", duration: 0 }).dark).toBe(1);
			expect(aged(begun({ ...scene(), dark: 1, darkTarget: 1 }, { type: "fade", to: "clear", duration: 400 }), 300).dark).toBeCloseTo(0.25);
		});

		test("Whoever is knocked down lies there until told to get up", () => {
			const down = begun(scene(actor()), { type: "lie", actors: ["dardan"], lying: true });

			expect(aged(down, 5000).actors[0].lying).toBe(true);
			expect(begun(down, { type: "lie", actors: ["dardan"], lying: false }).actors[0].lying).toBe(false);
		});

		test("Two figures trade places: each stands where the other stood, and looks where it looked", () => {
			const one = actor();
			const other = actor({ id: "leona", column: 9, row: 3, facing: "down" });
			const both = scene(one, other);
			const step: CutsceneStep = { type: "exchange", actors: [one.id, other.id] };
			const trading = begun(both, step);

			expect(durationOf(step, [])).toBe(EXCHANGE_MS);
			expect(aged(trading, EXCHANGE_MS / 2 - 100).actors[0]).toMatchObject({ column: one.column, row: one.row });
			expect(actorTile(aged(trading, 10).actors[0])).toStrictEqual({ column: one.column, row: one.row });
			expect(actorTile(aged(trading, EXCHANGE_MS - 10).actors[0])).toStrictEqual({ column: other.column, row: other.row });

			const traded = aged(trading, EXCHANGE_MS).actors;
			expect(traded[0]).toMatchObject({ column: other.column, row: other.row, facing: other.facing, exchange: [] });
			expect(traded[1]).toMatchObject({ column: one.column, row: one.row, facing: one.facing, exchange: [] });
			expect(begun(both, { type: "exchange", actors: [one.id, "nobody"] }).actors[0]).toStrictEqual(one);
		});

		test("A figure that trembles is thrown to both sides until it is over, and the scene goes on meanwhile", () => {
			const one = actor();
			const shaking = begun(scene(one), { type: "tremble", actors: [one.id], duration: 300 });
			const shifts = Array.from({ length: 30 }, (_, index) => trembleShift(aged(shaking, index * 10).actors[0].trembling));

			expect(durationOf({ type: "tremble", actors: [one.id], duration: 300 }, [])).toBe(0);
			expect(Math.max(...shifts)).toBeGreaterThan(0);
			expect(Math.min(...shifts)).toBeLessThan(0);
			expect(trembleShift(aged(shaking, 400).actors[0].trembling)).toBe(0);
		});

		test("A scene begins behind the curtain when it goes black before anything else happens", () => {
			const black: CutsceneStep = { type: "fade", to: "black", duration: 0 };

			expect(opensDark([black])).toBe(true);
			expect(opensDark([{ type: "music", song: "" }, black])).toBe(true);
			expect(opensDark([{ type: "wait", duration: 1 }, black])).toBe(false);
			expect(opensDark([{ type: "fade", to: "black", duration: 500 }])).toBe(false);
			expect(opensDark([])).toBe(false);
		});

		test("A colour comes over its time, goes the same way, and keeps its name until it is gone", () => {
			const reddening = begun(scene(), { type: "tint", color: "#ff0000", duration: 400 });

			expect(durationOf({ type: "tint", color: "#ff0000", duration: 400 }, [])).toBe(400);
			expect(aged(reddening, 100)).toMatchObject({ tint: "#ff0000", tinted: 0.25 });

			const red = aged(reddening, 500);
			expect(red.tinted).toBe(1);
			expect(aged(begun(red, { type: "tint", color: "", duration: 400 }), 300)).toMatchObject({ tint: "#ff0000", tinted: 0.25 });
			expect(begun(red, { type: "tint", color: "", duration: 0 }).tinted).toBe(0);
		});

		test("The ground trembles while the steps go on", () => {
			expect(durationOf({ type: "shake", duration: 400 }, [])).toBe(0);
		});

		test("Lines that follow each other share a textbox", () => {
			const text = { en: "Hello" };
			const steps: CutsceneStep[] = [
				{ type: "narrate", text },
				{ type: "say", speaker: "dardan", text },
				{ type: "wait", duration: 1 },
				{ type: "narrate", text }
			];

			expect(linesFrom(steps, 0)).toHaveLength(2);
			expect(linesFrom(steps, 2)).toHaveLength(0);
			expect(linesFrom(steps, 3)).toHaveLength(1);
		});
	});

	suite("The view", () => {
		const viewport = new Display("cutscene-view", { dimension: { width: 1280, height: 720 }, layers: { 1: "ui" } });

		test("The textbox names the speaker, and makes way for one it would cover", () => {
			const text = { en: "Hello", de: "Hallo" };
			const request = sceneDialog(
				[
					{ type: "narrate", text },
					{ type: "say", speaker: "high", text },
					{ type: "say", speaker: "low", text }
				],
				[actor({ id: "high", name: "Highland", calledBy: "High", row: 6 }), actor({ id: "low", name: "Lowland", calledBy: "Low", row: 15 })],
				10,
				viewport.getViewportDimension(),
				"de",
				"en"
			);

			expect(request.pages).toStrictEqual(["Hallo", "Hallo", "Hallo"]);
			expect(request.speakers).toStrictEqual(["", "High", "Low"]);
			expect(request.portraits?.map(({ sprite }) => sprite)).toStrictEqual(["", "dardan", "dardan"]);
			expect(request.sides).toStrictEqual([DialogSide.BOTTOM, DialogSide.BOTTOM, DialogSide.TOP]);

			const alone = sceneDialog([{ type: "narrate", text }], [actor({ row: 6 }), actor({ row: 15, hidden: true })], 10, viewport.getViewportDimension(), "de", "en");
			expect(alone.sides).toStrictEqual([DialogSide.BOTTOM]);

			const low = sceneDialog([{ type: "narrate", text }], [actor({ row: 10 }), actor({ row: 15 })], 10, viewport.getViewportDimension(), "de", "en");
			expect(low.sides).toStrictEqual([DialogSide.TOP]);
		});

		test("A hop leaves the ground and comes back to it", () => {
			expect(hopRise(0)).toBe(0);
			expect(hopRise(HOP_MS / 2)).toBe(CutsceneTheme.hopHeight);
		});

		test("The bar under the skip hint fills while the button is held", () => {
			const graphics = viewport.getLayer("ui");
			vi.spyOn(graphics, "fillText").mockImplementation(() => undefined);
			const fill = vi.spyOn(graphics, "fillRectangle").mockReturnValue(graphics);

			drawSkipHint(graphics, "Skip", viewport.getViewportDimension(), 0);
			expect(fill).not.toHaveBeenCalled();

			drawSkipHint(graphics, "Skip", viewport.getViewportDimension(), SKIP_HOLD_MS / 2);
			expect(fill.mock.calls[0][0].getWidth()).toBe(CutsceneTheme.skipBarWidth / 2);
		});
	});

	suite("The document", () => {
		const cast = [{ id: "dardan", unit: "dardan-niveli", at: [1, 1], facing: "down" }];
		const documentOf = (change: object): CutscenesDocument =>
			({ format: "vigilans-cutscenes", version: 1, scenes: { opening: { camera: [1, 1], cast, steps: [{ type: "wait", duration: 1 }], ...change } } }) as never;

		test.each([
			["two figures of one id", { cast: [...cast, ...cast] }, "share an id"],
			["no steps", { steps: [] }, "needs steps"],
			["a weapon there is not", { cast: [{ ...cast[0], weapon: "pan" }] }, "pan"],
			["somebody who is not there", { steps: [{ type: "hop", actors: ["nobody"] }] }, "nobody"],
			["a speaker who is not there", { steps: [{ type: "say", speaker: "nobody", text: { en: "x" } }] }, "nobody"],
			["a line without text", { steps: [{ type: "narrate", text: {} }] }, "has no text"],
			["a walk to nowhere", { steps: [{ type: "walk", actor: "dardan", to: [] }] }, "walks nowhere"],
			["a facing there is not", { steps: [{ type: "face", actors: ["dardan"], facing: "north" }] }, "north"],
			["a view of nothing", { steps: [{ type: "camera" }] }, "no tile"],
			["a fade to nothing", { steps: [{ type: "fade", to: "white", duration: 1 }] }, "fades to nothing"],
			["a wait without an end", { steps: [{ type: "wait" }] }, "no duration"],
			["a shake without an end", { steps: [{ type: "shake" }] }, "no duration"],
			["a colour that is none", { steps: [{ type: "tint", color: "red", duration: 1 }] }, "red"],
			["somebody without a sheet or a name", { cast: [{ id: "dardan", at: [1, 1], facing: "down" }] }, "neither"],
			["an unknown song", { steps: [{ type: "music", song: "polka" }] }, "polka"],
			["a song from before its beginning", { steps: [{ type: "music", song: "battle-map", from: -1 }] }, "battle-map"],
			["an exchange of one", { steps: [{ type: "exchange", actors: ["dardan", "dardan"] }] }, "two"],
			["a tremble without an end", { steps: [{ type: "tremble", actors: ["dardan"] }] }, "no duration"],
			["an unknown sound", { steps: [{ type: "sound", sound: "boing" }] }, "boing"],
			["talk inside a together", { steps: [{ type: "together", steps: [{ type: "narrate", text: { en: "x" } }] }] }, "speaks inside"],
			["an unknown weapon in a hand", { steps: [{ type: "arm", actor: "dardan", weapon: "pan" }] }, "pan"],
			["a place without a tile", { steps: [{ type: "map", map: "market-square" }] }, "shows no place"],
			["somebody put nowhere", { steps: [{ type: "place", actor: "dardan", at: [1, 2], facing: "north" }] }, "puts somebody nowhere"],
			["an unknown step", { steps: [{ type: "dance" }] }, "dance"]
		])("is refused with %s", (_, change, message) => {
			expect(() => parseCutscenes(documentOf(change))).toThrow(message);
		});

		test("is refused with a scene or a format nobody knows", () => {
			expect(() => parseCutscenes({ ...documentOf({}), scenes: { interlude: documentOf({}).scenes.opening } as never })).toThrow("interlude");
			expect(() => parseCutscenes({ ...documentOf({}), version: 2 as never })).toThrow("version 2");
		});

		test("A scenario without scenes, or with ones that cannot be read, has none", () => {
			const error = vi.spyOn(console, "error").mockImplementation(() => undefined);
			assets.setJson("cutscenes-broken", documentOf({ steps: [] }));

			expect(sceneOf(assets, "nowhere", SceneKind.OPENING)).toBeNull();
			expect(error).not.toHaveBeenCalled();
			expect(sceneOf(assets, "broken", SceneKind.OPENING)).toBeNull();
			expect(error).toHaveBeenCalledOnce();
			expect(sceneOf(assets, "bellum-brawl", SceneKind.TAKEOVER)).toBeNull();
		});

		test("Somebody who is never a unit needs no sheet, and only a voice no looks", () => {
			const [trader, voice] = castOf(
				assets,
				[
					{ id: "trader", name: { de: "Händler", en: "Trader" }, sprite: "enemies-npcs/merchant", side: "neutral", at: [1, 2], facing: "right" },
					{ id: "voice", name: { de: "Stimme", en: "Voice" }, at: [1, 3], facing: "right", hidden: true }
				],
				"de",
				"en"
			);

			expect(trader).toMatchObject({ name: "Händler", sprite: "enemies-npcs/merchant", className: "citizen", faction: "neutral" });
			expect(voice).toMatchObject({ name: "Stimme", sprite: "" });
		});

		test("Whoever has clothes of their own wears them, and the others what their class wears", () => {
			assets.setJson(SpriteAssets.layers, layers);

			const [dardan, soldier] = castOf(
				assets,
				[
					{ id: "dardan", unit: "dardan-niveli", sprite: "dardan-child", at: [1, 2], facing: "left", weapon: "sword" },
					{ id: "soldier", unit: "red-soldier", name: { de: "Soldat", en: "Soldier" }, side: "enemy", at: [3, 4], facing: "up", hidden: true }
				],
				"de",
				"en"
			);

			expect(dardan).toMatchObject({
				name: "Dardan Niveli",
				calledBy: "Dardan",
				sprite: "dardan-child",
				className: "citizen",
				faction: "player",
				weapon: "sword",
				column: 1,
				row: 2,
				hidden: false
			});
			expect(soldier).toMatchObject({ name: "Soldat", calledBy: "Soldat", className: "armored-knight", faction: "enemy", weapon: "", hidden: true });
		});
	});

	suite("The shipped scenes", () => {
		const shipped: [string, string, CutsceneScript][] = (
			[
				["bellum-duel", "market-square"],
				["bellum-brawl", "market-square"],
				["bellum-soldier", "bellum-orphanage-war"]
			] as const
		).flatMap(([scenario, map]) =>
			Object.values(SceneKind).flatMap((kind) =>
				sceneOf(assets, scenario, kind) === null ? [] : [[`${scenario} ${kind}`, map, sceneOf(assets, scenario, kind) as CutsceneScript] as [string, string, CutsceneScript]]
			)
		);

		test("are the ones of the three fights", () => {
			expect(shipped.map(([name]) => name)).toStrictEqual([
				"bellum-duel opening",
				"bellum-duel closing",
				"bellum-duel defeat",
				"bellum-brawl opening",
				"bellum-brawl closing",
				"bellum-soldier opening",
				"bellum-soldier takeover"
			]);
		});

		test.each(["bellum-duel", "bellum-brawl", "bellum-soldier"])("the opening of %s leaves everybody where the battle starts, with the weapon they fight with", (scenario) => {
			const { cast, steps } = sceneOf(assets, scenario, SceneKind.OPENING) as CutsceneScript;
			loadUnitCatalogs(assets);
			getI18n().setLocale("de");

			let data = CutsceneComponent.opening("", SceneKind.OPENING, castOf(assets, cast, "de", "en"));

			for (const step of steps.filter((entry) => !isSpoken(entry))) {
				data = begun(data, step);
				data = aged(data, durationOf(step, data.actors) + 60_000);
			}

			const placed = parseDeployment(assets.getJson(deploymentAsset(scenario))).units.map((placement) => {
				const { name, sprite, weapon } = placedUnit(buildUnit(assets.getJson<UnitDocument>(`unit-${placement.unit}`)), placement);

				return [name, sprite, weapon?.type ?? "", placement.column, placement.row].join(" ");
			});

			const left = data.actors.filter(({ hidden }) => !hidden).map(({ name, sprite, weapon, column, row }) => [name, sprite, weapon, column, row].join(" "));
			expect(left.sort()).toStrictEqual(placed.sort());
		});

		test.each(shipped)("%s: everybody stays on open ground and off each other, and every line is there in both languages", (_, map, { cast, steps }) => {
			const gridOf = (name: string) => GridComponent.fromTileMap(parseTileMapDocument(assets.getJson<TileMapDocument>(mapAsset(name))), 48);
			let grid = gridOf(map);
			let data = CutsceneComponent.opening("", SceneKind.OPENING, castOf(assets, cast, "de", "en"));
			const blocked: string[] = [];
			const stand = (where: string) => {
				const taken = data.actors.filter(({ hidden }) => !hidden).map(({ column, row }) => `${column},${row}`);
				expect(new Set(taken).size, where).toBe(taken.length);
			};
			stand("at the beginning");

			for (const [index, step] of steps.entries()) {
				if (isSpoken(step)) {
					expect(Object.keys(step.text).sort(), `step ${index}`).toStrictEqual(["de", "en"]);
					continue;
				}

				for (const inner of step.type === "together" ? step.steps : [step]) {
					if (inner.type === "map") {
						grid = gridOf(inner.map === "" ? map : inner.map);
					}
				}

				data = begun(data, step);

				// Who is not seen stands nowhere, least of all on another map.
				for (const { id, path, column, row } of data.actors.filter(({ hidden }) => !hidden)) {
					for (const tile of [{ column, row }, ...path]) {
						const terrain = GridComponent.terrainAt(grid, tile.column, tile.row);

						if (terrain === null || !isPassable(terrain)) {
							blocked.push(`${id} at ${tile.column},${tile.row} in step ${index}`);
						}
					}
				}

				data = aged(data, durationOf(step, data.actors) + 60_000);
				stand(`after step ${index}`);
			}

			expect(blocked).toStrictEqual([]);
		});
	});
});
