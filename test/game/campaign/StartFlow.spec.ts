import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { assetManifest } from "@/asset.manifest";
import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { getI18n } from "@/core/i18n/I18n";
import { InputDevice } from "@/core/input/InputDevice";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { CampaignFeature } from "@/game/campaign/CampaignFeature";
import { LoadingComponent } from "@/game/campaign/components/LoadingComponent";
import { SaveSlotComponent, SaveSlotSummary, SlotPurpose } from "@/game/campaign/components/SaveSlotComponent";
import { BATTLE_BUNDLE, START_BUNDLE, TITLE_BUNDLE } from "@/game/campaign/content/Bundles";
import { ChapterCardState } from "@/game/campaign/states/ChapterCardState";
import { SaveSlotState } from "@/game/campaign/states/SaveSlotState";
import { StartState } from "@/game/campaign/states/StartState";
import { TitleState } from "@/game/campaign/states/TitleState";
import { CampaignRenderSystem } from "@/game/campaign/systems/CampaignRenderSystem";
import { CampaignSystem } from "@/game/campaign/systems/CampaignSystem";
import { slotLoadingY, slotPanels } from "@/game/campaign/view/SaveSlots";
import { drawStartPicture, EMBLEM_SIZE, emblemLight, emblemRows, START_EMBLEM_ASSET, START_KINDLE, START_PULSE, startPromptAlpha, StartTheme } from "@/game/campaign/view/StartScreen";
import { UIFeature } from "@/game/ui/UIFeature";

/**
 * From the first screen to the first battle while the game is still being
 * fetched: the start screen waits for the title and then for a press, and a
 * save slot chosen early waits for the battles.
 */
