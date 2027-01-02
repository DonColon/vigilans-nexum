import { AssetStorage } from "@/core/assets/AssetStorage";
import { LocalDatabase } from "@/core/database/LocalDatabase";
import { Repository } from "@/core/database/Repository";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { GameState } from "@/core/GameState";
import { Display } from "@/core/graphics/Display";
import { i18n, I18nService } from "@/core/i18n/I18n";
import { localizedText } from "@/core/i18n/LocalizedText";
import { getRandomState, setRandomState } from "@/core/math/generation/Randomizer";
import { Savegame, SAVEGAME_THUMBNAIL, snapshotWorld } from "@/core/model/Savegame";
import { GameCoreService } from "@/core/service/GameCoreService";
import { CampaignSavedEvent, CampaignSlotChosenEvent, MenuCancelledEvent, MenuConfirmedEvent, ObjectiveAcknowledgedEvent, TurnChangedEvent, UnitDiedEvent } from "@/game.events";
import { CAMPAIGN_SLOT, CampaignComponent, CampaignData, SAVE_SLOTS, UNSAVED_SLOT } from "@/game/campaign/components/CampaignComponent";
import { SaveSlotComponent, SaveSlotSummary, SlotPurpose } from "@/game/campaign/components/SaveSlotComponent";
import { TitleComponent } from "@/game/campaign/components/TitleComponent";
import { CAMPAIGN_ASSET, CampaignChapter, CampaignDocument, chapterAfter, chapterById, chapterNumber, chapterTitle, parseCampaign } from "@/game/campaign/content/Campaigns";
import { rested, rosterOf } from "@/game/campaign/rules/Roster";
import { restoreBattle, suspendedTurn, wasPreparing } from "@/game/campaign/rules/Suspension";
import { titleStage } from "@/game/campaign/rules/TitleStage";
import { deploymentAsset, parseDeployment, placementId } from "@/game/units/content/Deployments";
import { withAdded } from "@/game/units/content/UnitSheets";
import { ChapterCardState } from "@/game/campaign/states/ChapterCardState";
import { SaveSlotState } from "@/game/campaign/states/SaveSlotState";
import { BATTLE_BUNDLE, TITLE_BUNDLE } from "@/game/campaign/content/Bundles";
import { missingBundle } from "@/game/campaign/rules/Loading";
import { TitleState } from "@/game/campaign/states/TitleState";
import { OVERWRITE_MENU_ID, overwriteMenuRequest, OverwriteRow } from "@/game/campaign/view/OverwriteMenu";
import { formatSavedOn } from "@/game/campaign/view/SaveSlots";
import { SUSPEND_MENU_ID, suspendMenuRequest, SuspendRow } from "@/game/campaign/view/SuspendMenu";
import { TITLE_MENU_ID, TITLE_ROW_KEY, titleMenuPosition, TitleRow, titleRows } from "@/game/campaign/view/TitleScreen";
import { ConvoyComponent } from "@/game/convoy/components/ConvoyComponent";
import { mapAsset } from "@/game/map/content/Scenario";
import { MapState } from "@/game/map/states/MapState";
import { Outcome } from "@/game/objective/components/ObjectiveComponent";
import { InventoryEntry, UnitComponent, UnitData, UnitFaction } from "@/game/units/components/UnitComponent";
import { unitById, unitsInWorld, unitsOfFaction } from "@/game/units/rules/UnitLookup";
import { MenuStyle } from "@/game/ui/components/MenuComponent";
import { MenuState } from "@/game/ui/states/MenuState";

