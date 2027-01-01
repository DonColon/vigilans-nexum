import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";

export interface StartData extends JsonSchema {
	/** Milliseconds the screen has been up; the stars twinkle by it. */
	clock: number;
	/** Milliseconds it has been asking for a press; the line and the light of the emblem breathe by it. */
	elapsed: number;
	/** The player pressed - written by the command, acted on by CampaignSystem. */
	pressed: boolean;
}

/** The start screen on display: what is up while [[StartState]] is on the stack. Created by the state and removed with it. */
export class StartComponent extends Component<StartData> {
	public static readonly type = "start";

	public static open(): StartData {
		return { clock: 0, elapsed: 0, pressed: false };
	}
}
