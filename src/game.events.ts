import { GameEvent } from "@/core/events/GameEvent";
import type { StatBoost } from "@/game/units/content/UnitCatalog";
import type { UnitFaction } from "@/game/units/components/UnitComponent";
import type { Outcome } from "@/game/objective/components/ObjectiveComponent";
import type { SceneKind } from "@/game/cutscene/content/Cutscenes";
import type { MusicId } from "@/game/sound/content/Music";
import type { SoundId } from "@/game/sound/content/Sounds";

/** The player pressed confirm on a battle map tile. */
export interface TileConfirmedEvent extends GameEvent {
	column: number;
	row: number;
	/** Terrain id of the tile, e.g. "plain" / "fort". */
	terrain: string;
}

/** The player chose a row in an open menu. The menu has already closed. */
export interface MenuConfirmedEvent extends GameEvent {
	/** `id` of the menu, as passed to `MenuState.request`. */
	menu: string;
	/**
	 * Stable id of the chosen row, as passed in `MenuRequest.ids` - what a
	 * listener should branch on. Empty for a menu that did not name its rows,
	 * which then only has `index` and the (translated) `item` to go on.
	 */
	row: string;
	index: number;
	item: string;
}

/** The player backed out of an open menu without choosing. */
export interface MenuCancelledEvent extends GameEvent {
	menu: string;
}

/** A textbox finished and closed. */
export interface DialogClosedEvent extends GameEvent {
	dialog: string;
}

/** A notice was acknowledged and closed. */
export interface PopupClosedEvent extends GameEvent {
	popup: string;
}

/** The player chose something that cannot be had - an empty slot to continue, a tile nobody deploys on. Nothing happened. */
export type RefusedEvent = GameEvent;

/** A sound is to be heard now. Which take of it, and whether another sound stands for it already, is the sound feature's. */
export interface SoundRequestedEvent extends GameEvent {
	sound: SoundId;
}

/** The player pressed the cancel button on a battle map (Fire Emblem's B). */
export type TileCancelledEvent = GameEvent;

/**
 * A battle map finished setting up. Carries the id its entity was created
 * with, and the scenario it was built for - the features that put things on
 * the map read that scenario's documents (see `src/game/map/content/Scenario`).
 */
export interface MapReadyEvent extends GameEvent {
	mapId: string;
	columns: number;
	rows: number;
	scenario: string;
}

/** The map on screen shows another place while a scene is played there, or the battle's own again. The battle itself goes on unchanged. */
export type MapChangedEvent = GameEvent;

/** A battle map tore down - the cursor and grid entities are gone. */
export type MapClosedEvent = GameEvent;

/** The player picked a unit up off the map; the movement overlay is now showing. */
export interface UnitSelectedEvent extends GameEvent {
	unitId: string;
	column: number;
	row: number;
}

/** The player set a unit down on a new tile. */
export interface UnitMovedEvent extends GameEvent {
	unitId: string;
	fromColumn: number;
	fromRow: number;
	toColumn: number;
	toRow: number;
}

/** The player put the selected unit back without moving it. */
export interface UnitDeselectedEvent extends GameEvent {
	unitId: string;
}

/**
 * A unit that had moved went back to where its move started - the command
 * menu was cancelled - and is to be picked up again from there.
 */
export interface UnitReturnedEvent extends GameEvent {
	unitId: string;
	column: number;
	row: number;
}

/** A unit finished its action for the turn - it is now spent. */
export interface UnitActedEvent extends GameEvent {
	unitId: string;
}

/** The player readied a different weapon from a unit's items menu. */
export interface UnitEquippedEvent extends GameEvent {
	unitId: string;
	weaponId: string;
}

/** The player put a unit's readied weapon away - it now has nothing equipped. */
export interface UnitUnequippedEvent extends GameEvent {
	unitId: string;
}

/** The player dropped an item or weapon from a unit's pack for good. */
export interface UnitDroppedItemEvent extends GameEvent {
	unitId: string;
	itemId: string;
}

