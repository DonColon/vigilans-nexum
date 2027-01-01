import { GameFeature, GameFeatureConfig } from "@/core/GameFeature";
import { MusicFlowSystem } from "@/game/sound/systems/MusicFlowSystem";
import { SoundCueSystem } from "@/game/sound/systems/SoundCueSystem";
import { SoundFlowSystem } from "@/game/sound/systems/SoundFlowSystem";
import { SoundPlayerSystem } from "@/game/sound/systems/SoundPlayerSystem";

/**
 * The sound effects and the music of the game, all in one place: no other feature knows what
 * it sounds like. [[SoundFlowSystem]] answers the events, [[SoundCueSystem]]
 * the moments between them, and both ask for a sound with `sound:requested`,
 * which any feature may use too. [[SoundPlayerSystem]] plays it.
 * [[MusicFlowSystem]] says which song is heard when.
 *
 * The files come from tools/sound-generator; `content/Sounds.ts` and
 * `content/Music.ts` list the ones in use, and the manifest loads exactly those. How loud they are is the
 * "sound" channel's, which the options screen sets.
 *
 * @see wiki/design/Sound-Effects.md
 */
export class SoundFeature extends GameFeature {
	constructor(config: GameFeatureConfig = {}) {
		super({
			systems: [
				{ system: SoundFlowSystem },
				{ system: MusicFlowSystem },
				// After the clocks (8), the screens (10) and the path preview (12), to
				// hear what this frame did.
				{ system: SoundCueSystem, priority: 13 },
				{ system: SoundPlayerSystem, priority: 14 }
			],
			...config
		});
	}
}