/**
 * The run from the title screen to the last chapter:
 *
 *  - `title:opened` reads every save slot; `campaign:slotRead`, once the
 *    store has answered, puts up the title picture that goes with the run
 *    written last (`rules/TitleStage`) and the title menu over it -
 *    "Continue" when any slot holds a run, "New Game" and "Options" always. The menu cannot be backed out of:
 *    cancelled, it goes straight back up.
 *  - "Options" asks for the settings screen (`options:requested`), the same one
 *    the map's menu opens; once it closes (`options:closed`) the menu is back.
 *  - The other rows open the save slot list ([[SaveSlotState]]): every slot with
 *    the chapter its run is on, its playtime, its date and the screen it was
 *    written from. "New Game" then begins a run at the campaign's first
 *    chapter in the chosen slot and writes it; "Continue" takes the chosen
 *    slot's run up again. Either way the chapter's card is switched to
 *    ([[ChapterCardState]]) - `CampaignSystem` enters the battle from there. A
 *    further battle of the same chapter has no card and is entered at once.
 *    Backing out of the list returns to the title menu. A slot that holds another
 *    run is written over only after a question (`view/OverwriteMenu`). A slot chosen while the
 *    battles are still being fetched ([[LoadingFlowSystem]]) waits on the list
 *    and is taken on `loading:finished`.
 *  - On `map:ready`, after every feature has set the battle up, the run is
 *    laid over it: a veteran gets the sheet it ended the last chapter with, a
 *    unit that has fallen for good is taken off the map, the convoy is
 *    refilled, and whoever the chapter deployed off a sheet is enrolled. Every
 *    attempt at a chapter starts from the same record.
 *  - A player unit's `unit:died` is noted as the battle's casualty - before the
 *    combat feature (0) takes the unit off the map, hence the higher priority.
 *  - `objective:acknowledged` on a victory is claimed ahead of the objective
 *    feature's restart: the survivors and the convoy are recorded, the
 *    casualties become the fallen and the run moves on. Within a chapter it is
 *    written by itself and the next battle follows. At the end of one the save
 *    slot list goes up, on the run's own slot: the slot chosen is written and is
 *    the run's from then on, backing out goes on unsaved. Then the next
 *    chapter's card goes up; after the last one the run is kept as completed, the
 *    card of the chapter the campaign announces is shown if there is one,
 *    `campaign:finished` is reported and the title returns. A defeat is left to the
 *    objective feature, which starts the chapter over. A `prologue` chapter
 *    lets nobody fall for good and carries nothing past its last battle.
 *  - `suspend:requested` is Fire Emblem's suspend: once the player has
 *    confirmed it, the battle is written into the slot as it stands and, when
 *    the store has taken it (`suspend:saved`), left for the title screen.
 *    "Continue" then skips the chapter card, builds the battle and lays the
 *    saved one over it (`rules/Suspension`). The suspended battle is struck
 *    from the slot as it is resumed, so it is good for one time: whoever quits
 *    without suspending again starts at the top of the chapter.
 *
 * A save is the framework's [[Savegame]] - the slot's header with the run's
 * playtime (which `CampaignSystem` keeps) and a thumbnail of the screen, and
 * the world as it stood - with the game's own fields merged in: the random
 * generator's state and the run itself (`CampaignComponent.toSave`). The
 * store is IndexedDB, which answers later: a read or a write is fired here
 * and its result is reported as an event, so nothing waits mid-frame.
 */
export class CampaignFlowSystem extends ReactiveSystem {
	@GameCoreService(AssetStorage)
	private assets!: AssetStorage;

	@GameCoreService(LocalDatabase)
	private database!: LocalDatabase;

	@GameCoreService(Display)
	private display!: Display;

	@GameCoreService(I18nService)
	private i18n!: I18nService;

	/** What the slots held when they were last read, by slot - the saves "Continue" offers. */
	private stored = new Map<number, Savegame>();

	/** The suspended battle being resumed, until its map stands. */
	private resuming: Savegame | null = null;

	/** The opening `turn:changed` of a resumed battle is still to come, and to be kept quiet. */
	private skippingOpening = false;

	/** A suspended battle is on its way to the store. */
	private suspending = false;

	/** The slot the player is being asked about, and what it was chosen for. */
	private overwriting: SlotChoice | null = null;

	/** Where the run goes once the player has saved at the end of a chapter, or chosen not to. Null while no chapter is ending. */
	private ending: { next: CampaignChapter | null; saving: boolean } | null = null;

	/** The map as the battle was won: the picture of the save that follows, by then long behind a scene and its curtain. */
	private picture = "";

