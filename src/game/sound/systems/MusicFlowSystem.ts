import { AssetStorage } from "@/core/assets/AssetStorage";
import { AudioDevice } from "@/core/audio/AudioDevice";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { GameCoreService } from "@/core/service/GameCoreService";
import { SceneKind } from "@/game/cutscene/content/Cutscenes";
import { isStaged } from "@/game/map/rules/ActiveMap";
import { BATTLE_SONG, MUSIC_LIST_ASSET, musicAsset, MusicId, musicLoop } from "@/game/sound/content/Music";

/** Seconds a song takes to fade once a chapter begins or the campaign is over. */
const FADE_OUT_SECONDS = 2.5;

/**
 * Which song is heard when: the title screen's from the moment it opens until
 * a chapter begins, and the battle song from the moment a battle can be fought
 * until the next chapter begins or the campaign is over. That is when its map
 * stands, or when the scene before it is over; a scene asks for its own songs
 * (`music:requested`). The menus over the title
 * leave its song playing, and so does a battle that starts over. Browsers hold
 * sound back until the player touches something, and the song begins then.
 */
export class MusicFlowSystem extends ReactiveSystem {
	@GameCoreService(AudioDevice)
	private audio!: AudioDevice;

	@GameCoreService(AssetStorage)
	private assets!: AssetStorage;

	/** The song that is on, or null. Asked for again it goes on instead of starting over: one scene takes it over from another. */
	private current: MusicId | null = null;

	public initialize(): this {
		this.subscribe("title:opened", () => this.play(MusicId.TITLE));
		this.subscribe("campaign:chapterStarted", ({ continues }) => continues || this.stop());
		this.subscribe("campaign:finished", () => this.stop());
		// Once the scene before the battle (-4) is up, if there is one.
		this.subscribe("map:ready", () => this.playBattle(), -5);
		this.subscribe("cutscene:finished", (event) => event.scene === SceneKind.OPENING && this.play(BATTLE_SONG));
		this.subscribe("music:requested", ({ song, from }) => (song === "" ? this.stop() : this.play(song, from)));

		return this;
	}

	private playBattle(): void {
		if (!isStaged(this.world)) {
			this.play(BATTLE_SONG);
		}
	}

	private stop(): void {
		this.current = null;
		this.audio.stopMusic(FADE_OUT_SECONDS);
	}

	private play(id: MusicId, startAt?: number): void {
		if (this.current === id) {
			return;
		}

		this.current = id;
		this.audio.playMusic(musicAsset(id), { ...musicLoop(this.assets.getJson(MUSIC_LIST_ASSET), id), ...(startAt === undefined ? {} : { startAt }) });
	}
}
