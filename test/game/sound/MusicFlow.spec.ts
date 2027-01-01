import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { AudioDevice } from "@/core/audio/AudioDevice";
import { AudioMixer } from "@/core/audio/AudioMixer";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { battleSong, MUSIC_LIST_ASSET, musicAsset, MusicId, musicLoop } from "@/game/sound/content/Music";
import { MusicFlowSystem } from "@/game/sound/systems/MusicFlowSystem";
import { FakeAudioContext } from "../../core/audio/FakeAudioContext";

/** Which song is heard when: the title's own until a chapter begins, then the battle's. */
suite("Music Flow Test Suite", () => {
	const list = {
		songs: [
			{ id: MusicId.TITLE, title: "Title", loopStart: 18, loopEnd: 98 },
			{ id: MusicId.FRIENDLY_DUEL, title: "Duel", loopStart: 13, loopEnd: 120 },
			{ id: MusicId.MARKET_BRAWL, title: "Brawl", loopStart: 11, loopEnd: 102 },
			{ id: MusicId.BATTLE_MAP, title: "Battle", loopStart: 19, loopEnd: 121 }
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

		events.dispatch("campaign:chapterStarted", { chapter: "bellum-duel", number: 1 });
		events.processQueue();

		expect(stop).toHaveBeenCalledOnce();
		expect(stop.mock.calls[0][0]).toBeGreaterThan(0);
	});

	test.each([
		["bellum-duel", MusicId.FRIENDLY_DUEL, { loopStart: 13, loopEnd: 120 }],
		["bellum-brawl", MusicId.MARKET_BRAWL, { loopStart: 11, loopEnd: 102 }],
		["bellum-soldier", MusicId.BATTLE_MAP, { loopStart: 19, loopEnd: 121 }]
	])("the battle %s plays its song once the map stands", (scenario, song, loop) => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);

		mapReady(scenario);

		expect(play).toHaveBeenCalledExactlyOnceWith(musicAsset(song), loop);
	});

	test("a battle without a song stays silent", () => {
		const play = vi.spyOn(audio, "playMusic").mockReturnValue(null as never);

		mapReady("no-song");

		expect(battleSong("no-song")).toBeNull();
		expect(play).not.toHaveBeenCalled();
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