/**
 * The player used a consumable from a unit's pack. `healed` is the HP it
 * restored (0 for a non-healing item); `gains` the permanent stat gains it
 * granted, every stat listed and zero where it granted nothing.
 */
export interface UnitUsedItemEvent extends GameEvent {
	unitId: string;
	itemId: string;
	healed: number;
	gains: StatBoost;
}

/** The player chose "Attack" and a target - the battle forecast should open. */
export interface CombatRequestedEvent extends GameEvent {
	attackerId: string;
	defenderId: string;
}

/** The player confirmed the forecast - fight with `weaponId`. `sure` makes it a single strike that lands and is not countered. */
export interface CombatConfirmedEvent extends GameEvent {
	attackerId: string;
	defenderId: string;
	weaponId: string;
	sure?: boolean;
}

/** The player backed out of the forecast without fighting. */
export interface CombatCancelledEvent extends GameEvent {
	attackerId: string;
}

/**
 * The dice have been rolled and the HP written - the fight is decided, though
 * its animation is still to play and nobody has been taken off the map yet.
 * Anything that needs both combatants still standing to score the fight (the
 * experience it was worth) reads them here; `combat:resolved` comes once the
 * animation has landed and the fallen are gone.
 */
export interface CombatFoughtEvent extends GameEvent {
	attackerId: string;
	defenderId: string;
	/** Each side swung at least once - a defender with nothing in reach never does. */
	attackerSwung: boolean;
	defenderSwung: boolean;
	/** At least one of the side's strikes took HP off the other. */
	attackerDealtDamage: boolean;
	defenderDealtDamage: boolean;
	/** How many of each side's strikes connected, whether they hurt or not - what wears a shield down. */
	attackerHits: number;
	defenderHits: number;
	attackerDefeated: boolean;
	defenderDefeated: boolean;
}

/** A fight finished. The HP changes and any deaths have already been applied. */
export interface CombatResolvedEvent extends GameEvent {
	attackerId: string;
	defenderId: string;
	attackerDefeated: boolean;
	defenderDefeated: boolean;
}

/** A unit was reduced to 0 HP and taken off the map. */
export interface UnitDiedEvent extends GameEvent {
	unitId: string;
}

/** The player chose "Staff" - the unit's staves should be offered, then someone to use one on. */
export interface StaffRequestedEvent extends GameEvent {
	unitId: string;
}

/** The player settled on a staff and an ally to use it on. */
export interface StaffConfirmedEvent extends GameEvent {
	unitId: string;
	targetId: string;
	staffId: string;
}

/** The healer raises the staff: the cast is on show from here to `staff:landed`. Not reported when battle animations are off. */
export interface StaffRaisedEvent extends GameEvent {
	unitId: string;
	targetId: string;
	staffId: string;
}

/** The cast has run its course; the staff takes effect now. */
export interface StaffLandedEvent extends GameEvent {
	unitId: string;
	targetId: string;
	staffId: string;
}

/** The player backed out of the staff list or the target choice - no staff was raised, so the unit still has its turn. */
export interface StaffCancelledEvent extends GameEvent {
	unitId: string;
}

/** A staff was used. The HP is already restored and the staff's charge spent; healing is the unit's action for the turn. */
export interface StaffResolvedEvent extends GameEvent {
	unitId: string;
	targetId: string;
	staffId: string;
	/** HP the staff put back. */
	healed: number;
}

/**
 * A player unit was handed experience for what it just did. The points - and
 * the level, when one was reached - are already on the unit; `levelUp` carries
 * what the level rolled, or null when the gain fell short of one.
 */
export interface ExperienceGainedEvent extends GameEvent {
	unitId: string;
	/** Points actually added, after clipping at the top of the ladder. */
	gained: number;
	levelUp: { level: number; gains: StatBoost } | null;
}

/** The experience bar (and the level-up notice, if there was one) has been shown and dismissed. */
export interface ExperienceShownEvent extends GameEvent {
	unitId: string;
}

