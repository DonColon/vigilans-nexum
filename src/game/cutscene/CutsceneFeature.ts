import { GameFeature, GameFeatureConfig } from "@/core/GameFeature";
import { cutsceneCommands } from "@/game/cutscene/commands/CutsceneCommands";
import { CurtainComponent } from "@/game/cutscene/components/CurtainComponent";
import { CutsceneComponent } from "@/game/cutscene/components/CutsceneComponent";
import { CutsceneState } from "@/game/cutscene/states/CutsceneState";
import { CutsceneCueSystem } from "@/game/cutscene/systems/CutsceneCueSystem";
import { CutsceneFlowSystem } from "@/game/cutscene/systems/CutsceneFlowSystem";
import { CutsceneRenderSystem } from "@/game/cutscene/systems/CutsceneRenderSystem";
import { CutsceneSystem } from "@/game/cutscene/systems/CutsceneSystem";

/**
 * The scenes that tell the story between and around the battles, played on
 * the map by figures of their own: nothing in them touches the battle's units
 * or the run. What is played is content (`src/assets/data/cutscenes`).
 *
 * The feature is the wiring: [[CutsceneFlowSystem]] and [[CutsceneCueSystem]]
 * know when a scene is due and what follows it, [[CutsceneSystem]] plays it,
 * [[CutsceneRenderSystem]] draws it.
 *
 * @see wiki/design/mechanics/Cutscenes.md
 */
export class CutsceneFeature extends GameFeature {
	constructor(config: GameFeatureConfig = {}) {
		super({
			components: [CutsceneComponent, CurtainComponent],
			states: [CutsceneState],
			commands: [...cutsceneCommands],
			systems: [
				// Event-driven: when a scene is due, and what follows it.
				{ system: CutsceneFlowSystem },
				// Ahead of ObjectiveSystem (6), whose banner some scenes stand in for.
				{ system: CutsceneCueSystem, priority: 5 },
				// With the screens, after DialogSystem, so a closed textbox leads straight on.
				{ system: CutsceneSystem, priority: 10 },
				// On the "ui" layer above UIRenderSystem (50), and by then also over the
				// finished map and the cleared gameplay layer.
				{ system: CutsceneRenderSystem, priority: 51 }
			],
			...config
		});
	}
}
