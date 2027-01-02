import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";

export interface StageData extends JsonSchema {
	/** The tile the view is centred on. */
	column: number;
	row: number;
	/** The view is to be there at once rather than glide; the camera clears it. */
	cut: boolean;
	/** Milliseconds the ground goes on trembling for; the camera counts them down. */
	shake: number;
}

/**
 * The map is a stage: something other than the battle is shown on it. While
 * an entity carries this the camera looks at its tile instead of following
 * the cursor, and what belongs to the battle - its units, the cursor, the
 * corner readouts, the shade around its field - is not drawn (`isStaged` in `rules/ActiveMap`).
 */
export class StageComponent extends Component<StageData> {
	public static readonly type = "stage";
}