/** The player chose "Door" beside a locked door - it should be opened with the key the unit carries. */
export interface DoorRequestedEvent extends GameEvent {
	unitId: string;
	doorId: string;
}

/** A door was opened: the map draws it open and the tile can be walked through. Opening it is the unit's action for the turn. */
export interface DoorOpenedEvent extends GameEvent {
	unitId: string;
	doorId: string;
}

/** The player chose "Chest" on a locked chest - it should be opened with the key the unit carries. */
export interface ChestRequestedEvent extends GameEvent {
	unitId: string;
	chestId: string;
}

/** A chest was opened and what was in it handed over. Opening it is the unit's action for the turn. */
export interface ChestOpenedEvent extends GameEvent {
	unitId: string;
	chestId: string;
	/** Catalog id of what was inside, empty when the chest was bare. */
	itemId: string;
}

/** The lock was not there to open after all - nothing happened, so the unit still has its turn. */
export interface LockCancelledEvent extends GameEvent {
	unitId: string;
}

/** The player chose "Trade" and an ally beside the unit - the trade screen should open. */
export interface TradeRequestedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
}

/** A pack entry crossed between the two units on the trade screen. */
export interface TradeSwappedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
}

/** The trade screen closed. Trading is a free action, so the unit can still act. */
export interface TradeClosedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
}

/** The player chose "Talk" - the conversation between these two should play. */
export interface TalkRequestedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
}

/** The player settled on who to talk to - the conversation with them should play. */
export interface TalkConfirmedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
}

/** The player backed out of choosing who to talk to. */
export interface TalkCancelledEvent extends GameEvent {
	unitId: string;
}

/** A conversation finished. Talking is free, so the unit still has its turn. */
export interface TalkFinishedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
	conversationId: string;
}

/** The player chose a positional ability's row (Shove, Swap, ...) - someone in reach should be picked to use it on. */
export interface PositionalRequestedEvent extends GameEvent {
	unitId: string;
	/** The ability's id - the row ids are the ability ids (see `PositionalAbility`). */
	ability: string;
}

/** The player settled on who to use the ability on. */
export interface PositionalConfirmedEvent extends GameEvent {
	unitId: string;
	ability: string;
	targetId: string;
}

/** The player backed out of choosing who to move - nobody moved, so the unit still has its turn. */
export interface PositionalCancelledEvent extends GameEvent {
	unitId: string;
}

/** One unit's slide under a positional ability, as `positional:resolved` reports it. */
export interface PositionalResolvedStep {
	unitId: string;
	fromColumn: number;
	fromRow: number;
	toColumn: number;
	toRow: number;
}

/**
 * A positional ability was used. Every moved unit already stands on its new
 * tile and its token is sliding there; using one is the unit's action for the
 * turn, so the move flow spends the user on this.
 */
export interface PositionalResolvedEvent extends GameEvent {
	unitId: string;
	ability: string;
	targetId: string;
	steps: PositionalResolvedStep[];
}

/** Hand this catalog item to this unit, putting it in the army convoy if the pack is full. */
export interface ConvoyRequestedEvent extends GameEvent {
	unitId: string;
	itemId: string;
}

/**
 * The item has been handed over: it is in the pack, or something is in the
 * convoy to make room for it.
 */
export interface ConvoyDeliveredEvent extends GameEvent {
	unitId: string;
	/** Catalog id of what was handed over, empty when the id was in neither catalog. */
	itemId: string;
	/** Catalog id of what went to the convoy - the incoming item itself, one the unit gave up, or empty when the pack had room. */
	storedId: string;
}

/** The player chose "Visit" on the house their unit is standing on - the villager should speak. */
export interface VisitRequestedEvent extends GameEvent {
	unitId: string;
	houseId: string;
}

/** Nobody was in after all - the visit never happened, so the unit still has its turn. */
export interface VisitCancelledEvent extends GameEvent {
	unitId: string;
}

