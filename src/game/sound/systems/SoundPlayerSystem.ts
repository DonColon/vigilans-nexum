import { AudioDevice } from "@/core/audio/AudioDevice";
import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { EventBus } from "@/core/events/EventBus";
import { UnsubscribeFunction } from "@/core/events/GameEvents";
import { GameCoreService } from "@/core/service/GameCoreService";
import { DUCKING_SOUNDS, soundAsset, soundFiles, SoundId } from "@/game/sound/content/Sounds";
import { audibleSounds } from "@/game/sound/rules/SoundMix";

/**
 * Plays what `sound:requested` asks for. The requests of a frame are settled
 * together (`audibleSounds`), so a press that closes one menu and opens the
 * next is answered once, and the takes of a sound are played in turn. The
 * calls of the phases have the music turned down while they are heard.
 */
export class SoundPlayerSystem extends UpdateSystem {
	@GameCoreService(AudioDevice)
	private audio!: AudioDevice;

	@GameCoreService(EventBus)
	private events!: EventBus;

	private requested: SoundId[] = [];
	private now = 0;
	private startedAt = new Map<SoundId, number>();
	private takes = new Map<SoundId, number>();
	private unsubscribe: UnsubscribeFunction = () => {};

	public initialize(): this {
		this.unsubscribe = this.events.subscribe("sound:requested", (event) => this.requested.push(event.sound));

		return this;
	}

	public dispose(): void {
		this.unsubscribe();
		super.dispose();
	}

	public execute(elapsed: number): void {
		this.now += elapsed;

		for (const sound of audibleSounds(this.requested, (sound) => this.now - (this.startedAt.get(sound) ?? -Infinity))) {
			this.play(sound);
		}

		this.requested = [];
	}

	private play(sound: SoundId): void {
		const files = soundFiles(sound);
		const take = this.takes.get(sound) ?? 0;

		this.takes.set(sound, (take + 1) % files.length);
		this.startedAt.set(sound, this.now);

		if (DUCKING_SOUNDS.includes(sound)) {
			this.audio.playVoice(soundAsset(files[take]));
		} else {
			this.audio.playSound(soundAsset(files[take]));
		}
	}
}
