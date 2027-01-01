import { clamp01 } from "@/core/math/utils/Clamp";

/** How long a staff is raised before it takes effect - as long as `staff/cast` takes to swell. */
export const STAFF_CAST_MS = 650;

/** How far the healer rises on its toes, in tiles. */
const RISE_TILES = 0.12;

export interface StaffCastFrame {
	/** Fractional tile offset added to the healer's position. */
	offsetRow: number;
	/** 0-1 through gathering, the ring that closes in on the healer. */
	charge: number;
	done: boolean;
}

/** The healer `elapsed` milliseconds into the cast: it rises, slower and slower, while the ring closes in. */
export function staffCastFrame(elapsed: number): StaffCastFrame {
	const charge = clamp01(elapsed / STAFF_CAST_MS);

	return { offsetRow: 0 - RISE_TILES * (1 - (1 - charge) ** 2), charge, done: elapsed >= STAFF_CAST_MS };
}