/** A house was called on. The door has shut and anything handed over is already in the pack. */
export interface VisitFinishedEvent extends GameEvent {
	unitId: string;
	houseId: string;
	/** Catalog id of what was handed over, empty when the house only had words or the pack was full. */
	itemId: string;
}

/** The player asked for the army-wide enemy-range overlay to be switched on or off. */
export type MapThreatToggledEvent = GameEvent;

/** The enemy-range overlay went up. `unitIds` are the enemies it covers; `all` marks the army-wide one. */
export interface ThreatShownEvent extends GameEvent {
	unitIds: string[];
	all: boolean;
}

/** The enemy-range overlay came back down. */
export type ThreatClearedEvent = GameEvent;

/** The player pressed the info button on a battle map tile - whoever is standing there should have their sheet shown. */
export interface MapInfoRequestedEvent extends GameEvent {
	column: number;
	row: number;
}

/** A request to open the options screen (from the global command menu or the title menu). */
export type OptionsRequestedEvent = GameEvent;

/**
 * The options screen was closed. Every change was applied as it was made, so all
 * this reports is the row it was left on - which is what re-opening it comes
 * back to. The screen is gone by the time this lands, which is why the row
 * travels with the event rather than being read back off the state.
 */
export interface OptionsClosedEvent extends GameEvent {
	selectedIndex: number;
}

/** A request to open the unit sheet on `unitId`, with left and right paging through `unitIds` (from the army list). */
export interface StatusRequestedEvent extends GameEvent {
	unitIds: string[];
	unitId: string;
}

/** The unit sheet (status screen) went up for this unit. */
export interface StatusOpenedEvent extends GameEvent {
	unitId: string;
}

/**
 * The status screen was closed. It is a readout, so nothing about the unit
 * changed; it reports the unit it was left on - paging through the sheets moves
 * the map cursor with them, so that is where the cursor now sits. The screen is
 * gone by the time this lands, which is why the id travels with the event.
 */
export interface StatusClosedEvent extends GameEvent {
	unitId: string;
}

/** A request to open the army list (from the global command menu). */
export type RosterRequestedEvent = GameEvent;

/**
 * The army list was closed. Nothing about the army changed - it is a readout - so
 * all it reports is the row it was left on, which is what re-opening it comes
 * back to. The list itself is gone by the time this lands, which is exactly why
 * the row travels with the event rather than being read back off the state.
 */
export interface RosterClosedEvent extends GameEvent {
	selectedIndex: number;
}

/** A row of a selectable army list was confirmed; the list is still up. */
export interface RosterConfirmedEvent extends GameEvent {
	unitId: string;
	selectedIndex: number;
}

/**
 * A request to end the current phase: the player's from the global command
 * menu's "End Turn", the enemy's from the enemy phase once it has nobody left
 * to move.
 */
export type TurnEndEvent = GameEvent;

/** A new phase began - `number` is the turn it belongs to, `phase` the side whose units now act. */
export interface TurnChangedEvent extends GameEvent {
	number: number;
	phase: UnitFaction;
}

/** The player chose "Seize" - the commander is standing on the objective's tile and claims it. */
export interface SeizeRequestedEvent extends GameEvent {
	unitId: string;
}

/**
 * The battle is decided: the objective was met, or the army lost. Nothing is
 * shown yet - the outcome banner waits for whatever is over the map (the last
 * fight's experience bar) before it goes up - but the turns stop here.
 */
export interface ObjectiveDecidedEvent extends GameEvent {
	outcome: Outcome;
}

/**
 * The outcome banner was acknowledged and everything over the map has come
 * down. What happens next is the listeners': the objective feature starts the
 * battle over, and a feature that knows what a won battle leads to - the
 * campaign - takes a victory off its hands with `stopPropagation()`.
 */
export interface ObjectiveAcknowledgedEvent extends GameEvent {
	outcome: Outcome;
}

/** The "Chain Attack" row was chosen: the preview of the formations on offer opens. */
export interface ChainRequestedEvent extends GameEvent {
	unitId: string;
}