	public initialize(): this {
		this.subscribe("title:opened", () => this.readSlots());
		this.subscribe("campaign:slotRead", (event) => this.showTitle(event.found));
		this.subscribe("ui:menuConfirmed", (event) => this.onTitleChoice(event));
		this.subscribe("ui:menuCancelled", (event) => this.onTitleCancelled(event));
		this.subscribe("suspend:requested", () => this.askToSuspend());
		this.subscribe("ui:menuConfirmed", (event) => this.onSuspendChoice(event));
		this.subscribe("ui:menuCancelled", (event) => this.onSuspendCancelled(event));
		this.subscribe("ui:menuConfirmed", (event) => this.onOverwriteChoice(event));
		this.subscribe("suspend:confirmed", () => this.suspend());
		this.subscribe("suspend:saved", () => this.leaveBattle());
		// Ahead of the turn feature (0) and the preparations (10): a resumed turn is not a new one.
		this.subscribe("turn:changed", (event) => this.skipOpening(event), 11);
		this.subscribe("campaign:slotChosen", (event) => this.onSlotChosen(event));
		this.subscribe("loading:finished", () => this.takeWaitingSlot());
		this.subscribe("options:closed", () => this.offerMenu(this.stored.size > 0, TitleRow.OPTIONS));
		this.subscribe("campaign:slotsClosed", () => this.onSlotsClosed());
		this.subscribe("campaign:saved", (event) => this.onSaved(event));
		this.subscribe("objective:decided", ({ outcome }) => outcome === Outcome.VICTORY && this.takePicture());
		// After every feature has put its part of the battle up (the enemy tags at -1).
		this.subscribe("map:ready", () => this.applyRun(), -2);
		// Before the combat feature (0) takes the fallen unit off the map, while its side can still be read.
		this.subscribe("unit:died", (event) => this.noteCasualty(event), 1);
		// Ahead of the objective feature's own restart (0), which a victory is taken from.
		this.subscribe("objective:acknowledged", (event) => this.onAcknowledged(event), 1);

		return this;
	}

	/** Asks the store for every slot; the answer lands as `campaign:slotRead`. */
	private readSlots(): void {
		this.repository()
			.then((repository) => repository.list())
			.then((saves) => {
				this.stored = new Map(saves.filter(isCampaignSave).map((save) => [save.id, save]));
				this.events.dispatch("campaign:slotRead", { found: this.stored.size > 0 });
			})
			.catch((error: unknown) => {
				console.error("The save slots could not be read:", error);
				this.stored = new Map();
				this.events.dispatch("campaign:slotRead", { found: false });
			});
	}

	/** The store has answered: the picture that goes with the run written last goes up, and the menu over it. */
	private showTitle(hasSave: boolean): void {
		const state = this.stateManager.peek();
		const screen = state instanceof TitleState ? state.getScreen() : null;

		if (screen !== null) {
			const component = screen.getComponent(TitleComponent);
			component.update(TitleComponent.showing(component.read(), titleStage(this.campaign(), this.stored.values())));
		}

		this.offerMenu(hasSave);
	}

	/** Puts the title menu up over the title screen, on its first row or the one named. Anywhere else nothing happens: the options screen closes over a battle too. */
	private offerMenu(hasSave: boolean, row?: TitleRow): void {
		const state = this.stateManager.peek();

		if (!(state instanceof TitleState)) {
			return;
		}

		const screen = state.getScreen();

		if (screen !== null) {
			const component = screen.getComponent(TitleComponent);
			component.update({ ...component.read(), hasSave, menuOpened: true });
		}

		const rows = titleRows(hasSave);

		this.stateManager.getState(MenuState).request({
			id: TITLE_MENU_ID,
			items: rows.map((row) => i18n(TITLE_ROW_KEY[row])),
			ids: [...rows],
			selectedIndex: row === undefined ? 0 : rows.indexOf(row),
			style: MenuStyle.BARE,
			position: titleMenuPosition(this.display.getViewportDimension(), rows.length)
		});
		this.stateManager.push(MenuState);
	}

	/** "Options" opens the settings; the other rows the slot list - "Continue" on the first occupied slot, "New Game" on the first empty one. */
	private onTitleChoice(event: MenuConfirmedEvent): void {
		if (event.menu !== TITLE_MENU_ID) {
			return;
		}

		if (event.row === TitleRow.OPTIONS) {
			this.openOptions();
			return;
		}

		this.openSlots(event.row === TitleRow.CONTINUE && this.stored.size > 0 ? SlotPurpose.CONTINUE : SlotPurpose.NEW_GAME);
	}

	/** Asks the options feature for its screen; the menu is offered again when that closes. */
	private openOptions(): void {
		const component = this.world.entityWith(TitleComponent)?.getComponent(TitleComponent);

		component?.update({ ...component.read(), menuOpened: false });
		this.events.dispatch("options:requested", {});
	}

	/** The title menu is the only way forward, so backing out of it puts it straight back up. */
	private onTitleCancelled(event: MenuCancelledEvent): void {
		if (event.menu === TITLE_MENU_ID) {
			this.offerMenu(this.stored.size > 0);
		}
	}

