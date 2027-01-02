import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";

export interface CurtainData extends JsonSchema {
	/** How black the screen is, 0 to 1. */
	dark: number;
	/** Milliseconds it stays down yet: another scene may be about to take it over. */
	hold: number;
}

/**
 * The curtain a scene left down when it was taken away. It rises over whatever
 * comes next, or the next scene takes it over as it is.
 */
export class CurtainComponent extends Component<CurtainData> {
	public static readonly type = "curtain";
}
