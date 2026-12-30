import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";

export interface StaffCastData extends JsonSchema {
	/** The unit raising the staff. */
	unitId: string;
	/** The ally it is raised over. */
	targetId: string;
	staffId: string;
	/** Milliseconds since the staff went up. */
	elapsed: number;
}

/**
 * The cast that is on show - one at a time, on its own entity, created by
 * [[StaffCastState]]. `StaffCastSystem` advances `elapsed` and reports
 * `staff:landed` at its end.
 */
export class StaffCastComponent extends Component<StaffCastData> {
	public static readonly type = "staffCast";
}