	/** Suspending leaves the battle, so the player is asked first. Without a run there is no slot to write to. */
	private askToSuspend(): void {
		if (this.suspending || this.world.entityWith(CampaignComponent) === null || !this.stateManager.getCurrentStates().some(isMap)) {
			this.events.dispatch("ui:refused", {});
			this.events.dispatch("suspend:cancelled", {});
			return;
		}

		this.stateManager.getState(MenuState).request(suspendMenuRequest(this.display.getViewportDimension()));
		this.stateManager.push(MenuState);
	}

	private onSuspendChoice(event: MenuConfirmedEvent): void {
		if (event.menu !== SUSPEND_MENU_ID) {
			return;
		}

		if (event.row === SuspendRow.SAVE) {
			this.events.dispatch("suspend:confirmed", {});
		} else {
			this.events.dispatch("suspend:cancelled", {});
		}
	}

	private onSuspendCancelled(event: MenuCancelledEvent): void {
		if (event.menu === SUSPEND_MENU_ID) {
			this.events.dispatch("suspend:cancelled", {});
		}
	}

	/**
	 * Writes the battle into the run's slot, beside the run as it stood when the
	 * chapter began. The battle is only left once the store has it - a write
	 * that fails costs the player nothing.
	 */
	private suspend(): void {
		const entity = this.world.entityWith(CampaignComponent);

		if (entity === null || this.suspending) {
			return;
		}

		const data = entity.getComponent(CampaignComponent).read();

		if (data.slot === UNSAVED_SLOT) {
			this.events.dispatch("ui:refused", {});
			this.events.dispatch("suspend:cancelled", {});
			return;
		}

		const snapshot = snapshotWorld(this.world, this.stateManager, this.display, data.slot, data.playtime);
		const chapterStart = this.stored.get(data.slot) ?? CampaignComponent.toSave(data, snapshot, getRandomState());

		this.suspending = true;
		this.store({ ...chapterStart, ...snapshot, suspended: { run: data, randomState: getRandomState() } })
			.then(() => this.events.dispatch("suspend:saved", {}))
			.catch((error: unknown) => {
				console.error("The battle could not be suspended:", error);
				this.events.dispatch("ui:refused", {});
				this.events.dispatch("suspend:cancelled", {});
			})
			.finally(() => (this.suspending = false));
	}

	/** Takes the battle and the run down and puts the title screen up. */
	private leaveBattle(): void {
		if (!this.stateManager.getCurrentStates().some(isMap)) {
			return;
		}

		// Down to the map first: a switch exits only the state on top, and the
		// map has to close for the features to clear the battle away.
		for (let top = this.stateManager.peek(); top !== null && !isMap(top); top = this.stateManager.peek()) {
			this.stateManager.pop();
		}

		const run = this.world.entityWith(CampaignComponent);

		if (run !== null) {
			this.world.unregisterEntity(run);
		}

		this.stateManager.switch(TitleState);
	}

	/** The save slot list over the title screen, every slot put into words. */
	private openSlots(purpose: SlotPurpose): void {
		const slots = Array.from({ length: SAVE_SLOTS }, (_, index) => this.summarize(index + 1));
		const goingOn = slots.findIndex((slot) => !slot.empty && !slot.ended);
		const taken = goingOn >= 0 ? goingOn : slots.findIndex((slot) => !slot.empty);
		const wanted = purpose === SlotPurpose.NEW_GAME ? slots.findIndex((slot) => slot.empty) : taken;

		if (purpose === SlotPurpose.SAVE) {
			const own = (this.world.entityWith(CampaignComponent)?.getComponent(CampaignComponent).read().slot ?? CAMPAIGN_SLOT) - 1;

			// In place of the battle, not over it: the map comes down with the chapter.
			this.stateManager.getState(SaveSlotState).request({ purpose, slots, selectedIndex: own });
			this.stateManager.switch(SaveSlotState);
			return;
		}

		this.stateManager.getState(SaveSlotState).request({ purpose, slots, selectedIndex: Math.max(0, wanted) });
		this.stateManager.push(SaveSlotState);
	}

