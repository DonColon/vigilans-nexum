import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";

export interface LoadingData extends JsonSchema {
	/** The asset bundle on its way - see `content/Bundles.ts`. */
	bundle: string;
	/** How much of it is there, 0 to 100. */
	progress: number;
	/** It could not be fetched; the player is asked to try again. */
	failed: boolean;
}

/**
 * What the game is still fetching behind the screens. There is one while
 * bundles are missing and none once everything is there, so a world without it
 * is a game that is fully loaded. Kept by [[LoadingFlowSystem]].
 */
export class LoadingComponent extends Component<LoadingData> {
	public static readonly type = "loading";

	public static begin(bundle: string): LoadingData {
		return { bundle, progress: 0, failed: false };
	}

	/** The progress in whole percent, as the screens write it. */
	public static percent(data: LoadingData): number {
		return Math.floor(data.progress);
	}
}
