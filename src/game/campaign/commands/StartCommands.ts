import { Entity } from "@/core/ecs/Entity";
import { GameCommand, GameCommandConstructor } from "@/core/input/commands/GameCommand";
import { StartComponent } from "@/game/campaign/components/StartComponent";
import { startBinding } from "@/game/input/Controls";

/** What a start screen command is handed each tick. */
export interface StartCommandContext {
	/** Entity carrying the start screen. */
	start: Entity;
}

/** Input the player can trigger on the start screen. Listed by [[StartState]], run by CampaignSystem. */
export abstract class StartCommand extends GameCommand<StartCommandContext> {}

/** A click or a tap on the game, or confirm. Only marked here; whether the title is ready for it is CampaignSystem's to say. */
export class PressStartCommand extends StartCommand {
	constructor() {
		super(startBinding());
	}

	protected action(_elapsed: number, _frame: number, { start }: StartCommandContext): void {
		const component = start.getComponent(StartComponent);
		component.update({ ...component.read(), pressed: true });
	}
}

/** The start screen's commands as one list, so the state allowing them and the feature registering them stay in step. */
export const startCommands: GameCommandConstructor[] = [PressStartCommand];