	/** One slot as the list shows it. */
	private summarize(slot: number): SaveSlotSummary {
		const stored = this.stored.get(slot);

		if (stored === undefined) {
			return { slot, empty: true, chapter: "", number: 0, title: "", playtime: 0, savedOn: "", snapshot: "", suspendedTurn: 0, upcoming: false, ended: false };
		}

		const campaign = this.campaign();
		const next = stored.completed === true ? chapterAfter(campaign, stored.chapter) : null;
		const past = stored.completed === true && next === null;
		const upcoming = past ? campaign.upcoming : undefined;
		const chapter = next ?? chapterById(campaign, stored.chapter);
		const title = upcoming?.title ?? (past ? chapterTitle(campaign, stored.chapter) : (chapter?.title ?? null));

		return {
			slot,
			empty: false,
			chapter: chapter?.id ?? stored.chapter,
			number: chapterNumber(campaign, chapter?.id ?? stored.chapter) + (upcoming === undefined ? 0 : 1),
			title: title === null ? stored.chapter : localizedText(title, this.i18n.getLocale(), this.i18n.getFallbackLocale()),
			playtime: stored.playtime,
			savedOn: formatSavedOn(stored.modifiedOn, this.i18n.getLocale()),
			snapshot: stored.screenshot,
			suspendedTurn: stored.suspended === undefined ? 0 : suspendedTurn(stored.entities),
			upcoming: upcoming !== undefined,
			ended: past && upcoming === undefined
		};
	}

	/** A slot was chosen. One that holds another run is only written over once the player has said so. */
	private onSlotChosen({ purpose, slot }: CampaignSlotChosenEvent): void {
		const own = this.ending === null ? UNSAVED_SLOT : this.world.entityWith(CampaignComponent)?.getComponent(CampaignComponent).read().slot;

		if (purpose === SlotPurpose.CONTINUE || !this.stored.has(slot) || slot === own) {
			this.takeSlot({ purpose, slot });
			return;
		}

		this.overwriting = { purpose, slot };
		this.stateManager.getState(MenuState).request(overwriteMenuRequest(this.display.getViewportDimension(), slot));
		this.stateManager.push(MenuState);
	}

	/** The answer to that question. Kept, the run stays and so does the list. */
	private onOverwriteChoice(event: MenuConfirmedEvent): void {
		const choice = this.overwriting;

		if (event.menu !== OVERWRITE_MENU_ID || choice === null) {
			return;
		}

		this.overwriting = null;

		if (event.row === OverwriteRow.OVERWRITE) {
			this.takeSlot(choice);
		}
	}

	/** What a slot was chosen for: its run is taken up, or a new one begun in it. An empty slot cannot be continued - nothing happens. */
	private takeSlot(event: SlotChoice): void {
		if (event.purpose === SlotPurpose.SAVE) {
			this.saveEnding(event.slot);
			return;
		}

		const stored = this.stored.get(event.slot);

		if (event.purpose === SlotPurpose.CONTINUE && (stored === undefined || this.summarize(event.slot).ended)) {
			return;
		}

		if (this.waitsForBattles()) {
			return;
		}

		// The list comes down first: switching to the card exits only the state
		// on top, and the title screen under the list has to be torn down too.
		if (this.stateManager.peek() instanceof SaveSlotState) {
			this.stateManager.pop();
		}

		if (event.purpose === SlotPurpose.CONTINUE && stored !== undefined) {
			this.continueRun(stored);
		} else {
			this.beginRun(event.slot);
		}
	}

	/** Whether the battles are still being fetched. The list then keeps the choice and stays up; a fetch that failed is tried again. */
	private waitsForBattles(): boolean {
		const missing = missingBundle(this.world, [TITLE_BUNDLE, BATTLE_BUNDLE]);

		if (missing === null) {
			return false;
		}

		const component = this.world.entityWith(SaveSlotComponent)?.getComponent(SaveSlotComponent);
		component?.update({ ...component.read(), waiting: true });

		if (missing.failed) {
			this.events.dispatch("loading:retried", {});
		}

		return true;
	}

	/** The battles are there: the slot chosen in the meantime is taken. */
	private takeWaitingSlot(): void {
		const data = this.world.entityWith(SaveSlotComponent)?.getComponent(SaveSlotComponent).read();
		const slot = data === undefined ? null : SaveSlotComponent.selected(data);

		if (data?.waiting === true && slot !== null) {
			this.takeSlot({ purpose: data.purpose, slot: slot.slot });
		}
	}

