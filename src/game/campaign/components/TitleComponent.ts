import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";

export interface TitleData extends JsonSchema {
	/** Milliseconds the picture has been up; `CampaignSystem` advances it once there is one, and everything on it moves by it. */
	elapsed: number;
	/** Which stage of the title picture is shown, or 0 while the store has not said how far the player's run is. */
	stage: number;
	/** Whether a save was found for the slot - the "Continue" row is offered only then. */
	hasSave: boolean;
	/** The title menu is up, or the slot list it leads to - not before the store has answered, and not behind the options screen. */
	menuOpened: boolean;
}

/**
 * The title screen: what is on screen while [[TitleState]] is on the stack.
 * One at a time, created by the state; the menu over it is the UI feature's,
 * pushed by [[CampaignFlowSystem]] once the store has said whether there is a
 * run to continue.
 */
export class TitleComponent extends Component<TitleData> {
	public static readonly type = "title";

	/** A fresh title screen, the store not yet asked. */
	public static open(): TitleData {
		return { elapsed: 0, stage: 0, hasSave: false, menuOpened: false };
	}

	public static advanced(data: TitleData, elapsed: number): TitleData {
		return data.stage === 0 ? data : { ...data, elapsed: data.elapsed + elapsed };
	}

	/** The picture goes up, from its first moment. */
	public static showing(data: TitleData, stage: number): TitleData {
		return { ...data, stage, elapsed: 0 };
	}
}