/** The player backed out of the chain preview; nothing happened and the unit still has its action. */
export interface ChainCancelledEvent extends GameEvent {
	unitId: string;
}

/** A formation was chosen and the chain begins. A `chain` objective is won here, before the strikes play out. */
export interface ChainStartedEvent extends GameEvent {
	unitId: string;
	targetId: string;
	partnerIds: string[];
}

/** The last strike of a chain has played out and the map is about to be handed back. */
export interface ChainFinishedEvent extends GameEvent {
	targetId: string;
}

/** A request to open the objective screen (from the global command menu). */
export type ObjectiveRequestedEvent = GameEvent;

/** The objective screen was closed. It is a readout, so nothing changed and there is nothing to report. */
export type ObjectiveClosedEvent = GameEvent;

/** The start screen went up, the first thing the game shows. The campaign feature begins to fetch the title and then the battles. */
export type StartOpenedEvent = GameEvent;

/** A bundle of assets could not be fetched. The screen waiting for it asks the player to try again. */
export interface LoadingFailedEvent extends GameEvent {
	bundle: string;
}

/** The player wants the bundle that failed fetched once more. */
export type LoadingRetriedEvent = GameEvent;

/** Every bundle is there; nothing is fetched from here on. */
export type LoadingFinishedEvent = GameEvent;

/** The title screen went up. The campaign feature reads the save slot in answer, and puts the title menu up once it knows what to offer. */
export type TitleOpenedEvent = GameEvent;

/** A request to suspend the battle (from the global command menu or the preparations menu): write it down as it stands and go back to the title. The campaign feature asks the player first. */
export type SuspendRequestedEvent = GameEvent;

/** The player said yes to suspending. Written a frame later, so the slot's picture is of the map and not of the question. */
export type SuspendConfirmedEvent = GameEvent;

/** The battle was not suspended - the player stays, or the store refused it. Whoever asked can put its own menu back up. */
export type SuspendCancelledEvent = GameEvent;

/** The store took the suspended battle; the title screen follows. */
export type SuspendSavedEvent = GameEvent;

/** The save slots were read: `found` says whether any holds a run to continue. Lands after `title:opened`, once the store has answered. */
export interface CampaignSlotReadEvent extends GameEvent {
	found: boolean;
}

/** A slot was chosen off the save slot list - to take its run up, to begin a new one in, or to save to at the end of a chapter. */
export interface CampaignSlotChosenEvent extends GameEvent {
	purpose: "continue" | "new" | "save";
	slot: number;
}

/** The save slot list was backed out of; the title menu comes back. */
export type CampaignSlotsClosedEvent = GameEvent;

/** A chapter began - a new run's first, a continued run's, or the one after a won battle. Its card goes up, or its battle when it has none. */
export interface CampaignChapterStartedEvent extends GameEvent {
	chapter: string;
	/** The chapter's place in the campaign, one-based. */
	number: number;
	/** Its battle is taken up where it was suspended, its first turn already opened. */
	resumed: boolean;
	/** It follows the battle before it without a card, so the music goes on. */
	continues: boolean;
}

/** The end of a battle is told by a scene, which is to go up now. */
export interface CutsceneRequestedEvent extends GameEvent {
	scene: SceneKind;
}

/** A scene was played to its end, or skipped. It is still up; what follows it takes it down. */
export interface CutsceneFinishedEvent extends GameEvent {
	scenario: string;
	scene: SceneKind;
}

/** A song is to be played from now on, or the one playing to fade out when it is "". */
export interface MusicRequestedEvent extends GameEvent {
	song: MusicId | "";
	/** Seconds into the song it begins at, its beginning when left out. */
	from?: number;
}

/** A chapter was won and the run moved on. `next` is the chapter it moved to, or "" when it was the last. The roster and convoy are already recorded. */
export interface CampaignChapterClearedEvent extends GameEvent {
	chapter: string;
	next: string;
}

/** The last chapter was won; the game goes back to the title screen. */
export type CampaignFinishedEvent = GameEvent;