	/** A fresh run at the campaign's first chapter, written to the slot. */
	private beginRun(slot: number): void {
		const campaign = this.campaign();
		const first = campaign.chapters[0];
		const data = CampaignComponent.begin(slot, first.id);

		this.install(data);
		this.write(data);
		this.startChapter(campaign, first);
	}

	/** The slot's run taken up again from the top of the chapter it was on, the dice where they were left. */
	private continueRun(stored: Savegame): void {
		const campaign = this.campaign();
		const chapter = chapterById(campaign, stored.chapter);

		if (chapter === null) {
			console.error(`The saved run is on chapter "${stored.chapter}", which this campaign does not have - starting over`);
			this.beginRun(stored.id);
			return;
		}

		if (stored.suspended !== undefined) {
			this.resume(stored, stored.suspended.run, campaign, chapter);
			return;
		}

		const run = CampaignComponent.fromSave(stored);
		const next = stored.completed === true ? chapterAfter(campaign, chapter.id) : null;

		setRandomState(stored.randomState);

		if (stored.completed === true && next === null && this.announceUpcoming()) {
			return;
		}

		if (next === null) {
			this.install(run);
			this.startChapter(campaign, chapter);
			return;
		}

		// Saved at the end of what was the last chapter then: it goes on at the one that has come since.
		const onward = this.clearedRun(run, chapter, next, run.roster, run.convoy);
		this.install(onward);
		this.write(onward);
		this.startChapter(campaign, next);
	}

	/** Goes straight back into the suspended battle, and strikes it from the slot: what is left there is the top of the chapter. */
	private resume(stored: Savegame, run: CampaignData, campaign: CampaignDocument, chapter: CampaignChapter): void {
		const chapterStart = { ...stored };
		delete chapterStart.suspended;
		this.store(chapterStart).catch((error: unknown) => console.error("The suspended battle could not be struck from its slot:", error));

		this.install(structuredClone(run));
		this.resuming = stored;
		this.events.dispatch("campaign:chapterStarted", { chapter: chapter.id, number: chapterNumber(campaign, chapter.id), resumed: !wasPreparing(stored.entities), continues: false });
		this.enterBattle(chapter);
	}

	/** Straight into the battle, with no card before it. */
	private enterBattle(chapter: CampaignChapter): void {
		const map = this.stateManager.getState(MapState.type);

		if (map instanceof MapState) {
			map.request({ scenario: chapter.id, map: mapAsset(chapter.map) });
		}

		this.stateManager.switch(MapState.type);
	}

	/** Puts the chapter's card up; the battle follows from there. A further battle of the same chapter has none and is entered at once. */
	private startChapter(campaign: CampaignDocument, chapter: CampaignChapter): void {
		const number = chapterNumber(campaign, chapter.id);

		this.events.dispatch("campaign:chapterStarted", { chapter: chapter.id, number, resumed: false, continues: chapter.continues === true });

		if (chapter.continues === true) {
			this.enterBattle(chapter);
			return;
		}

		this.stateManager.getState(ChapterCardState).request({
			chapter: chapter.id,
			number,
			title: localizedText(chapter.card ?? chapter.title, this.i18n.getLocale(), this.i18n.getFallbackLocale()),
			map: mapAsset(chapter.map)
		});
		this.stateManager.switch(ChapterCardState);
	}

	/** Lays the run over a battle that has just been set up. */
	private applyRun(): void {
		const entity = this.world.entityWith(CampaignComponent);

		if (entity === null) {
			return;
		}

		if (this.resuming !== null) {
			const { entities, suspended } = this.resuming;
			this.resuming = null;
			this.skippingOpening = !wasPreparing(entities);

			restoreBattle(this.world, entities);
			setRandomState(suspended?.randomState ?? getRandomState());
			return;
		}

		const component = entity.getComponent(CampaignComponent);
		const data = CampaignComponent.opened(component.read());
		component.update(data);

		const placements = parseDeployment(this.assets.getJson(deploymentAsset(data.chapter))).units;

		for (const unit of unitsOfFaction(unitsInWorld(this.world), UnitFaction.PLAYER)) {
			const sheet = unit.getComponent(UnitComponent);
			const id = sheet.read().id;

			if (CampaignComponent.isFallen(data, id)) {
				this.world.unregisterEntity(unit);
				continue;
			}

			const veteran = CampaignComponent.veteran(data, id);

			if (veteran !== null) {
				// How anybody looks is the battle's to say, not the save's - the pack is the unit's own.
				const returning = { ...veteran, sprite: sheet.read().sprite };
				const placement = placements.find((candidate) => placementId(candidate) === id);
				sheet.update(rested(placement === undefined ? returning : withAdded(returning, placement)));
			}
		}

		const convoy = this.world.entityWith(ConvoyComponent);

		if (convoy !== null) {
			convoy.getComponent(ConvoyComponent).update({ items: data.convoy.map((entry) => ({ ...entry })) });
		}

		// New joiners are part of the army from here on - benched later, they are still carried.
		component.update(CampaignComponent.enrolled(component.read(), rosterOf(unitsInWorld(this.world))));
	}

