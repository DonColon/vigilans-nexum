import { Entity } from "@/core/ecs/Entity";
import { GameCommand, GameCommandConstructor } from "@/core/input/commands/GameCommand";
import { pressedOrHeld } from "@/core/input/commands/InputBindings";
import { CutsceneComponent } from "@/game/cutscene/components/CutsceneComponent";
import { CANCEL } from "@/game/input/Controls";

/** What a cutscene command is handed each tick. */
export interface CutsceneCommandContext {
	/** Entity carrying the scene. */
	scene: Entity;
}

/** Input the player has over a scene besides its textbox. Listed by CutsceneState, run by CutsceneSystem. */
export abstract class CutsceneCommand extends GameCommand<CutsceneCommandContext> {}

/** Counts how long skip is held; CutsceneSystem ends the scene once that is long enough, and forgets it when the button is let go. */
export class SkipCutsceneCommand extends CutsceneCommand {
	constructor() {
		super(pressedOrHeld(CANCEL), { delay: 0, rate: 0 });
	}

	protected action(elapsed: number, _frame: number, { scene }: CutsceneCommandContext): void {
		const component = scene.getComponent(CutsceneComponent);
		const data = component.read();

		component.update({ ...data, skipHeld: data.skipHeld + elapsed });
	}
}

/** The cutscene commands as one list, so the state allowing them and the feature registering them stay in step. */
export const cutsceneCommands: GameCommandConstructor[] = [SkipCutsceneCommand];
