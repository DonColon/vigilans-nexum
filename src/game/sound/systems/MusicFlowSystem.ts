import { AssetStorage } from "@/core/assets/AssetStorage";
import { AudioDevice } from "@/core/audio/AudioDevice";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { GameCoreService } from "@/core/service/GameCoreService";
import { MUSIC_LIST_ASSET, musicAsset, MusicId, musicLoop } from "@/game/sound/content/Music";

/** Seconds the title's song takes to fade once a chapter begins. */
const FADE_OUT_SECONDS = 2.5;

/**
 * Which song is heard when: the title screen's from the moment it opens until
 * a chapter begins. The menus over the title leave it playing. Browsers hold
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

		return this;
	}

	private play(id: MusicId): void {
		this.audio.playMusic(musicAsset(id), musicLoop(this.assets.getJson(MUSIC_LIST_ASSET), id));
	}
}
