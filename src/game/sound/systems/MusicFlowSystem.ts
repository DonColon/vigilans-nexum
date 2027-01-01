import { AssetStorage } from "@/core/assets/AssetStorage";
import { AudioDevice } from "@/core/audio/AudioDevice";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { GameCoreService } from "@/core/service/GameCoreService";
import { battleSong, MUSIC_LIST_ASSET, musicAsset, MusicId, musicLoop } from "@/game/sound/content/Music";

/** Seconds a song takes to fade once a chapter begins or the campaign is over. */
const FADE_OUT_SECONDS = 2.5;

/**
 * Which song is heard when: the title screen's from the moment it opens until
 * a chapter begins, and a battle's own from the moment its map stands until
 * the next chapter begins or the campaign is over. The menus over the title
 * leave its song playing, and so does a battle that starts over. Browsers hold
 * sound back until the player touches something, and the song begins then.
 */
export class MusicFlowSystem extends ReactiveSystem {
	@GameCoreService(AudioDevice)
	private audio!: AudioDevice;

	@GameCoreService(AssetStorage)
	private assets!: AssetStorage;

	public initialize(): this {
		this.subscribe("title:opened", () => this.play(MusicId.TITLE));
		this.subscribe("campaign:chapterStarted", () => this.audio.stopMusic(FADE_OUT_SECONDS));
		this.subscribe("campaign:finished", () => this.audio.stopMusic(FADE_OUT_SECONDS));
		this.subscribe("map:ready", (event) => this.playBattle(event.scenario));

		return this;
	}

	private playBattle(scenario: string): void {
		const song = battleSong(scenario);

		if (song !== null) {
			this.play(song);
		}
	}

	private play(id: MusicId): void {
		this.audio.playMusic(musicAsset(id), musicLoop(this.assets.getJson(MUSIC_LIST_ASSET), id));
	}
}
