import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { AudioDevice } from "@/core/audio/AudioDevice";
import { AudioMixer } from "@/core/audio/AudioMixer";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { SceneKind } from "@/game/cutscene/content/Cutscenes";
import { StageComponent } from "@/game/map/components/StageComponent";
import { MUSIC_LIST_ASSET, musicAsset, MusicId, musicLoop } from "@/game/sound/content/Music";
import { MusicFlowSystem } from "@/game/sound/systems/MusicFlowSystem";
import { FakeAudioContext } from "../../core/audio/FakeAudioContext";

/** Which song is heard when: the title's own until a chapter begins, then the battle's, or what a scene asks for. */
suite("Music Flow Test Suite", () => {
	const list = {
		songs: [
			{ id: MusicId.TITLE, title: "Title", loopStart: 18, loopEnd: 98 },
			{ id: MusicId.FRIENDLY_DUEL, title: "Duel", loopStart: 13, loopEnd: 120 },
			{ id: MusicId.MARKET_BRAWL, title: "Brawl", loopStart: 11, loopEnd: 102 },
			{ id: MusicId.BATTLE_MAP, title: "Battle", loopStart: 19, loopEnd: 121 },
			{ id: MusicId.BURNING_BELLUM, title: "Fire", loopStart: 12, loopEnd: 111 }
		]
	};
	const mapReady = (scenario: string) => {
		events.dispatch("map:ready", { mapId: "map", columns: 1, rows: 1, scenario });
		events.processQueue();
	};
	const events = ServiceRegistry.get<EventBus>(EventBus);
	new GameStateManager();
	const audio = new AudioDevice({ channels: ["sound", "music"] }, new AudioMixer(new FakeAudioContext().asContext()));
	let system: MusicFlowSystem;

	beforeEach(() => {
		vi.spyOn(ServiceRegistry.get<AssetStorage>(AssetStorage), "getJson").mockReturnValue(list as never);
		system = new MusicFlowSystem();
		system.initialize();
	});

	afterEach(() => {
		system.dispose();
		vi.restoreAllMocks();
	});

	test("the title screen plays its song, wrapping where the list says", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);

		events.dispatch("title:opened", {});
		events.processQueue();

		expect(play).toHaveBeenCalledExactlyOnceWith(musicAsset(MusicId.TITLE), { loopStart: 18, loopEnd: 98 });
	});

	test("a chapter that begins fades the music out", () => {
		const stop = vi.spyOn(audio, "stopMusic").mockReturnValue();

		events.dispatch("campaign:chapterStarted", { chapter: "bellum-duel", number: 1, resumed: false, continues: false });
		events.processQueue();

		expect(stop).toHaveBeenCalledOnce();
		expect(stop.mock.calls[0][0]).toBeGreaterThan(0);
	});

	test("a battle that follows without a card takes the song of the scene before it over, which does not start again", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);
		const stop = vi.spyOn(audio, "stopMusic").mockReturnValue();

		events.dispatch("music:requested", { song: MusicId.BURNING_BELLUM });
		events.dispatch("campaign:chapterStarted", { chapter: "bellum-soldier", number: 3, resumed: false, continues: true });
		events.dispatch("music:requested", { song: MusicId.BURNING_BELLUM });
		events.processQueue();

		expect(stop).not.toHaveBeenCalled();
		expect(play).toHaveBeenCalledOnce();
	});

	test("every battle plays the battle song once its map stands", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);

		mapReady("bellum-duel");

		expect(play).toHaveBeenCalledExactlyOnceWith(musicAsset(MusicId.BATTLE_MAP), { loopStart: 19, loopEnd: 121 });
	});

	test("a scene before the battle asks for its own song, and the battle song waits until it is over", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);
		const stop = vi.spyOn(audio, "stopMusic").mockReturnValue();
		const world = ServiceRegistry.get<World>(World);
		world.registerComponent(StageComponent);
		const stage = world.createEntity();
		stage.addComponent(StageComponent, { column: 0, row: 0, cut: false, shake: 0 });

		mapReady("bellum-duel");
		expect(play).not.toHaveBeenCalled();

		events.dispatch("music:requested", { song: MusicId.FRIENDLY_DUEL });
		events.processQueue();
		expect(play).toHaveBeenCalledExactlyOnceWith(musicAsset(MusicId.FRIENDLY_DUEL), { loopStart: 13, loopEnd: 120 });

		events.dispatch("music:requested", { song: "" });
		events.processQueue();
		expect(stop).toHaveBeenCalledOnce();

		events.dispatch("cutscene:finished", { scenario: "bellum-duel", scene: SceneKind.OPENING });
		events.processQueue();
		expect(play).toHaveBeenLastCalledWith(musicAsset(MusicId.BATTLE_MAP), { loopStart: 19, loopEnd: 121 });

		world.unregisterEntity(stage);
	});

	test("a battle fought again after a scene with a song of its own brings the battle song back", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);
		vi.spyOn(audio, "stopMusic").mockReturnValue();

		mapReady("bellum-duel");
		events.dispatch("music:requested", { song: "" });
		events.dispatch("music:requested", { song: MusicId.FRIENDLY_DUEL });
		mapReady("bellum-duel");

		expect(play.mock.calls.map(([asset]) => asset)).toStrictEqual([MusicId.BATTLE_MAP, MusicId.FRIENDLY_DUEL, MusicId.BATTLE_MAP].map(musicAsset));
	});

	test("a scene can have a song begin where it is loudest", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);

		events.dispatch("music:requested", { song: MusicId.FRIENDLY_DUEL, from: 42 });
		events.processQueue();

		expect(play).toHaveBeenCalledExactlyOnceWith(musicAsset(MusicId.FRIENDLY_DUEL), { loopStart: 13, loopEnd: 120, startAt: 42 });
	});

	test("the end of the campaign fades the last battle's song out before the title's begins", () => {
		const stop = vi.spyOn(audio, "stopMusic").mockReturnValue();
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);

		events.dispatch("campaign:finished", {});
		events.dispatch("title:opened", {});
		events.processQueue();

		expect(stop.mock.calls[0][0]).toBeGreaterThan(0);
		expect(stop.mock.invocationCallOrder[0]).toBeLessThan(play.mock.invocationCallOrder[0]);
	});

	test("a song the list does not have is an error", () => {
		expect(() => musicLoop({ songs: [] }, MusicId.TITLE)).toThrow(MusicId.TITLE);
		expect(() => musicLoop({ songs: [{ id: MusicId.TITLE, loopStart: 5, loopEnd: 5 }] }, MusicId.TITLE)).toThrow(MusicId.TITLE);
		expect(musicLoop(list, MusicId.TITLE)).toEqual({ loopStart: 18, loopEnd: 98 });
		expect(MUSIC_LIST_ASSET).toBe("music-list");
	});
});