	/** The turn feature opens every battle on turn one; a resumed one is already under way and gets no banner. */
	private skipOpening(event: TurnChangedEvent): void {
		if (this.skippingOpening) {
			this.skippingOpening = false;
			event.stopPropagation();
		}
	}

	private noteCasualty(event: UnitDiedEvent): void {
		const entity = this.world.entityWith(CampaignComponent);
		const unit = unitById(unitsInWorld(this.world), event.unitId);

		if (entity === null || unit === null || unit.getComponent(UnitComponent).read().faction !== UnitFaction.PLAYER) {
			return;
		}

		const component = entity.getComponent(CampaignComponent);
		component.update(CampaignComponent.withCasualty(component.read(), event.unitId));
	}

	private onAcknowledged(event: ObjectiveAcknowledgedEvent): void {
		const entity = this.world.entityWith(CampaignComponent);

		if (entity === null || event.outcome !== Outcome.VICTORY) {
			return;
		}

		// A won battle does not start over - it leads on.
		event.stopPropagation();

		const component = entity.getComponent(CampaignComponent);
		const data = component.read();
		const campaign = this.campaign();
		const next = chapterAfter(campaign, data.chapter);
		const roster = rosterOf(unitsInWorld(this.world));
		const convoy = this.world.entityWith(ConvoyComponent)?.getComponent(ConvoyComponent).read().items ?? [];

		const cleared = this.clearedRun(data, chapterById(campaign, data.chapter), next, roster, convoy);
		component.update(cleared);
		this.events.dispatch("campaign:chapterCleared", { chapter: data.chapter, next: next?.id ?? "" });

		// A further battle of the same chapter: written by itself, and straight on.
		if (next?.continues === true) {
			this.write(cleared);
			this.startChapter(campaign, next);
			return;
		}

		this.ending = { next, saving: false };

		if (data.slot === UNSAVED_SLOT) {
			this.leadOn();
		} else {
			this.openSlots(SlotPurpose.SAVE);
		}
	}

	/** The chapter's end is written to the slot chosen, which is the run's from here on. The list stays up until the store has it. */
	private saveEnding(slot: number): void {
		const run = this.world.entityWith(CampaignComponent)?.getComponent(CampaignComponent).read();

		if (this.ending === null || this.ending.saving || run === undefined) {
			return;
		}

		this.ending.saving = true;

		const save = this.recordOf({ ...run, slot });

		this.store(this.ending.next === null ? { ...save, completed: true } : save)
			.then(() => this.events.dispatch("campaign:saved", { slot }))
			.catch((error: unknown) => {
				console.error("The run could not be saved:", error);
				this.ending = this.ending === null ? null : { ...this.ending, saving: false };
				this.events.dispatch("ui:refused", {});
			});
	}

	private takePicture(): void {
		this.picture = this.display.thumbnail(SAVEGAME_THUMBNAIL.width, SAVEGAME_THUMBNAIL.height);
	}

	private onSaved(event: CampaignSavedEvent): void {
		if (this.ending?.saving !== true) {
			return;
		}

		const component = this.world.entityWith(CampaignComponent)?.getComponent(CampaignComponent);

		component?.update({ ...component.read(), slot: event.slot });
		this.leadOn();
	}

	/** The list was backed out of: at the end of a chapter the story goes on unsaved, on the title its menu comes back. */
	private onSlotsClosed(): void {
		if (this.ending === null) {
			this.offerMenu(this.stored.size > 0);
		} else if (!this.ending.saving) {
			this.leadOn();
		}
	}

	/** Past the end of a chapter: to the next one's card, or after the last to the title. */
	private leadOn(): void {
		const next = this.ending?.next ?? null;

		this.ending = null;
		this.picture = "";

		if (next !== null) {
			this.startChapter(this.campaign(), next);
		} else if (!this.announceUpcoming()) {
			this.events.dispatch("campaign:finished", {});
			this.stateManager.switch(TitleState);
		}
	}

