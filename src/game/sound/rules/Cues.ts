import type { BattleAnimationStep } from "@/game/combat/components/BattleAnimationComponent";
import { SoundId } from "@/game/sound/content/Sounds";
import type { UnitData } from "@/game/units/components/UnitComponent";
import { WeaponType } from "@/game/units/content/UnitCatalog";

/** A sound at a moment of an animation, in milliseconds from its start. */
export interface Cue {
	at: number;
	sound: SoundId;
}

/** The moments of a swing, in milliseconds from the start of the fight: when it begins, is wound up for, is let go and connects. */
export interface StrikeTime {
	start: number;
	charge: number | null;
	draw: number | null;
	release: number;
	contact: number;
}

/** Milliseconds from the start of a sound to its loudest moment, where that is late enough to matter - `peak` in `sounds.json`. */
const LEAD_MS: Partial<Record<SoundId, number>> = {
	[SoundId.HIT]: 60,
	[SoundId.MISS]: 100
};

/** The swing of each weapon type. One that is missing has no sound of its own yet and is only heard landing. */
const SWINGS: Partial<Record<WeaponType, SoundId>> = {
	[WeaponType.SWORD]: SoundId.SWORD,
	[WeaponType.BOW]: SoundId.BOW
};

/** Classes whose steps clink. */
const ARMORED_CLASSES = new Set(["armored-knight", "armored-general"]);

/** Points of experience from one harp note to the next. */
const POINTS_PER_TICK = 5;

/** The cues that fall after `from`, up to and including `to`. */
export function soundsBetween(cues: readonly Cue[], from: number, to: number): SoundId[] {
	return cues.filter(({ at }) => at > from && at <= to).map(({ sound }) => sound);
}

function impact(step: BattleAnimationStep): SoundId {
	if (!step.connected) {
		return SoundId.MISS;
	}

	if (step.damage <= 0) {
		return SoundId.NO_DAMAGE;
	}

	return step.critical ? SoundId.CRITICAL : SoundId.HIT;
}

/** The sounds of a fight: every swing by its weapon and what leads up to it, then what came of it, loudest as it connects, and the HP running out. */
export function strikeCues(steps: readonly BattleAnimationStep[], times: readonly StrikeTime[]): Cue[] {
	return steps.flatMap((step, index) => {
		const { start, charge, draw, release, contact } = times[index];
		const swing = step.weapon === null ? undefined : SWINGS[step.weapon];
		const landed = impact(step);
		const cues: Cue[] = [];

		if (charge !== null) {
			cues.push({ at: charge, sound: SoundId.CRITICAL_CUE });
		}

		if (draw !== null) {
			cues.push({ at: draw, sound: SoundId.BOW_DRAW });
		}

		if (swing !== undefined) {
			cues.push({ at: release, sound: swing });
		}

		cues.push({ at: Math.max(start, contact - (LEAD_MS[landed] ?? 0)), sound: landed });

		if (step.damage > 0) {
			cues.push({ at: contact, sound: SoundId.HP_DRAIN });
		}

		return cues;
	});
}

/**
 * When the shield of `targetRole` gives way: at the first strike that lands on
 * it, or, for the one that breaks it, at the first strike at all - the chain's
 * opening blow breaks it whether it lands or not.
 */
export function shieldCue(steps: readonly BattleAnimationStep[], times: readonly StrikeTime[], targetRole: BattleAnimationStep["role"], broken: boolean): Cue {
	const index = steps.findIndex((step) => step.role !== targetRole && (broken || step.connected));

	return { at: times[index]?.contact ?? 0, sound: broken ? SoundId.SHIELD_BREAK : SoundId.SHIELD_CRACK };
}

/** One footfall per tile of a walk. */
export function stepCues(tiles: number, stepMs: number, className: UnitData["className"]): Cue[] {
	const sound = ARMORED_CLASSES.has(className) ? SoundId.STEP_ARMOR : SoundId.STEP;

	return Array.from({ length: Math.max(0, tiles - 1) }, (_, index) => ({ at: index * stepMs, sound }));
}

/** The harp notes of an experience bar that fills by `gained` points. */
export function experienceCues(gained: number, pointMs: number): Cue[] {
	return Array.from({ length: Math.ceil(gained / POINTS_PER_TICK) }, (_, index) => ({ at: index * POINTS_PER_TICK * pointMs, sound: SoundId.EXPERIENCE_TICK }));
}
