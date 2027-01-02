import { test, expect, suite, beforeEach, afterEach, vi } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { EventBus } from "@/core/events/EventBus";
import { GameState } from "@/core/GameState";
import { GameStateManager } from "@/core/GameStateManager";
import { Display } from "@/core/graphics/Display";
import { getI18n } from "@/core/i18n/I18n";
import { InputDevice } from "@/core/input/InputDevice";
import { getRandomState, seedRandom } from "@/core/math/generation/Randomizer";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { CampaignChapterClearedEvent, CampaignChapterStartedEvent, CampaignSavedEvent, CampaignSlotChosenEvent, CampaignSlotReadEvent, MapReadyEvent } from "@/game.events";
import { AIFeature } from "@/game/ai/AIFeature";
import { CampaignFeature } from "@/game/campaign/CampaignFeature";
import { Savegame } from "@/core/model/Savegame";
import { CAMPAIGN_SLOT, CampaignComponent, CampaignData, SAVE_SLOTS } from "@/game/campaign/components/CampaignComponent";
import { ChapterCardComponent } from "@/game/campaign/components/ChapterCardComponent";
import { SaveSlotComponent, SlotPurpose } from "@/game/campaign/components/SaveSlotComponent";
import { TitleComponent } from "@/game/campaign/components/TitleComponent";
import { ChapterCardState } from "@/game/campaign/states/ChapterCardState";
import { SaveSlotState } from "@/game/campaign/states/SaveSlotState";
import { OptionsComponent } from "@/game/options/components/OptionsComponent";
import { OptionId } from "@/game/options/content/GameOptions";
import { OptionsFeature } from "@/game/options/OptionsFeature";
import { OptionsState } from "@/game/options/states/OptionsState";
import { OptionsSystem } from "@/game/options/systems/OptionsSystem";
import { TitleState } from "@/game/campaign/states/TitleState";
import { CampaignSystem } from "@/game/campaign/systems/CampaignSystem";
import { OVERWRITE_MENU_ID, OverwriteRow } from "@/game/campaign/view/OverwriteMenu";
import { SUSPEND_MENU_ID, SuspendRow } from "@/game/campaign/view/SuspendMenu";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { TurnComponent } from "@/game/turn/components/TurnComponent";
import { GLOBAL_MENU, UnitMenuRow } from "@/game/movement/view/UnitMenus";
import { TITLE_MENU_ID, TitleRow } from "@/game/campaign/view/TitleScreen";
import { CombatFeature } from "@/game/combat/CombatFeature";
import { ConvoyComponent } from "@/game/convoy/components/ConvoyComponent";
import { ConvoyFeature } from "@/game/convoy/ConvoyFeature";
import { MapFeature } from "@/game/map/MapFeature";
import { MapState } from "@/game/map/states/MapState";
import { MovementFeature } from "@/game/movement/MovementFeature";
import { ObjectiveComponent } from "@/game/objective/components/ObjectiveComponent";
import { OutcomeComponent } from "@/game/objective/components/OutcomeComponent";
import { ObjectiveFeature } from "@/game/objective/ObjectiveFeature";
import { OutcomeState } from "@/game/objective/states/OutcomeState";
import { ObjectiveSystem } from "@/game/objective/systems/ObjectiveSystem";
import { PhaseBannerState } from "@/game/turn/states/PhaseBannerState";
import { TurnFeature } from "@/game/turn/TurnFeature";
import { MenuComponent } from "@/game/ui/components/MenuComponent";
import { MenuState } from "@/game/ui/states/MenuState";
import { MenuSystem } from "@/game/ui/systems/MenuSystem";
import { UIFeature } from "@/game/ui/UIFeature";
import { CAMPAIGN_ASSET } from "@/game/campaign/content/Campaigns";
import { UnitComponent, UnitFaction } from "@/game/units/components/UnitComponent";
import { deploymentAsset, DeploymentDocument } from "@/game/units/content/Deployments";
import { buildUnit, UnitDocument } from "@/game/units/content/UnitSheets";
import { unitById, unitsInWorld } from "@/game/units/rules/UnitLookup";
import { UnitsFeature } from "@/game/units/UnitsFeature";
import campaignDocument from "@/assets/data/campaign/campaign.json";
import { specCampaign } from "../../support/SpecContent";
import dardanDocument from "@/assets/data/units/dardan-niveli.unit.json";

/**
 * The run end to end, on the real map state: the title asks the store and
 * offers what it found, a run begins or continues into a chapter card, the
 * card enters the chapter's battle, a won battle carries the survivors and
 * the convoy into the next chapter's card and the slot, a lost one starts the
 * chapter over from the same record, and the last chapter won returns to the
 * title.
 */