/** The store took a write of the run. Lands a frame or more after the chapter it recorded began. */
export interface CampaignSavedEvent extends GameEvent {
	slot: number;
}

/** The preparations screen went up over a freshly set-up battle; the opening turn is held until `prepare:finished`. */
export interface PrepareOpenedEvent extends GameEvent {
	scenario: string;
}

/** The player pressed confirm on the map while preparing - the cursor's tile. What it means depends on the mode. */
export interface PrepareConfirmedEvent extends GameEvent {
	column: number;
	row: number;
}

/** The player pressed cancel on the map while preparing. */
export type PrepareCancelledEvent = GameEvent;

/** A benched unit was put on the map, on a deploy tile. */
export interface PrepareDeployedEvent extends GameEvent {
	unitId: string;
	column: number;
	row: number;
}

/** A unit was taken off the map onto the bench; its sheet is on the roster. */
export interface PrepareBenchedEvent extends GameEvent {
	unitId: string;
}

/** A unit was put on another deploy tile - swapping with whoever stood there. */
export interface PrepareMovedEvent extends GameEvent {
	unitId: string;
	column: number;
	row: number;
}

/** An entry of one unit's pack was handed to another before the battle. */
export interface PrepareTradedEvent extends GameEvent {
	unitId: string;
	partnerId: string;
	itemId: string;
}

/** An entry of a unit's pack was sent to the convoy before the battle. */
export interface PrepareStoredEvent extends GameEvent {
	unitId: string;
	itemId: string;
}

/** An entry of the convoy was taken into a unit's pack before the battle. */
export interface PrepareTakenEvent extends GameEvent {
	unitId: string;
	itemId: string;
}

/** The packs opened against the convoy or another unit were closed; the army list is back. */
export interface PrepareExchangeClosedEvent extends GameEvent {
	unitId: string;
}

/** The player chose "Begin": the screen is down and the held `turn:changed` is on its way. */
export type PrepareFinishedEvent = GameEvent;

