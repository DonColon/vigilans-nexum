import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { CampaignComponent, UNSAVED_SLOT } from "@/game/campaign/components/CampaignComponent";
import { LoadingComponent } from "@/game/campaign/components/LoadingComponent";
import { CAMPAIGN_ASSET, CampaignChapter, chapterById, chapterNumber, parseCampaign } from "@/game/campaign/content/Campaigns";
import { TitleState } from "@/game/campaign/states/TitleState";
import { SceneKind } from "@/game/cutscene/content/Cutscenes";
import { mapAsset } from "@/game/map/content/Scenario";
import { MapState } from "@/game/map/states/MapState";
import { Outcome } from "@/game/objective/components/ObjectiveComponent";

/** Goes into the battle with no scene before it. */
const BATTLE = "battle";

/** Where to go: `?scene=<battle>/<opening | closing | takeover | defeat | battle>`, the opening when nothing follows the battle. Null for any other address. */
export function jumpTarget(search: string): { chapter: string; moment: string } | null {
	const [chapter, moment = SceneKind.OPENING] = (new URLSearchParams(search).get("scene") ?? "").split("/");

	return chapter !== "" && (moment === BATTLE || (Object.values(SceneKind) as string[]).includes(moment)) ? { chapter, moment } : null;
}

/**
 * Development only: an address that leads straight to a scene or a battle,
 * as often as the page is loaded. The start screen still asks for its one
 * press, without which a browser plays no music. The story goes on from there
 * as it always does, with a run that is kept nowhere, so no save is touched.
 */
export function jumpToScene(search: string): void {
	const target = jumpTarget(search);

	if (target === null) {
		return;
	}

	const events = ServiceRegistry.get<EventBus>(EventBus);
	const world = ServiceRegistry.get<World>(World);

	events.subscribeOnce("title:opened", () => {
		if (world.entityWith(LoadingComponent) === null) {
			go(target.chapter, target.moment);
		} else {
			events.subscribeOnce("loading:finished", () => go(target.chapter, target.moment));
		}
	});
}

function go(id: string, moment: string): void {
	const events = ServiceRegistry.get<EventBus>(EventBus);
	const world = ServiceRegistry.get<World>(World);
	const states = ServiceRegistry.get<GameStateManager>(GameStateManager);
	const campaign = parseCampaign(ServiceRegistry.get<AssetStorage>(AssetStorage).getJson(CAMPAIGN_ASSET));
	const chapter: CampaignChapter | null = chapterById(campaign, id);

	if (chapter === null) {
		console.error(`There is no battle "${id}" to jump to, only ${campaign.chapters.map((known) => known.id).join(", ")}`);
		return;
	}

	// The title's menu may be up already.
	while (states.peek() !== null && !(states.peek() instanceof TitleState)) {
		states.pop();
	}

	world.createEntity().addComponent(CampaignComponent, CampaignComponent.begin(UNSAVED_SLOT, id));

	if (moment !== SceneKind.OPENING && moment !== BATTLE) {
		// In place of the first turn and its banner.
		events.subscribeOnce(
			"turn:changed",
			(event) => {
				event.stopPropagation();

				if (moment === SceneKind.CLOSING) {
					events.dispatch("objective:acknowledged", { outcome: Outcome.VICTORY });
				} else {
					events.dispatch("cutscene:requested", { scene: moment as SceneKind });
				}
			},
			20
		);
	}

	events.dispatch("campaign:chapterStarted", { chapter: id, number: chapterNumber(campaign, id), resumed: moment !== SceneKind.OPENING, continues: false });
	states.getState(MapState).request({ scenario: id, map: mapAsset(chapter.map) });
	states.switch(MapState);
}