	/** Puts up the card of the chapter that comes after the last one, if the campaign names it. The title follows it. */
	private announceUpcoming(): boolean {
		const { chapters, upcoming } = this.campaign();

		if (upcoming === undefined) {
			return false;
		}

		const number = chapterNumber(this.campaign(), chapters[chapters.length - 1].id) + 1;

		this.stateManager
			.getState(ChapterCardState)
			.request({ chapter: "", number, title: localizedText(upcoming.title, this.i18n.getLocale(), this.i18n.getFallbackLocale()), map: "", upcoming: true });
		this.stateManager.switch(ChapterCardState);

		return true;
	}

	/** What the run carries on to `next`: everything, or - leaving or inside the prologue - only what the story lets it. Without a next chapter it stays on the one it has cleared. */
	private clearedRun(data: CampaignData, chapter: CampaignChapter | null, next: CampaignChapter | null, roster: UnitData[], convoy: InventoryEntry[]): CampaignData {
		if (chapter?.prologue !== true) {
			return CampaignComponent.cleared(data, roster, convoy, next?.id ?? data.chapter);
		}

		if (next === null) {
			return CampaignComponent.prologueCleared(data, roster, data.chapter);
		}

		return next.prologue === true ? CampaignComponent.prologueCleared(data, roster, next.id) : CampaignComponent.prologueEnded(data, next.id);
	}

	/** The run's entity - one at a time; a run begun over the top of another replaces it. */
	private install(data: CampaignData): void {
		const existing = this.world.entityWith(CampaignComponent);

		if (existing !== null) {
			this.world.unregisterEntity(existing);
		}

		this.world.createEntity().addComponent(CampaignComponent, data);
	}

	/**
	 * Fires a write of the run to its slot - the framework's snapshot of the
	 * world as it stands (the screen as the battle ended is the slot's picture)
	 * with the run laid into it; `campaign:saved` lands once the store has
	 * taken it.
	 */
	private write(data: CampaignData): void {
		if (data.slot === UNSAVED_SLOT) {
			return;
		}

		const save = this.recordOf(data);
		this.picture = "";

		this.store(save)
			.then(() => this.events.dispatch("campaign:saved", { slot: data.slot }))
			.catch((error: unknown) => console.error("The run could not be saved:", error));
	}

	/** The run as a save, with the picture of the battle it has just won, if any. */
	private recordOf(data: CampaignData): Savegame {
		const snapshot = snapshotWorld(this.world, this.stateManager, this.display, data.slot, data.playtime);

		return CampaignComponent.toSave(data, this.picture === "" ? snapshot : { ...snapshot, screenshot: this.picture }, getRandomState());
	}

	/** Writes a record to its slot; `stored` follows once the store has taken it. */
	private async store(save: Savegame): Promise<void> {
		const record = JSON.parse(JSON.stringify(save)) as Savegame;
		const repository = await this.repository();

		await repository.save(record);
		this.stored.set(record.id, record);
	}

	/** The saves' repository, as a promise so a store that is not connected fails the same way a failed read does. */
	private repository(): Promise<Repository<"savegames">> {
		return new Promise((resolve) => resolve(this.database.getRepository("savegames")));
	}

	/** The campaign sheet. It is a build error for the bundle not to carry one, so this throws rather than falling back. */
	private campaign(): CampaignDocument {
		return parseCampaign(this.assets.getJson(CAMPAIGN_ASSET));
	}
}

/** A slot off the list, and what it was chosen for. */
type SlotChoice = Pick<CampaignSlotChosenEvent, "purpose" | "slot">;

/** Whether the battle map is this state. Matched by type, so a spec can stand in a stub for the real map. */
function isMap(state: GameState): boolean {
	return (state.constructor as typeof GameState).type === MapState.type;
}

/** Whether what came out of the store is a save this build can take a run up from. */
function isCampaignSave(value: unknown): value is Savegame {
	if (typeof value !== "object" || value === null) {
		return false;
	}

	const data = value as Record<string, unknown>;

	return typeof data.id === "number" && typeof data.chapter === "string" && Array.isArray(data.roster) && Array.isArray(data.fallen) && Array.isArray(data.convoy) && Array.isArray(data.casualties);
}