declare module "@/core/events/GameEvents" {
	interface GameEvents {
		"map:tileConfirmed": TileConfirmedEvent;
		"map:cancelled": TileCancelledEvent;
		"map:ready": MapReadyEvent;
		"map:closed": MapClosedEvent;
		"map:changed": MapChangedEvent;
		"map:threatToggled": MapThreatToggledEvent;
		"map:infoRequested": MapInfoRequestedEvent;
		"ui:menuConfirmed": MenuConfirmedEvent;
		"ui:menuCancelled": MenuCancelledEvent;
		"ui:dialogClosed": DialogClosedEvent;
		"ui:popupClosed": PopupClosedEvent;
		"ui:refused": RefusedEvent;
		"sound:requested": SoundRequestedEvent;
		"unit:selected": UnitSelectedEvent;
		"unit:moved": UnitMovedEvent;
		"unit:deselected": UnitDeselectedEvent;
		"unit:returned": UnitReturnedEvent;
		"unit:acted": UnitActedEvent;
		"unit:equipped": UnitEquippedEvent;
		"unit:unequipped": UnitUnequippedEvent;
		"unit:droppedItem": UnitDroppedItemEvent;
		"unit:usedItem": UnitUsedItemEvent;
		"unit:died": UnitDiedEvent;
		"combat:requested": CombatRequestedEvent;
		"combat:confirmed": CombatConfirmedEvent;
		"combat:cancelled": CombatCancelledEvent;
		"combat:fought": CombatFoughtEvent;
		"combat:resolved": CombatResolvedEvent;
		"chain:requested": ChainRequestedEvent;
		"chain:cancelled": ChainCancelledEvent;
		"chain:started": ChainStartedEvent;
		"chain:finished": ChainFinishedEvent;
		"experience:gained": ExperienceGainedEvent;
		"experience:shown": ExperienceShownEvent;
		"staff:requested": StaffRequestedEvent;
		"staff:confirmed": StaffConfirmedEvent;
		"staff:raised": StaffRaisedEvent;
		"staff:landed": StaffLandedEvent;
		"staff:cancelled": StaffCancelledEvent;
		"staff:resolved": StaffResolvedEvent;
		"door:requested": DoorRequestedEvent;
		"door:opened": DoorOpenedEvent;
		"chest:requested": ChestRequestedEvent;
		"chest:opened": ChestOpenedEvent;
		"lock:cancelled": LockCancelledEvent;
		"trade:requested": TradeRequestedEvent;
		"trade:swapped": TradeSwappedEvent;
		"trade:closed": TradeClosedEvent;
		"talk:requested": TalkRequestedEvent;
		"talk:confirmed": TalkConfirmedEvent;
		"talk:cancelled": TalkCancelledEvent;
		"talk:finished": TalkFinishedEvent;
		"positional:requested": PositionalRequestedEvent;
		"positional:confirmed": PositionalConfirmedEvent;
		"positional:cancelled": PositionalCancelledEvent;
		"positional:resolved": PositionalResolvedEvent;
		"threat:shown": ThreatShownEvent;
		"threat:cleared": ThreatClearedEvent;
		"convoy:requested": ConvoyRequestedEvent;
		"convoy:delivered": ConvoyDeliveredEvent;
		"visit:requested": VisitRequestedEvent;
		"visit:cancelled": VisitCancelledEvent;
		"visit:finished": VisitFinishedEvent;
		"options:requested": OptionsRequestedEvent;
		"options:closed": OptionsClosedEvent;
		"roster:requested": RosterRequestedEvent;
		"roster:closed": RosterClosedEvent;
		"roster:confirmed": RosterConfirmedEvent;
		"status:requested": StatusRequestedEvent;
		"status:opened": StatusOpenedEvent;
		"status:closed": StatusClosedEvent;
		"turn:end": TurnEndEvent;
		"turn:changed": TurnChangedEvent;
		"seize:requested": SeizeRequestedEvent;
		"objective:decided": ObjectiveDecidedEvent;
		"objective:acknowledged": ObjectiveAcknowledgedEvent;
		"objective:requested": ObjectiveRequestedEvent;
		"objective:closed": ObjectiveClosedEvent;
		"start:opened": StartOpenedEvent;
		"loading:failed": LoadingFailedEvent;
		"loading:retried": LoadingRetriedEvent;
		"loading:finished": LoadingFinishedEvent;
		"title:opened": TitleOpenedEvent;
		"suspend:requested": SuspendRequestedEvent;
		"suspend:confirmed": SuspendConfirmedEvent;
		"suspend:cancelled": SuspendCancelledEvent;
		"suspend:saved": SuspendSavedEvent;
		"campaign:slotRead": CampaignSlotReadEvent;
		"campaign:slotChosen": CampaignSlotChosenEvent;
		"campaign:slotsClosed": CampaignSlotsClosedEvent;
		"campaign:chapterStarted": CampaignChapterStartedEvent;
		"campaign:chapterCleared": CampaignChapterClearedEvent;
		"campaign:finished": CampaignFinishedEvent;
		"campaign:saved": CampaignSavedEvent;
		"cutscene:requested": CutsceneRequestedEvent;
		"cutscene:finished": CutsceneFinishedEvent;
		"music:requested": MusicRequestedEvent;
		"prepare:opened": PrepareOpenedEvent;
		"prepare:confirmed": PrepareConfirmedEvent;
		"prepare:cancelled": PrepareCancelledEvent;
		"prepare:deployed": PrepareDeployedEvent;
		"prepare:benched": PrepareBenchedEvent;
		"prepare:moved": PrepareMovedEvent;
		"prepare:traded": PrepareTradedEvent;
		"prepare:stored": PrepareStoredEvent;
		"prepare:taken": PrepareTakenEvent;
		"prepare:exchangeClosed": PrepareExchangeClosedEvent;
		"prepare:finished": PrepareFinishedEvent;
	}
}