suite("Start Flow Test Suite", () => {
	const viewport = { width: 1280, height: 720 };
	const world = ServiceRegistry.get<World>(World);
	const events = ServiceRegistry.get<EventBus>(EventBus);

	getI18n();

	/** Stands in for the loader: every bundle asked for, each with its own refusal. */
	const asked: { bundle: string; refuse: (error: Error) => void }[] = [];
	ServiceRegistry.register("AssetLoader", {
		load: (bundle: string) => new Promise<void>((_resolve, refuse) => asked.push({ bundle, refuse }))
	});
	ServiceRegistry.register("LocalDatabase", { getRepository: () => ({ list: () => Promise.resolve([]), save: () => Promise.resolve(1) }) });

	const display = new Display("start-test", { dimension: viewport, layers: { 1: "background", 2: "gameplay", 3: "ui" } });
	const stateManager = new GameStateManager();
	const input = new InputDevice({ gamepad: { axisThreshold: 0.5, deadZone: 0.1 } });

	let features: { install(): void; uninstall(): void }[] = [];

	const frame = () => {
		events.processQueue();
		const system = new CampaignSystem(10).initialize();
		system.execute(16, 0);
		system.dispose();
		input.update();
	};
	const loading = () => world.entityWith(LoadingComponent)?.getComponent(LoadingComponent).read() ?? null;
	const arrive = (bundle: string) => events.dispatch("bundleLoaded", { bundle, loaded: 1, failed: 0 });
	const click = () => {
		const target = document.getElementById("start-test") as HTMLElement;
		target.dispatchEvent(new MouseEvent("mousedown", { button: 0, bubbles: true }));
		frame();
		target.dispatchEvent(new MouseEvent("mouseup", { button: 0, bubbles: true }));
		frame();
		input.clearInputBuffer();
		frame();
	};
	const refuse = async () => {
		vi.spyOn(console, "error").mockImplementation(() => undefined);
		asked.at(-1)?.refuse(new Error("offline"));
		await new Promise((resolve) => setTimeout(resolve, 0));
		frame();
	};
	/** The lines the campaign's screens write this frame. */
	const written = () => {
		const graphics = display.getLayer("background");
		const text = vi.spyOn(graphics, "fillText").mockImplementation(() => undefined);
		const fill = vi.spyOn(graphics, "fillRectangle").mockReturnValue(graphics);
		const round = vi.spyOn(graphics, "fillRoundRectangle").mockReturnValue(graphics);
		const system = new CampaignRenderSystem(11).initialize();
		system.execute();
		system.dispose();
		const lines = text.mock.calls.map(([line]) => line);
		text.mockRestore();
		fill.mockRestore();
		round.mockRestore();
		return lines.join("\n");
	};
	const emptySlot = (slot: number): SaveSlotSummary => ({
		slot,
		empty: true,
		chapter: "",
		number: 0,
		title: "",
		playtime: 0,
		savedOn: "",
		snapshot: "",
		suspendedTurn: 0,
		upcoming: false,
		ended: false
	});
	const slotList = () => (world.entityWith(SaveSlotComponent) as Entity).getComponent(SaveSlotComponent);

	/** The title fetched, the battles on their way, and a slot for a new game chosen on the list. */
	const chooseEarly = () => {
		arrive(TITLE_BUNDLE);
		frame();
		click();
		stateManager.getState(SaveSlotState).request({ purpose: SlotPurpose.NEW_GAME, slots: [emptySlot(1), emptySlot(2)], selectedIndex: 1 });
		stateManager.push(SaveSlotState);
		confirmSlot();
	};
	const confirmSlot = () => {
		slotList().update({ ...slotList().read(), confirmed: true });
		frame();
		frame();
	};

	beforeEach(() => {
		asked.length = 0;
		stateManager.clear();

		const ui = new UIFeature({ demo: false });
		features = [ui, new CampaignFeature({ dependencies: [ui] })];
		features.forEach((feature) => feature.install());

		stateManager.switch(StartState);
		frame();
	});

	afterEach(() => {
		vi.restoreAllMocks();
		stateManager.clear();
		[...features].reverse().forEach((feature) => feature.uninstall());
		world.getEntities().forEach((entity) => world.unregisterEntity(entity));
		events.processQueue();
	});

	test("The start screen fetches the title, tells how far it is, and lets no press through before it is there", () => {
		expect(asked.map(({ bundle }) => bundle)).toStrictEqual([TITLE_BUNDLE]);

		events.dispatch("bundleProgress", { bundle: TITLE_BUNDLE, current: 1, total: 3, progress: 100 / 3 });
		frame();
		expect(loading()).toMatchObject({ bundle: TITLE_BUNDLE, failed: false });
		expect(written()).toContain("33 %");

		click();
		expect(stateManager.peek()).toBeInstanceOf(StartState);

		// The early press is not kept either.
		arrive(TITLE_BUNDLE);
		frame();
		frame();
		expect(stateManager.peek()).toBeInstanceOf(StartState);
		expect(written()).not.toContain("%");
	});

	test("Once the title is there the battles follow, and a click leads to the title", () => {
		arrive(TITLE_BUNDLE);
		frame();
		expect(asked.map(({ bundle }) => bundle)).toStrictEqual([TITLE_BUNDLE, BATTLE_BUNDLE]);

		click();
		expect(stateManager.getCurrentStates()[0]).toBeInstanceOf(TitleState);
	});

	test("With the last bundle the loading is over, and a bundle nobody waits for changes nothing", () => {
		const finished = vi.fn();
		const stop = events.subscribe("loading:finished", finished);

		arrive(START_BUNDLE);
		frame();
		expect(loading()?.bundle).toBe(TITLE_BUNDLE);

		arrive(TITLE_BUNDLE);
		frame();
		arrive(BATTLE_BUNDLE);
		frame();
		frame();
		stop();

		expect(loading()).toBeNull();
		expect(finished).toHaveBeenCalledOnce();
	});

	test("A title that cannot be fetched says so, and a press tries again", async () => {
		await refuse();
		expect(loading()?.failed).toBe(true);
		expect(written()).not.toContain("%");

		click();
		expect(asked.map(({ bundle }) => bundle)).toStrictEqual([TITLE_BUNDLE, TITLE_BUNDLE]);
		expect(loading()).toMatchObject({ failed: false, progress: 0 });
		expect(stateManager.peek()).toBeInstanceOf(StartState);
	});

	test("A slot chosen before the battles are there waits on the list and is taken when they are", () => {
		chooseEarly();
		expect(stateManager.peek()).toBeInstanceOf(SaveSlotState);
		expect(slotList().read().waiting).toBe(true);
		expect(written()).toContain("0 %");

		arrive(BATTLE_BUNDLE);
		frame();
		frame();
		expect(stateManager.peek()).toBeInstanceOf(ChapterCardState);
	});

	test("Without a choice the list stays up when the battles arrive", () => {
		chooseEarly();
		slotList().update({ ...slotList().read(), waiting: false });

		arrive(BATTLE_BUNDLE);
		frame();
		frame();
		expect(stateManager.peek()).toBeInstanceOf(SaveSlotState);
	});

	test("Battles that cannot be fetched are tried again with the next confirm, and the choice still stands", async () => {
		chooseEarly();
		await refuse();
		expect(loading()?.failed).toBe(true);

		confirmSlot();
		frame();
		expect(asked.map(({ bundle }) => bundle)).toStrictEqual([TITLE_BUNDLE, BATTLE_BUNDLE, BATTLE_BUNDLE]);

		arrive(BATTLE_BUNDLE);
		frame();
		frame();
		expect(stateManager.peek()).toBeInstanceOf(ChapterCardState);
	});

	test("The bundles share no asset, and the title's carries all its screens use", () => {
		const ids = Object.values(assetManifest.bundles).flatMap((assets) => assets.map(({ id }) => id));
		const title = assetManifest.bundles[TITLE_BUNDLE].map(({ id }) => id);

		expect(new Set(ids).size).toBe(ids.length);
		expect(title).toEqual(expect.arrayContaining(["campaign", "music-list", "music-title-screen", "title-sheet-1", "title-scene-2", "ui-frame", "ui-select", "sound-ui/confirm"]));
		expect(assetManifest.bundles[START_BUNDLE].map(({ id }) => id)).toStrictEqual(["kenney-mini", "kenney-pixel", START_EMBLEM_ASSET]);
	});

	test("The emblem fills with gold from its foot, and its light comes up once it is full", () => {
		const graphics = display.getLayer("background");
		const draw = vi.spyOn(graphics, "drawImage").mockImplementation(() => undefined);
		vi.spyOn(graphics, "fillRectangle").mockReturnValue(graphics);
		const sheet = document.createElement("canvas");
		/** Rows drawn of each cell: the light, the unlit emblem, the gold one. */
		const rows = (progress: number, elapsed = 0) => {
			draw.mockClear();
			drawStartPicture(graphics, sheet, viewport, { clock: 500, progress, elapsed });
			return draw.mock.calls.map((call) => (call as unknown[])[4]);
		};

		expect(emblemRows(-5)).toBe(0);
		expect(emblemRows(130)).toBe(EMBLEM_SIZE);
		expect(rows(0)).toStrictEqual([256, EMBLEM_SIZE]);
		expect(rows(25)).toStrictEqual([256, EMBLEM_SIZE * 0.75, EMBLEM_SIZE * 0.25]);
		expect(rows(100, START_KINDLE)).toStrictEqual([256, EMBLEM_SIZE]);

		const light = (progress: number, elapsed: number) => emblemLight({ clock: 0, progress, elapsed });
		expect(light(0, 0)).toBe(StartTheme.lightLow);
		expect(light(100, 0)).toBe(StartTheme.lightFull);
		expect(light(100, START_PULSE)).toBeCloseTo(1);
	});

	test("The request breathes, and the list's line stands clear of the panels", () => {
		expect(startPromptAlpha(0)).toBe(1);
		expect(startPromptAlpha(START_PULSE / 2)).toBeCloseTo(StartTheme.pulseLow);

		const last = slotPanels(viewport, 3)[2];
		expect(slotLoadingY(viewport, 3)).toBeGreaterThan(last.getPosition().y + last.getHeight());
		expect(slotLoadingY(viewport, 3)).toBeLessThan(viewport.height);
		expect(slotLoadingY(viewport, 0)).toBeLessThan(viewport.height);
	});
});