suite("Campaign Flow Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const eventBus = ServiceRegistry.get<EventBus>(EventBus);
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);

	/**
	 * Stands in for the database: the one store the campaign writes, in memory,
	 * answering a tick later the way IndexedDB does. Registered under the class
	 * name the flow injects by; nothing else in a spec builds a LocalDatabase.
	 */
	const slots = new Map<number, Savegame>();
	const repository = {
		read: (key: number) => Promise.resolve(slots.get(key)),
		list: () => Promise.resolve([...slots.values()]),
		save: (data: Savegame) => {
			slots.set(data.id, structuredClone(data));
			return Promise.resolve(data.id);
		}
	};

	/** A run as a slot would hold it: laid into an empty snapshot, written on a fixed date. */
	const stash = (run: CampaignData, modifiedOn = "2026-09-19T00:00:00.000Z", randomState = 7) =>
		slots.set(run.slot, CampaignComponent.toSave(run, { id: run.slot, playtime: run.playtime, modifiedOn, screenshot: "", currentState: [], entities: [] }, randomState));
	ServiceRegistry.register("LocalDatabase", { getRepository: () => repository });

	world.registerComponent(TransformComponent);
	getI18n();

	new Display("campaign-test", { dimension: { width: 1280, height: 720 } });
	const stateManager = new GameStateManager();
	new InputDevice({ gamepad: { axisThreshold: 0.5, deadZone: 0.1 } });

	const bellum = assets.getJson<DeploymentDocument>(deploymentAsset("chapter-one"));
	const river = assets.getJson<DeploymentDocument>(deploymentAsset("chapter-two"));

	let features: { install(): void; uninstall(): void }[] = [];
	let objectiveSystem: ObjectiveSystem | null = null;
	let stop: (() => void)[] = [];
	let ready: MapReadyEvent[] = [];
	let started: CampaignChapterStartedEvent[] = [];
	let cleared: CampaignChapterClearedEvent[] = [];
	let saved: CampaignSavedEvent[] = [];
	let slotRead: CampaignSlotReadEvent[] = [];
	let slotChosen: CampaignSlotChosenEvent[] = [];
	let finished = 0;

	const unit = (id: string) => unitById(unitsInWorld(world), id);
	const sheet = (id: string) => (unit(id) as Entity).getComponent(UnitComponent);
	const campaign = () => (world.entityWith(CampaignComponent) as Entity).getComponent(CampaignComponent).read();
	const convoy = () => (world.entityWith(ConvoyComponent) as Entity).getComponent(ConvoyComponent);
	const card = () => stateManager.getState(ChapterCardState).getCard()?.getComponent(ChapterCardComponent);
	const banner = () => stateManager.getState(OutcomeState).getBanner()?.getComponent(OutcomeComponent);
	const menu = () => (stateManager.peek() as MenuState).getMenu()?.getComponent(MenuComponent);
	const slotList = () => (stateManager.peek() as SaveSlotState).getSlots()?.getComponent(SaveSlotComponent);
	const topType = () => (stateManager.peek()?.constructor as typeof GameState).type;

	const run = <T extends { execute(elapsed: number, frame: number): void; dispose(): void }>(system: T, elapsed: number) => {
		system.execute(elapsed, 0);
		system.dispose();
	};

	/** One frame as the game runs one: the queue drained once, then the clocks in schedule order. */
	const frame = (elapsed = 16) => {
		eventBus.processQueue();
		objectiveSystem?.execute(elapsed, 0);
		run(new CampaignSystem(10).initialize(), elapsed);
		run(new MenuSystem(10).initialize(), elapsed);
	};

	/** Lets the store answer - a promise resolves between two frames. */
	const tick = () => new Promise<void>((resolve) => setTimeout(resolve, 0));

	const dismissBanner = () => {
		if (stateManager.peek() instanceof PhaseBannerState) {
			stateManager.pop();
		}
	};

	/** The title screen up, its slot read and its menu offered. */
	const openTitle = async () => {
		stateManager.switch(TitleState); // queues title:opened
		frame(); // title:opened - the store is asked
		await tick();
		frame(); // campaign:slotRead - the menu goes up
	};

	/** Confirms a row of the title menu the way the player does: marked on the menu, taken by MenuSystem; the slot list comes up. */
	const chooseRow = (row: TitleRow) => {
		const component = menu() as MenuComponent;
		const data = component.read();
		component.update({ ...data, confirmedIndex: data.ids.indexOf(row) });
		frame(); // MenuSystem reports the row and pops the menu
		frame(); // ui:menuConfirmed - the slot list goes up
	};

	/** Confirms a slot of the list the way the player does: the highlight moved there, confirm marked, taken by CampaignSystem. */
	const pickSlot = (slot: number) => {
		const component = slotList() as SaveSlotComponent;
		component.update({ ...component.read(), selectedIndex: slot - 1, confirmed: true });
		frame(); // CampaignSystem reports the slot
		frame(); // campaign:slotChosen - the run begins or continues, the card goes up
		frame(); // campaign:chapterStarted lands
	};

	/** A title row through to its chosen slot - the first by default. */
	const choose = (row: TitleRow, slot = CAMPAIGN_SLOT) => {
		chooseRow(row);
		pickSlot(slot);
	};

	/** Presses the chapter card away and lets the battle set up under its banner. */
	const enterBattle = () => {
		const component = card() as ChapterCardComponent;
		component.update({ ...component.read(), acknowledged: true });
		frame(); // the map is entered
		standUp();
	};

	/** A further battle of the chapter, which the map is already up for: it sets itself up under its banner. */
	const standUp = () => {
		frame(); // map:ready - the battle is set up
		frame(); // turn:changed - the player's banner
		dismissBanner();
	};

	/** Takes the unit off the map the way a fight does, and lets the fallout land. */
	const fell = (id: string) => {
		eventBus.dispatch("unit:died", { unitId: id });
		for (let pass = 0; pass < 4; pass++) {
			eventBus.processQueue();
		}
	};

	/** The chain against the soldier begins, which is what wins that battle. */
	const chainStarted = () => {
		eventBus.dispatch("chain:started", { unitId: "dardan-niveli", targetId: "red-soldier", partnerIds: ["hasan-eyletmez", "leona-kaori"] });
		for (let pass = 0; pass < 4; pass++) {
			eventBus.processQueue();
		}
	};

	/** Presses the outcome banner away once it is up. */
	const acknowledge = () => {
		frame(); // the banner goes up on the quiet map
		expect(stateManager.peek()).toBeInstanceOf(OutcomeState);
		const component = banner() as OutcomeComponent;
		component.update({ ...component.read(), acknowledged: true });
		frame(); // acknowledged: the states come down, the outcome is handed on
		frame(); // objective:acknowledged - the campaign or the objective feature answers
		frame(); // what the answer dispatched lands: the campaign's report, or the map's rebuild
	};

	/** The slot list at the end of a chapter: the run is written to a slot, and the story goes on once the store has it. */
	const saveChapter = async (slot = CAMPAIGN_SLOT) => {
		expect(stateManager.getCurrentStates().map((state) => (state.constructor as typeof GameState).type)).toStrictEqual([SaveSlotState.type]);
		expect(slotList()?.read()).toMatchObject({ purpose: SlotPurpose.SAVE, selectedIndex: campaign().slot - 1 });
		pickSlot(slot);
		await tick();
		frame(); // campaign:saved - the card goes up, or the title
		frame();
	};

	/** Every enemy of the first chapter felled - a rout. */
	const routBellum = () => {
		for (const id of ["bandit-1", "bandit-2", "ruffian-1", "poacher-1"]) {
			fell(id);
		}
	};

	/** Every enemy of the second chapter felled. */
	const routRiver = () => {
		for (const id of ["bandit-chief", "ruffian-1", "poacher-1", "bandit-1", "bandit-2", "ruffian-2"]) {
			fell(id);
		}
	};

	/** A run begun from the title and taken into its first battle. */
	const beginRun = async () => {
		await openTitle();
		choose(TitleRow.NEW_GAME);
		enterBattle();
	};

	beforeEach(() => {
		seedRandom(1);
		slots.clear();
		stateManager.clear();

		const map = new MapFeature();
		const ui = new UIFeature({ demo: false });
		const units = new UnitsFeature();
		const turn = new TurnFeature({ dependencies: [units] });
		const combat = new CombatFeature({ dependencies: [units] });
		const convoyFeature = new ConvoyFeature({ dependencies: [units, ui] });
		const movement = new MovementFeature({ dependencies: [units, ui] });
		const ai = new AIFeature({ dependencies: [units, turn, combat, movement] });
		const objective = new ObjectiveFeature({ dependencies: [units, turn, ai] });
		const options = new OptionsFeature();
		const feature = new CampaignFeature({ dependencies: [ui, units, options, convoyFeature, objective] });

		features = [map, ui, units, turn, options, combat, convoyFeature, movement, ai, objective, feature];

		for (const installed of features) {
			installed.install();
		}

		objectiveSystem = new ObjectiveSystem(6).initialize();

		ready = [];
		started = [];
		cleared = [];
		saved = [];
		slotRead = [];
		slotChosen = [];
		finished = 0;
		stop = [
			eventBus.subscribe("map:ready", (event) => ready.push(event)),
			eventBus.subscribe("campaign:chapterStarted", (event) => started.push(event)),
			eventBus.subscribe("campaign:chapterCleared", (event) => cleared.push(event)),
			eventBus.subscribe("campaign:saved", (event) => saved.push(event)),
			eventBus.subscribe("campaign:slotRead", (event) => slotRead.push(event)),
			eventBus.subscribe("campaign:slotChosen", (event) => slotChosen.push(event)),
			eventBus.subscribe("campaign:finished", () => finished++)
		];
	});

	afterEach(() => {
		for (const unsubscribe of stop) {
			unsubscribe();
		}

		objectiveSystem?.dispose();
		objectiveSystem = null;
		assets.setJson(deploymentAsset("chapter-one"), bellum);
		assets.setJson(deploymentAsset("chapter-two"), river);

		stateManager.clear();

		for (const feature of [...features].reverse()) {
			feature.uninstall();
		}

		for (const entity of world.getEntities()) {
			world.unregisterEntity(entity);
		}

		eventBus.processQueue();
	});

	suite("The prologue, on the shipped campaign", () => {
		const fixture = assets.getJson(CAMPAIGN_ASSET);
		const prologue = campaignDocument.chapters.filter((chapter) => chapter.prologue);

		beforeEach(() => {
			// With a chapter after it, to see what the prologue lets through.
			assets.setJson(CAMPAIGN_ASSET, { ...campaignDocument, chapters: [...prologue, specCampaign.chapters[1]] });
		});

		afterEach(() => {
			assets.setJson(CAMPAIGN_ASSET, fixture);
		});

		test("Winning the duel leads on to the brawl under the same chapter number, keeping levels and packs but not the fallen", async () => {
			await beginRun();

			expect(card()?.read()).toBeUndefined();
			expect(ready.at(-1)).toMatchObject({ scenario: "bellum-duel", columns: 31, rows: 31 });
			expect(
				sheet("dardan-niveli")
					.read()
					.inventory.map((entry) => entry.id)
			).toStrictEqual(["bronze-sword", "bronze-bow", "vulnerary"]);
			expect(sheet("dardan-niveli").read().inventory[1].uses).toBe(3);
			expect(sheet("leona-kaori").read().faction).toBe(UnitFaction.NEUTRAL);
			expect(campaign().roster.map((member) => member.id)).toStrictEqual(["dardan-niveli"]);

			const dardan = sheet("dardan-niveli");
			// He threw two of the three stones and used up the remedy.
			const left = dardan.read().inventory.slice(0, 2);
			dardan.update({ ...dardan.read(), level: 2, currentHP: 3, inventory: [left[0], { ...left[1], uses: 1 }] });
			fell("hasan-duel");
			acknowledge();

			// The same chapter goes on, so no card stands between the two.
			expect(card()).toBeUndefined();
			expect(stateManager.getState(MapState).getBattle()).toStrictEqual({ scenario: "bellum-brawl", map: "map-market-square" });
			expect(started.at(-1)).toMatchObject({ chapter: "bellum-brawl", number: 1 });

			standUp();

			const veteran = sheet("dardan-niveli").read();
			expect(veteran).toMatchObject({ level: 2, currentHP: veteran.stats.hp });
			expect(veteran.inventory.map((entry) => [entry.id, entry.uses])).toStrictEqual([
				["bronze-sword", 45],
				["bronze-bow", 1]
			]);
			expect(sheet("leona-kaori").read().faction).toBe(UnitFaction.PLAYER);

			fell("lina-yukari");
			expect(world.entityWith(ObjectiveComponent)?.getComponent(ObjectiveComponent).read().outcome).toBe("");
			expect(campaign().casualties).toStrictEqual(["lina-yukari"]);

			fell("blond-leader");
			acknowledge();

			// Fight 3 changes the map, not the chapter number, and everyone still carries their own; Dardan finds the dagger.
			expect(card()).toBeUndefined();
			expect(stateManager.getState(MapState).getBattle()).toStrictEqual({ scenario: "bellum-soldier", map: "map-bellum-orphanage-war" });
			expect(started.at(-1)).toMatchObject({ chapter: "bellum-soldier", number: 1 });

			standUp();

			expect(ready.at(-1)).toMatchObject({ scenario: "bellum-soldier", columns: 31, rows: 17 });
			expect(
				sheet("dardan-niveli")
					.read()
					.inventory.map((entry) => entry.id)
			).toStrictEqual(["bronze-knife", "bronze-sword", "bronze-bow"]);
			expect(sheet("dardan-niveli").read().weapon?.id).toBe("bronze-knife");
			// Lina went down in the brawl and stands again, with her pack.
			expect(sheet("lina-yukari").read().weapon?.id).toBe("bronze-battle-staff");

			chainStarted();
			acknowledge();
			await saveChapter();

			// Nothing of the prologue reaches chapter two - the run goes on with its slot and playtime.
			expect(card()?.read()).toMatchObject({ chapter: "chapter-two", number: 2 });
			expect(campaign()).toMatchObject({ chapter: "chapter-two", slot: CAMPAIGN_SLOT, roster: [], fallen: [], convoy: [], casualties: [] });
		});

		test("The chapter's card carries the chapter's own title, without the name of its first battle", async () => {
			await openTitle();
			choose(TitleRow.NEW_GAME);

			expect(card()?.read()).toMatchObject({ chapter: "bellum-duel", number: 1 });
			expect(["Every End...", "Jedes Ende..."]).toContain(card()?.read().title);
		});

		test("A campaign that ends with the soldier returns to the title once he is beaten", async () => {
			assets.setJson(CAMPAIGN_ASSET, { ...campaignDocument, chapters: prologue, upcoming: undefined });
			stash(CampaignComponent.begin(CAMPAIGN_SLOT, "bellum-soldier"));
			await openTitle();
			choose(TitleRow.CONTINUE);
			standUp();

			chainStarted();
			acknowledge();
			expect(finished).toBe(0);
			await saveChapter();

			expect(finished).toBe(1);
			expect(stateManager.getCurrentStates().some((state) => state instanceof TitleState)).toBe(true);
			expect(slots.get(CAMPAIGN_SLOT)).toMatchObject({ chapter: "bellum-soldier", completed: true });
		});

		test("A run saved at the end of the last chapter waits there, and goes on once a chapter has followed", async () => {
			assets.setJson(CAMPAIGN_ASSET, { ...campaignDocument, chapters: prologue, upcoming: undefined });
			stash({ ...CampaignComponent.begin(CAMPAIGN_SLOT, "bellum-soldier"), roster: [buildUnit(dardanDocument as unknown as UnitDocument)] });
			slots.set(CAMPAIGN_SLOT, { ...(slots.get(CAMPAIGN_SLOT) as Savegame), completed: true });
			await openTitle();
			chooseRow(TitleRow.CONTINUE);
			expect(slotList()?.read().slots[0]).toMatchObject({ upcoming: false, ended: true, number: 1 });
			expect(["Every End...", "Jedes Ende..."]).toContain(slotList()?.read().slots[0].title);
			pickSlot(CAMPAIGN_SLOT);
			expect(stateManager.peek()).toBeInstanceOf(SaveSlotState);

			// The game has grown by a chapter since.
			assets.setJson(CAMPAIGN_ASSET, { ...campaignDocument, chapters: [...prologue, specCampaign.chapters[1]] });
			stateManager.pop();
			stateManager.pop();
			await openTitle();
			chooseRow(TitleRow.CONTINUE);
			pickSlot(CAMPAIGN_SLOT);
			expect(card()?.read()).toMatchObject({ chapter: "chapter-two", number: 2 });
			expect(campaign()).toMatchObject({ chapter: "chapter-two", roster: [] });
			await tick();
			expect(slots.get(CAMPAIGN_SLOT)).toMatchObject({ chapter: "chapter-two" });
			expect(slots.get(CAMPAIGN_SLOT)?.completed).toBeUndefined();
		});

		test("Chapter 1 leads to the card of the chapter the campaign announces, and continuing the run shows it again", async () => {
			assets.setJson(CAMPAIGN_ASSET, campaignDocument);
			stash(CampaignComponent.begin(CAMPAIGN_SLOT, "bellum-soldier"));
			await openTitle();
			choose(TitleRow.CONTINUE);
			standUp();
			chainStarted();
			acknowledge();
			await saveChapter();

			const title = ["...ist ein neuer Anfang", "...Is A New Beginning"];
			const pressOn = () => {
				expect(card()?.read()).toMatchObject({ number: 2, upcoming: true });
				expect(title).toContain(card()?.read().title);
				(card() as ChapterCardComponent).update({ ...(card() as ChapterCardComponent).read(), acknowledged: true });
				frame();
			};

			expect(finished).toBe(0);
			pressOn();
			frame();
			expect(finished).toBe(1);
			expect(stateManager.getCurrentStates()[0]).toBeInstanceOf(TitleState);
			await tick();
			frame();

			chooseRow(TitleRow.CONTINUE);
			expect(slotList()?.read().slots[0]).toMatchObject({ number: 2, upcoming: true, ended: false });
			expect(title).toContain(slotList()?.read().slots[0].title);
			pickSlot(CAMPAIGN_SLOT);
			pressOn();
			expect(topType()).toBe(TitleState.type);
		});

		test("Hasan falling in the brawl loses it, and it starts over", async () => {
			stash(CampaignComponent.begin(CAMPAIGN_SLOT, "bellum-brawl"));
			await openTitle();
			choose(TitleRow.CONTINUE);
			standUp();

			fell("hasan-eyletmez");
			acknowledge();

			expect(ready.map((event) => event.scenario)).toStrictEqual(["bellum-brawl", "bellum-brawl"]);
			expect(unit("hasan-eyletmez")).not.toBeNull();
		});
	});

	test("The title screen asks the store and offers only a new game when the slot is empty", async () => {
		await openTitle();

		expect(slotRead).toStrictEqual([expect.objectContaining({ found: false })]);
		expect(stateManager.peek()).toBeInstanceOf(MenuState);
		expect(menu()?.read()).toMatchObject({ id: TITLE_MENU_ID, ids: [TitleRow.NEW_GAME, TitleRow.OPTIONS] });

		const screen = stateManager.getState(TitleState).getScreen()?.getComponent(TitleComponent).read();
		expect(screen).toMatchObject({ hasSave: false, menuOpened: true, stage: 1 });
		expect(screen?.elapsed).toBeGreaterThan(0);
	});

	test("With a run in the slot the title offers to continue it, first", async () => {
		stash(CampaignComponent.begin(CAMPAIGN_SLOT, "chapter-two"));

		await openTitle();

		expect(slotRead).toStrictEqual([expect.objectContaining({ found: true })]);
		expect(menu()?.read()).toMatchObject({ id: TITLE_MENU_ID, ids: [TitleRow.CONTINUE, TitleRow.NEW_GAME, TitleRow.OPTIONS] });
		// The run is past the first chapter, so the picture shows the knights as adults.
		expect(stateManager.getState(TitleState).getScreen()?.getComponent(TitleComponent).read().stage).toBe(2);
	});

	test("Either title row opens the save slot list: every slot, the occupied ones put into words, and backing out returns to the menu", async () => {
		stash({ ...CampaignComponent.begin(2, "chapter-two"), playtime: 3_725_000 });

		await openTitle();
		chooseRow(TitleRow.CONTINUE);

		expect(stateManager.getCurrentStates().map((state) => (state.constructor as typeof GameState).type)).toStrictEqual([TitleState.type, SaveSlotState.type]);
		const list = slotList()?.read();
		expect(list).toMatchObject({ purpose: SlotPurpose.CONTINUE, selectedIndex: 1 });
		expect(list?.slots).toHaveLength(SAVE_SLOTS);
		expect(list?.slots.map((slot) => slot.empty)).toStrictEqual([true, false, true]);
		expect(list?.slots[1]).toMatchObject({ slot: 2, chapter: "chapter-two", number: 2, playtime: 3_725_000, snapshot: "" });
		expect(["...Is A New Beginning", "...ist ein neuer Anfang"]).toContain(list?.slots[1].title);
		expect(list?.slots[1].savedOn).toContain("2026");

		// An empty slot cannot be continued: the press does nothing.
		const component = slotList() as SaveSlotComponent;
		component.update({ ...component.read(), selectedIndex: 0, confirmed: true });
		frame();
		frame();
		expect(slotChosen).toStrictEqual([]);
		expect(stateManager.peek()).toBeInstanceOf(SaveSlotState);
		expect(slotList()?.read().confirmed).toBe(false);

		// Backing out: the title menu again.
		component.update({ ...component.read(), cancelled: true });
		frame(); // CampaignSystem reports the cancel and pops the list
		frame(); // campaign:slotsClosed - the menu is offered again
		expect(stateManager.peek()).toBeInstanceOf(MenuState);
		expect(menu()?.read()).toMatchObject({ id: TITLE_MENU_ID, ids: [TitleRow.CONTINUE, TitleRow.NEW_GAME, TitleRow.OPTIONS] });

		// "New Game" opens the same list on the first empty slot; any slot may be chosen.
		chooseRow(TitleRow.NEW_GAME);
		expect(slotList()?.read()).toMatchObject({ purpose: SlotPurpose.NEW_GAME, selectedIndex: 0 });
		pickSlot(3);
		expect(slotChosen).toStrictEqual([expect.objectContaining({ purpose: SlotPurpose.NEW_GAME, slot: 3 })]);
		expect(campaign()).toMatchObject({ slot: 3, chapter: "chapter-one", playtime: expect.any(Number) });
	});

	test("The title menu opens the settings, and comes back on the same row once they are closed", async () => {
		await openTitle();
		chooseRow(TitleRow.OPTIONS);
		frame(); // options:requested - the settings go up

		const title = () => stateManager.getState(TitleState).getScreen()?.getComponent(TitleComponent).read();
		expect(stateManager.peek()).toBeInstanceOf(OptionsState);
		expect(title()?.menuOpened).toBe(false);

		const settings = stateManager.getState(OptionsState).getOptions()?.getComponent(OptionsComponent) as OptionsComponent;
		expect(settings.read().optionIds).toContain(OptionId.MASTER_VOLUME);

		settings.update({ ...settings.read(), closed: true });
		eventBus.processQueue();
		run(new OptionsSystem(10).initialize(), 16); // reports the row and pops the screen
		frame(); // options:closed - the menu is offered again

		expect(menu()?.read()).toMatchObject({ id: TITLE_MENU_ID, selectedIndex: 1 });
		expect(title()?.menuOpened).toBe(true);
	});

	test("Backing out of the title menu puts it straight back up", async () => {
		await openTitle();

		const component = menu() as MenuComponent;
		component.update({ ...component.read(), cancelled: true });
		frame(); // MenuSystem reports the cancel and pops the menu
		expect(stateManager.peek()).toBeInstanceOf(TitleState);

		frame(); // ui:menuCancelled - the menu is offered again
		expect(stateManager.peek()).toBeInstanceOf(MenuState);
		expect(menu()?.read()).toMatchObject({ id: TITLE_MENU_ID });
	});

	test("A new game begins the run at the first chapter, writes it to the slot and puts the chapter card up", async () => {
		await openTitle();
		choose(TitleRow.NEW_GAME);

		expect(stateManager.getCurrentStates().map((state) => (state.constructor as typeof GameState).type)).toStrictEqual([ChapterCardState.type]);
		expect(card()?.read()).toMatchObject({ chapter: "chapter-one", number: 1, map: "map-spec", acknowledged: false });
		expect(["Every End...", "Jedes Ende..."]).toContain(card()?.read().title);
		expect(started).toStrictEqual([expect.objectContaining({ chapter: "chapter-one", number: 1 })]);

		expect(campaign()).toMatchObject({ slot: CAMPAIGN_SLOT, chapter: "chapter-one", roster: [], fallen: [], convoy: [], casualties: [] });
		// The title screen is gone with its state.
		expect(world.getEntities().some((entity) => entity.hasComponent(TitleComponent))).toBe(false);

		await tick();
		frame();
		// The framework's record - the world as it stood at the write, still the title - with the run laid into it.
		expect(slots.get(CAMPAIGN_SLOT)).toMatchObject({ id: CAMPAIGN_SLOT, chapter: "chapter-one", roster: [], currentState: [TitleState.type], randomState: expect.any(Number) });
		expect(slots.get(CAMPAIGN_SLOT)?.entities.some((entity) => CampaignComponent.type in entity.components)).toBe(true);
		expect(saved).toStrictEqual([expect.objectContaining({ slot: CAMPAIGN_SLOT })]);
	});

	test("Acknowledging the card enters the battle for the chapter's scenario, on its map", async () => {
		await openTitle();
		choose(TitleRow.NEW_GAME);

		// Not before the card has been read.
		const component = card() as ChapterCardComponent;
		component.update({ ...component.read(), elapsed: 0 });
		frame(500);
		expect(stateManager.peek()).toBeInstanceOf(ChapterCardState);

		enterBattle();

		expect(topType()).toBe(MapState.type);
		expect(stateManager.getState(MapState).getBattle()).toStrictEqual({ scenario: "chapter-one", map: "map-spec" });
		expect(ready).toStrictEqual([expect.objectContaining({ scenario: "chapter-one", columns: 48, rows: 24 })]);
		expect(unit("dardan-niveli")).not.toBeNull();
		expect(unit("bandit-1")).not.toBeNull();
		// A fresh run: everyone off their sheet, and already on the roster.
		expect(
			campaign()
				.roster.map((member) => member.id)
				.sort()
		).toStrictEqual(["dardan-niveli", "hasan-eyletmez"]);
		expect(sheet("dardan-niveli").read().level).toBe(buildUnit(dardanDocument as UnitDocument).level);
		expect(campaign().casualties).toStrictEqual([]);
	});

	test("A won chapter records the survivors and the convoy, moves the run on, writes it and puts the next card up", async () => {
		await beginRun();

		// A battle's worth of change: Dardan grew and was hurt, something went to the convoy.
		const dardan = sheet("dardan-niveli");
		dardan.update({ ...dardan.read(), level: 5, currentHP: 2, hasMoved: true });
		const spare = { ...dardan.read().inventory[0], equipped: false };
		convoy().store(spare);

		routBellum();
		acknowledge();
		await saveChapter();

		// The next chapter's card, and the run on it.
		expect(stateManager.getCurrentStates().map((state) => (state.constructor as typeof GameState).type)).toStrictEqual([ChapterCardState.type]);
		expect(card()?.read()).toMatchObject({ chapter: "chapter-two", number: 2, map: "map-spec-small" });
		expect(cleared).toStrictEqual([expect.objectContaining({ chapter: "chapter-one", next: "chapter-two" })]);
		expect(started.map((event) => event.chapter)).toStrictEqual(["chapter-one", "chapter-two"]);

		const record = campaign();
		expect(record).toMatchObject({ chapter: "chapter-two", fallen: [], casualties: [] });
		expect(record.roster.map((veteran) => veteran.id).sort()).toStrictEqual(["dardan-niveli", "hasan-eyletmez"]);
		expect(CampaignComponent.veteran(record, "dardan-niveli")).toMatchObject({ level: 5, currentHP: dardan.read().stats.hp, hasMoved: false });
		expect(record.convoy).toStrictEqual([spare]);

		// The last battle is torn down with its map.
		expect(unitsInWorld(world)).toStrictEqual([]);
		expect(world.entityWith(ObjectiveComponent)).toBeNull();

		await tick();
		frame();
		expect(slots.get(CAMPAIGN_SLOT)).toMatchObject({ chapter: "chapter-two" });
		expect(saved).toHaveLength(2);
		// The slot carries how long the run has been played and a picture of the screen it was written from.
		expect(slots.get(CAMPAIGN_SLOT)?.playtime).toBeGreaterThan(0);
		expect(typeof slots.get(CAMPAIGN_SLOT)?.screenshot).toBe("string");

		// Into the next battle: the veterans over their sheets, the convoy refilled, the new scenario's enemies.
		enterBattle();
		expect(topType()).toBe(MapState.type);
		expect(ready.at(-1)).toMatchObject({ scenario: "chapter-two", columns: 20, rows: 15 });
		expect(sheet("dardan-niveli").read()).toMatchObject({ level: 5, currentHP: dardan.read().stats.hp, hasMoved: false });
		expect(convoy().read().items).toStrictEqual([spare]);
		expect(unit("bandit-chief")?.getComponent(UnitComponent).read()).toMatchObject({ faction: "enemy", boss: true });
		// Maksimo joins here: off his sheet, and enrolled.
		expect(unit("maksimo-auditore")).not.toBeNull();
		expect(
			campaign()
				.roster.map((member) => member.id)
				.sort()
		).toStrictEqual(["dardan-niveli", "hasan-eyletmez", "maksimo-auditore"]);
		expect(world.entityWith(ObjectiveComponent)?.getComponent(ObjectiveComponent).read()).toMatchObject({ win: "rout" });
	});

	test("At the end of a chapter another slot can take the run, which stays there, and the old one keeps what it had", async () => {
		await beginRun();
		await tick();
		const thumbnail = vi.spyOn(ServiceRegistry.get<Display>(Display), "thumbnail").mockReturnValue("the victory");
		routBellum();
		thumbnail.mockReturnValue("the save screen");
		acknowledge();
		expect(slots.get(CAMPAIGN_SLOT)?.chapter).toBe("chapter-one");

		await saveChapter(3);
		thumbnail.mockRestore();

		// The picture is the map as it was won, not the list it was saved from.
		expect(slots.get(3)?.screenshot).toBe("the victory");

		expect(slots.get(CAMPAIGN_SLOT)?.chapter).toBe("chapter-one");
		expect(slots.get(3)?.chapter).toBe("chapter-two");
		expect(campaign()).toMatchObject({ chapter: "chapter-two", slot: 3 });
		expect(topType()).toBe(ChapterCardState.type);
	});

	/** Answers the question whether a run may be written over. */
	const answerOverwrite = (row: OverwriteRow) => {
		const component = menu() as MenuComponent;
		const data = component.read();
		expect(data).toMatchObject({ id: OVERWRITE_MENU_ID, selectedIndex: data.ids.indexOf(OverwriteRow.KEEP) });
		component.update({ ...data, confirmedIndex: data.ids.indexOf(row) });
		frame();
		frame();
	};

	test("A new game in an occupied slot is asked about first, and the run there is kept unless the player says so", async () => {
		stash(CampaignComponent.begin(CAMPAIGN_SLOT, "chapter-two"));
		await openTitle();
		chooseRow(TitleRow.NEW_GAME);

		pickSlot(CAMPAIGN_SLOT);
		answerOverwrite(OverwriteRow.KEEP);
		expect(topType()).toBe(SaveSlotState.type);
		expect(slots.get(CAMPAIGN_SLOT)?.chapter).toBe("chapter-two");

		pickSlot(CAMPAIGN_SLOT);
		answerOverwrite(OverwriteRow.OVERWRITE);
		expect(topType()).toBe(ChapterCardState.type);
		await tick();
		expect(slots.get(CAMPAIGN_SLOT)?.chapter).toBe("chapter-one");
	});

	test("Saving at a chapter's end over another run is asked about, over the run's own slot it is not", async () => {
		stash(CampaignComponent.begin(2, "chapter-two"), "2020-01-01T00:00:00.000Z");
		await beginRun();
		await tick();
		routBellum();
		acknowledge();

		pickSlot(2);
		answerOverwrite(OverwriteRow.KEEP);
		expect(slots.get(2)?.modifiedOn).toBe("2020-01-01T00:00:00.000Z");
		pickSlot(2);
		answerOverwrite(OverwriteRow.OVERWRITE);
		await tick();
		frame();

		expect(slots.get(2)?.modifiedOn).not.toBe("2020-01-01T00:00:00.000Z");
		expect(campaign()).toMatchObject({ slot: 2, chapter: "chapter-two" });
		expect(topType()).toBe(ChapterCardState.type);
	});

	test("Backing out of the save at a chapter's end goes on without writing", async () => {
		await beginRun();
		await tick();
		routBellum();
		acknowledge();

		const list = slotList() as SaveSlotComponent;
		list.update({ ...list.read(), cancelled: true });
		frame();
		frame();
		await tick();

		expect(topType()).toBe(ChapterCardState.type);
		expect(campaign().chapter).toBe("chapter-two");
		expect(slots.get(CAMPAIGN_SLOT)?.chapter).toBe("chapter-one");
	});

	test("A chapter's end the store refuses leaves the list up to try again", async () => {
		await beginRun();
		await tick();
		routBellum();
		acknowledge();
		vi.spyOn(console, "error").mockImplementation(() => undefined);
		const save = vi.spyOn(repository, "save").mockRejectedValueOnce(new Error("full"));

		pickSlot(CAMPAIGN_SLOT);
		await tick();
		frame();
		expect(topType()).toBe(SaveSlotState.type);

		save.mockRestore();
		await saveChapter();
		expect(topType()).toBe(ChapterCardState.type);
	});

	test("A unit that fell in a won chapter stays fallen: it is not deployed again", async () => {
		await beginRun();

		fell("hasan-eyletmez");
		expect(campaign().casualties).toStrictEqual(["hasan-eyletmez"]);

		routBellum();
		acknowledge();
		await saveChapter();

		expect(campaign()).toMatchObject({ chapter: "chapter-two", fallen: ["hasan-eyletmez"], casualties: [] });
		expect(campaign().roster.map((veteran) => veteran.id)).not.toContain("hasan-eyletmez");

		enterBattle();
		expect(unit("dardan-niveli")).not.toBeNull();
		expect(unit("maksimo-auditore")).not.toBeNull();
		expect(unit("hasan-eyletmez")).toBeNull();
	});

	test("A lost chapter starts over from the same record, its casualties forgotten", async () => {
		await beginRun();

		fell("hasan-eyletmez");
		expect(campaign().casualties).toStrictEqual(["hasan-eyletmez"]);

		// The commander falls: a defeat, which the objective feature answers with a restart.
		fell("dardan-niveli");
		acknowledge(); // ... and the battle is rebuilt
		frame(); // turn:changed - the banner
		dismissBanner();

		expect(topType()).toBe(MapState.type);
		expect(ready.map((event) => event.scenario)).toStrictEqual(["chapter-one", "chapter-one"]);
		expect(unit("dardan-niveli")).not.toBeNull();
		expect(unit("hasan-eyletmez")).not.toBeNull();
		expect(campaign()).toMatchObject({ chapter: "chapter-one", fallen: [], casualties: [] });
		expect(cleared).toStrictEqual([]);
		expect(started).toHaveLength(1);
	});

	test("Continue takes the run up at the top of the chapter the slot left it on, veterans and fallen included", async () => {
		const veteran = { ...buildUnit(dardanDocument as UnitDocument), level: 7, currentHP: 1 };
		stash({ ...CampaignComponent.begin(CAMPAIGN_SLOT, "chapter-two"), roster: [veteran], fallen: ["hasan-eyletmez"], playtime: 9000 }, "2026-09-19T00:00:00.000Z", 4242);

		await openTitle();
		choose(TitleRow.CONTINUE);

		expect(slotChosen).toStrictEqual([expect.objectContaining({ purpose: SlotPurpose.CONTINUE, slot: CAMPAIGN_SLOT })]);
		expect(card()?.read()).toMatchObject({ chapter: "chapter-two", number: 2, map: "map-spec-small" });
		expect(campaign()).toMatchObject({ chapter: "chapter-two", fallen: ["hasan-eyletmez"] });
		expect(campaign().playtime).toBeGreaterThanOrEqual(9000);
		// The dice roll on from where the save left them.
		expect(getRandomState()).toBe(4242);
		// Taking a run up is not a write.
		expect(saved).toStrictEqual([]);

		enterBattle();
		expect(ready).toStrictEqual([expect.objectContaining({ scenario: "chapter-two" })]);
		expect(sheet("dardan-niveli").read()).toMatchObject({ level: 7, currentHP: veteran.stats.hp });
		expect(unit("hasan-eyletmez")).toBeNull();
		expect(unit("maksimo-auditore")).not.toBeNull();
	});

	test("A slot on a chapter this campaign does not have starts a new run instead", async () => {
		stash(CampaignComponent.begin(CAMPAIGN_SLOT, "nowhere"));

		await openTitle();
		choose(TitleRow.CONTINUE);

		expect(card()?.read()).toMatchObject({ chapter: "chapter-one", number: 1 });
		expect(campaign().chapter).toBe("chapter-one");
	});

	test("The last chapter won finishes the run and returns to the title", async () => {
		await beginRun();

		routBellum();
		acknowledge();
		await saveChapter();
		enterBattle();
		expect(ready.at(-1)?.scenario).toBe("chapter-two");

		routRiver();
		acknowledge();
		await saveChapter();

		expect(finished).toBe(1);
		expect(cleared.at(-1)).toMatchObject({ chapter: "chapter-two", next: "" });
		expect(stateManager.getCurrentStates().map((state) => (state.constructor as typeof GameState).type)).toStrictEqual([TitleState.type]);
		expect(unitsInWorld(world)).toStrictEqual([]);

		// And the title asks the store again, which still holds the run at its last chapter.
		await tick();
		frame();
		expect(stateManager.peek()).toBeInstanceOf(MenuState);
		expect(menu()?.read().ids).toStrictEqual([TitleRow.CONTINUE, TitleRow.NEW_GAME, TitleRow.OPTIONS]);
		expect(slots.get(CAMPAIGN_SLOT)?.chapter).toBe("chapter-two");
	});

	/** "Suspend" chosen off the map's global menu: the question goes up. */
	const askToSuspend = () => {
		eventBus.dispatch("ui:menuConfirmed", { menu: GLOBAL_MENU, row: UnitMenuRow.SUSPEND, index: 3, item: "" });
		frame(); // suspend:requested
		frame(); // the question
		expect(menu()?.read()).toMatchObject({ id: SUSPEND_MENU_ID, ids: [SuspendRow.SAVE, SuspendRow.STAY] });
	};

	const answer = (given: { confirmedIndex: number } | { cancelled: true }) => {
		const component = menu() as MenuComponent;
		component.update({ ...component.read(), ...given });
		frame(); // MenuSystem reports the row
		frame(); // the answer is taken
		frame(); // suspend:confirmed - written, the question gone from the screen
	};

	/** The battle written and left, and the title's menu back up. */
	const suspend = async () => {
		askToSuspend();
		answer({ confirmedIndex: 0 });
		await tick();
		frame(); // suspend:saved - the battle comes down
		frame(); // map:closed, title:opened
		await tick();
		frame(); // campaign:slotRead - the menu goes up
	};

	/** "Continue" on a suspended battle: no card, straight onto the map. */
	const resume = async () => {
		chooseRow(TitleRow.CONTINUE);
		expect(slotList()?.read().slots[0].suspendedTurn).toBeGreaterThan(0);
		pickSlot(CAMPAIGN_SLOT);
		frame(); // whatever the fresh battle dispatched
		await tick();
	};

	const turn = () => (world.entityWith(TurnComponent) as Entity).getComponent(TurnComponent);

	test("A suspended battle goes back to the title and is resumed exactly where it was left", async () => {
		await beginRun();
		await tick();

		fell("hasan-eyletmez");
		fell("bandit-1");
		const dardan = sheet("dardan-niveli");
		dardan.update({ ...dardan.read(), currentHP: 5, hasMoved: true });
		(unit("dardan-niveli") as Entity).getComponent(GridPositionComponent).update({ column: 3, row: 4 });
		turn().update({ ...turn().read(), number: 3 });
		convoy().update({ items: [...dardan.read().inventory.slice(0, 1)] });
		const before = unitsInWorld(world).map((entity) => entity.getComponent(UnitComponent).toObject());
		const stored = convoy().toObject();
		seedRandom(99);
		const dice = getRandomState();

		await suspend();

		expect(stateManager.getCurrentStates()).toStrictEqual([stateManager.getState(TitleState), stateManager.getState(MenuState)]);
		expect(unitsInWorld(world)).toStrictEqual([]);
		expect(world.entityWith(CampaignComponent)).toBeNull();
		expect(slots.get(CAMPAIGN_SLOT)).toMatchObject({ chapter: "chapter-one", fallen: [], casualties: [] });

		seedRandom(1);
		await resume();

		// No card, no banner: the map as it was.
		expect(topType()).toBe(MapState.type);
		expect(unitsInWorld(world).map((entity) => entity.getComponent(UnitComponent).toObject())).toStrictEqual(before);
		expect(unit("dardan-niveli")?.getComponent(GridPositionComponent).read()).toStrictEqual({ column: 3, row: 4 });
		expect(unit("dardan-niveli")?.getComponent(TransformComponent).read().parent).toBe(stateManager.getState(MapState).getMap()?.getID());
		expect(turn().read()).toMatchObject({ number: 3, phase: UnitFaction.PLAYER });
		expect(convoy().toObject()).toStrictEqual(stored);
		expect(campaign().casualties).toStrictEqual(["hasan-eyletmez"]);
		expect(getRandomState()).toBe(dice);

		// The next turn opens the usual way.
		eventBus.dispatch("turn:changed", { number: 4, phase: UnitFaction.PLAYER });
		frame();
		expect(stateManager.peek()).toBeInstanceOf(PhaseBannerState);
	});

	test("A suspended battle is good for one time: resumed and quit, the run starts at the top of the chapter", async () => {
		await beginRun();
		await tick();
		const written = structuredClone(slots.get(CAMPAIGN_SLOT)) as Savegame;

		fell("hasan-eyletmez");
		await suspend();
		expect(slots.get(CAMPAIGN_SLOT)?.suspended).toBeDefined();
		await resume();

		const left = slots.get(CAMPAIGN_SLOT);
		expect(left).not.toHaveProperty("suspended");
		expect(left).toMatchObject({ chapter: written.chapter, roster: written.roster, fallen: written.fallen, convoy: written.convoy, casualties: [], randomState: written.randomState });

		// The browser is closed and opened again.
		stateManager.peek()?.onExit();
		stateManager.getCurrentStates().length = 0;
		await openTitle();
		choose(TitleRow.CONTINUE);
		expect(card()?.read()).toMatchObject({ chapter: "chapter-one" });
		enterBattle();
		expect(unit("hasan-eyletmez")).not.toBeNull();
	});

	test("A battle the store refuses is not left", async () => {
		await beginRun();
		await tick();
		const save = repository.save;
		const error = vi.spyOn(console, "error").mockImplementation(() => {});
		repository.save = () => Promise.reject(new Error("full"));

		askToSuspend();
		answer({ confirmedIndex: 0 });
		await tick();
		frame();
		frame();
		repository.save = save;

		expect(error).toHaveBeenCalled();
		error.mockRestore();
		expect(topType()).toBe(MapState.type);
		expect(world.entityWith(CampaignComponent)).not.toBeNull();
	});

	test.each([
		["Keep Playing", { confirmedIndex: 1 }],
		["cancel", { cancelled: true as const }]
	])("Asked whether to suspend, %s hands the battle back untouched", async (_, given) => {
		await beginRun();
		const before = unitsInWorld(world).length;

		askToSuspend();
		answer(given);
		frame();

		expect(topType()).toBe(MapState.type);
		expect(unitsInWorld(world)).toHaveLength(before);
		expect(slots.get(CAMPAIGN_SLOT)).not.toHaveProperty("suspended");
	});

	test("Without a run under way a decided battle is the objective feature's to start over", () => {
		// The map entered straight, the way the game ran before there was a campaign.
		stateManager.switch(MapState);
		frame(); // map:ready
		frame(); // turn:changed
		dismissBanner();

		expect(world.entityWith(CampaignComponent)).toBeNull();
		fell("dardan-niveli");
		acknowledge(); // ... and the battle is rebuilt

		expect(topType()).toBe(MapState.type);
		expect(ready).toHaveLength(2);
		expect(world.entityWith(ObjectiveComponent)?.getComponent(ObjectiveComponent).read().outcome).toBe("");
		expect(unit("dardan-niveli")).not.toBeNull();
	});
});
