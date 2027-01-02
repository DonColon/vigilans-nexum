import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { GameState } from "@/core/GameState";
import { GameStateManager } from "@/core/GameStateManager";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { CampaignChapterStartedEvent, CutsceneRequestedEvent, ObjectiveAcknowledgedEvent } from "@/game.events";
import { jumpTarget, jumpToScene } from "@/dev/SceneJump";
import { CampaignComponent, UNSAVED_SLOT } from "@/game/campaign/components/CampaignComponent";
import { LoadingComponent } from "@/game/campaign/components/LoadingComponent";
import { CAMPAIGN_ASSET } from "@/game/campaign/content/Campaigns";
import { MapRequest } from "@/game/map/states/MapState";
import campaign from "../../src/assets/data/campaign/campaign.json";

class BareState extends GameState {
	public onEnter(): void {}
	public onExit(): void {}
	public onPause(): void {}
	public onResume(): void {}
}

/** Stands in for the map: only what it was asked for counts here. */
class MapStub extends BareState {
	public static readonly type = "map";
	public asked: MapRequest | null = null;

	public request(request: MapRequest): void {
		this.asked = request;
	}
}

suite("Scene Jump Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const events = ServiceRegistry.get<EventBus>(EventBus);
	const states = new GameStateManager();
	world.registerComponent(CampaignComponent);
	world.registerComponent(LoadingComponent);
	states.registerState(MapStub);
	ServiceRegistry.get<AssetStorage>(AssetStorage).setJson(CAMPAIGN_ASSET, campaign);

	let started: CampaignChapterStartedEvent[] = [];
	let requested: CutsceneRequestedEvent[] = [];
	let acknowledged: ObjectiveAcknowledgedEvent[] = [];
	let turns = 0;
	let stop: (() => void)[] = [];

	const run = () => world.entityWith(CampaignComponent)?.getComponent(CampaignComponent).read();
	const map = () => states.getState("map") as MapStub;
	const open = (search: string) => {
		jumpToScene(search);
		events.dispatch("title:opened", {});
		events.processQueue();
		events.processQueue();
	};
	const openTurn = () => {
		events.dispatch("turn:changed", { number: 1, phase: "player" });
		events.processQueue();
		events.processQueue();
	};

	beforeEach(() => {
		started = [];
		requested = [];
		acknowledged = [];
		turns = 0;
		map().asked = null;
		stop = [
			events.subscribe("campaign:chapterStarted", (event) => void started.push(event)),
			events.subscribe("cutscene:requested", (event) => void requested.push(event)),
			events.subscribe("objective:acknowledged", (event) => void acknowledged.push(event)),
			events.subscribe("turn:changed", () => void turns++)
		];
	});

	afterEach(() => {
		stop.forEach((unsubscribe) => unsubscribe());

		for (const component of [CampaignComponent, LoadingComponent]) {
			const entity = world.entityWith(component as typeof CampaignComponent);

			if (entity !== null) {
				world.unregisterEntity(entity);
			}
		}

		while (states.peek() !== null) {
			states.pop();
		}

		vi.restoreAllMocks();
	});

	test.each([
		["", null],
		["?scene=", null],
		["?scene=bellum-duel/interlude", null],
		["?scene=bellum-duel", { chapter: "bellum-duel", moment: "opening" }],
		["?scene=bellum-brawl/closing", { chapter: "bellum-brawl", moment: "closing" }],
		["?scene=bellum-soldier/battle", { chapter: "bellum-soldier", moment: "battle" }]
	])("the address %j leads to %j", (search, target) => {
		expect(jumpTarget(search)).toStrictEqual(target);
	});

	test("An opening is played with the battle's map, by a run that is kept nowhere", () => {
		open("?scene=bellum-soldier");

		expect(started).toMatchObject([{ chapter: "bellum-soldier", resumed: false }]);
		expect(map().asked).toStrictEqual({ scenario: "bellum-soldier", map: "map-bellum-orphanage-war" });
		expect(run()).toMatchObject({ slot: UNSAVED_SLOT, chapter: "bellum-soldier" });

		openTurn();
		expect(turns).toBe(1);
	});

	test("A battle begins without its opening", () => {
		open("?scene=bellum-soldier/battle");
		openTurn();

		expect(started).toMatchObject([{ resumed: true }]);
		expect(turns).toBe(1);
	});

	test("A closing comes in place of the first turn, as after a victory", () => {
		open("?scene=bellum-brawl/closing");
		openTurn();

		expect(acknowledged).toMatchObject([{ outcome: "victory" }]);
		expect(turns).toBe(0);
	});

	test("The scenes in place of the banner are asked for", () => {
		open("?scene=bellum-duel/defeat");
		openTurn();

		expect(requested).toMatchObject([{ scene: "defeat" }]);
	});

	test("It waits until the battles are loaded", () => {
		const loading = world.createEntity().addComponent(LoadingComponent, LoadingComponent.begin("battle"));
		open("?scene=bellum-soldier");
		expect(started).toHaveLength(0);

		world.unregisterEntity(loading);
		events.dispatch("loading:finished", {});
		events.processQueue();
		events.processQueue();
		expect(started).toHaveLength(1);
	});

	test("Without an address, or with an unknown battle, the title stays", () => {
		const error = vi.spyOn(console, "error").mockImplementation(() => undefined);
		open("");
		expect(error).not.toHaveBeenCalled();
		open("?scene=nowhere");

		expect(error).toHaveBeenCalledOnce();
		expect(started).toHaveLength(0);
	});
});
