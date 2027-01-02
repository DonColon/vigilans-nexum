import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { Entity } from "@/core/ecs/Entity";
import { I18nService } from "@/core/i18n/I18n";
import { GameCoreService } from "@/core/service/GameCoreService";
import { DialogClosedEvent, TalkRequestedEvent } from "@/game.events";
import { TalkComponent } from "@/game/talk/components/TalkComponent";
import { Conversation, ConversationsDocument, conversationBetween, parseConversations } from "@/game/talk/content/Conversations";
import { conversationDialog } from "@/game/talk/view/TalkDialog";
import { TalkState } from "@/game/talk/states/TalkState";
import { availableTalks } from "@/game/talk/rules/Talks";
import { DialogState } from "@/game/ui/states/DialogState";
import { UnitComponent, UnitData } from "@/game/units/components/UnitComponent";
import { unitsInWorld, unitById, tileOf } from "@/game/units/rules/UnitLookup";
import { scenarioAsset } from "@/game/map/content/Scenario";

/** Asset id of the conversation sheet a scenario is scripted with. */
const conversationsAsset = (scenario: string) => scenarioAsset("conversations", scenario);

/**
 * Fire Emblem's "Talk": two units the scenario has written a conversation for
 * can speak when they stand next to each other.
 *
 *  - On `map:ready` the scenario's conversation sheet is read out of the asset
 *    bundle onto a [[TalkComponent]], which also tracks which ones have already
 *    happened. The [[MovementFeature]] asks the talk rules whether there is
 *    anyone to talk to, and only then offers the command.
 *  - `talk:requested` opens [[TalkState]]: the map cursor moves onto the unit
 *    that would be spoken to and any direction steps between the others in
 *    reach, the way the trade screen picks its partner. `talk:confirmed` settles
 *    it and the conversation plays.
 *  - The conversation runs in the ordinary textbox - one page per page, the name
 *    above the box changing as the two go back and forth, and the box itself
 *    holding the top of the screen for whoever opened it and the bottom for
 *    whoever answers, the way Radiant Dawn stages a two-hander.
 *  - The pair is struck off when the box closes, so a talk happens once. Talking
 *    is free: `talk:finished` puts the unit's command menu back and it still has
 *    its turn.
 *
 * Who may talk to whom is content, not code - see
 * `src/assets/data/conversations`.
 */
export class TalkFlowSystem extends ReactiveSystem {
	@GameCoreService(AssetStorage)
	private assets!: AssetStorage;

	@GameCoreService(I18nService)
	private i18n!: I18nService;

	private talk: Entity | null = null;

	/** The conversation on screen right now, so its pair can be struck off when the box closes. */
	private playing: { conversationId: string; unitId: string; partnerId: string } | null = null;

	public initialize(): this {
		this.subscribe("map:ready", (event) => this.open(event.scenario));
		this.subscribe("map:closed", () => this.close());
		this.subscribe("talk:requested", (event) => this.onRequested(event));
		this.subscribe("talk:confirmed", (event) => this.play(event.unitId, event.partnerId));
		this.subscribe("ui:dialogClosed", (event) => this.onDialogClosed(event));

		return this;
	}

	public dispose(): void {
		this.close();
		super.dispose();
	}

	private open(scenario: string): void {
		this.close();

		this.talk = this.world.createEntity();
		this.talk.addComponent(TalkComponent, { conversations: this.conversations(scenario), talked: [] });
	}

	private close(): void {
		this.playing = null;

		if (this.talk) {
			this.world.unregisterEntity(this.talk);
			this.talk = null;
		}
	}

	/** The scenario's conversation sheet, or none at all when it is not in the bundle. */
	private conversations(scenario: string): Conversation[] {
		try {
			return parseConversations(this.assets.getJson<ConversationsDocument>(conversationsAsset(scenario)));
		} catch (error) {
			console.error(`Conversation sheet "${conversationsAsset(scenario)}" could not be read:`, error);
			return [];
		}
	}

	/**
	 * "Talk" was chosen: open the choice, with the map cursor on the first unit
	 * in reach. The player points at whoever they mean and `talk:confirmed` comes
	 * back here to play it - the same step the trade screen opens with, including
	 * when there is only one to point at, so the command always shows who it is
	 * about to act on before it acts.
	 */
	private onRequested(event: TalkRequestedEvent): void {
		if (this.talk === null) {
			return;
		}

		const units = unitsInWorld(this.world);
		const unit = unitById(units, event.unitId);

		if (unit === null) {
			return;
		}

		const available = availableTalks(this.talk.getComponent(TalkComponent).read(), units, unit);

		if (available.length === 0) {
			return;
		}

		const partnerIds = available.map((entry) => entry.partner.getComponent(UnitComponent).read().id);
		const requestedIndex = partnerIds.indexOf(event.partnerId);
		const tile = tileOf(unit);

		this.stateManager.getState(TalkState).request({
			unitId: event.unitId,
			partnerIds,
			partnerIndex: requestedIndex >= 0 ? requestedIndex : 0,
			restoreColumn: tile.column,
			restoreRow: tile.row
		});
		this.stateManager.push(TalkState);
	}

	/** Opens the textbox on the conversation these two have, if they still have one. */
	private play(unitId: string, partnerId: string): void {
		if (this.talk === null) {
			return;
		}

		const component = this.talk.getComponent(TalkComponent);
		const conversation = conversationBetween(TalkComponent.remaining(component.read()), unitId, partnerId);

		if (conversation === null) {
			return;
		}

		this.playing = { conversationId: conversation.id, unitId, partnerId };

		this.stateManager.getState(DialogState).request(conversationDialog(conversation, this.i18n.getLocale(), this.i18n.getFallbackLocale(), (unitId) => this.unitOf(unitId)));
		this.stateManager.push(DialogState);
	}

	/**
	 * The textbox closed. Strike the pair off - a talk happens once - and say so,
	 * which is what puts the unit's command menu back.
	 */
	private onDialogClosed(event: DialogClosedEvent): void {
		const playing = this.playing;

		if (playing === null || this.talk === null || event.dialog !== `talk-${playing.conversationId}`) {
			return;
		}

		this.playing = null;

		const component = this.talk.getComponent(TalkComponent);
		const data = component.read();

		component.update({ ...data, talked: [...data.talked, playing.conversationId] });

		this.events.dispatch("talk:finished", { unitId: playing.unitId, partnerId: playing.partnerId, conversationId: playing.conversationId });
	}

	/** A unit's sheet, for the name and the face in the textbox. */
	private unitOf(unitId: string): UnitData | null {
		const unit = unitById(unitsInWorld(this.world), unitId);

		return unit === null ? null : unit.getComponent(UnitComponent).read();
	}
}
