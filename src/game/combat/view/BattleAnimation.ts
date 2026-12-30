import { JsonSchema } from "@/core/ecs/JsonSchema";
import { clamp01 } from "@/core/math/utils/Clamp";
import { GridPositionData } from "@/game/map/components/GridPositionComponent";
import { ResolvedStrike } from "@/game/combat/rules/BattleForecast";
import { BattleAnimationStep } from "@/game/combat/components/BattleAnimationComponent";
import { ChargeKind } from "@/game/combat/components/CombatAnimationComponent";
import { POP_LIFETIME_MS, PopKind } from "@/game/units/components/UnitPopComponent";
import { WeaponType } from "@/game/units/content/UnitCatalog";

/**
 * The map-animation for a fight: each swing is a quick lunge toward the target,
 * a white flash and a short HP-bar drain on a hit, an expanding ring on a
 * critical, and a fade-out for a unit that falls. A bow is drawn first, and a
 * critical gathers itself and glints before it is struck. Pure timing math - the
 * `BattleAnimationSystem` reads it each frame and writes the token state, the
 * same way `walkPoint` drives the move animation.
 */

/** How long a bow is drawn before the arrow is loosed - as long as `weapon/bow-draw` creaks. */
export const BOW_DRAW_MS = 450;
/** How long a critical gathers before it is struck - as long as `combat/critical-cue` takes to its glint. */
export const CRIT_CHARGE_MS = 600;
/** How long that glint lingers on the striker. */
const GLINT_MS = 130;
/** Milliseconds a single swing's there-and-back lunge takes. */
const LUNGE_MS = 200;
/** How far into the lunge the hit connects. */
const CONTACT_MS = 90;
/** How long the white flash lingers after a hit. */
const FLASH_MS = 220;
/** How long the HP bar takes to drain to the new value. */
const HP_DRAIN_MS = 320;
/** Extra pause after a critical swing. */
const CRIT_HOLD_MS = 260;
/** Dead air between swings. */
const GAP_MS = 70;
/** How long a defeated unit takes to fade out. */
const DEATH_FADE_MS = 420;
/** A beat to hold on the final state before handing control back - long enough for the last damage number to land. */
const END_HOLD_MS = 420;

/** Peak lunge reach, in tiles. */
const LUNGE_TILES = 0.42;
/** How far a unit leans back while it winds up, in tiles. */
const WIND_UP_TILES = 0.14;
/** How far a struck unit is knocked back, in tiles. */
const RECOIL_TILES = 0.12;

/** One token's visual state for a single frame of the animation. */
export interface TokenAnimationState extends JsonSchema {
	/** Fractional tile offset added to the token position. */
	offsetColumn: number;
	offsetRow: number;
	/** 0-1 white flash over the token. */
	flash: number;
	/** 0-1 expanding critical-hit ring. */
	critFlash: number;
	/** 0-1 through gathering for a blow, 0 when there is none. */
	charge: number;
	/** What is being gathered for. Meaningless while `charge` is 0. */
	chargeKind: ChargeKind;
	/** HP the bar should show. */
	hp: number;
	/** 0-1 token opacity. */
	alpha: number;
	/** Floating combat text over this token - "" when none, else "Miss" or the damage number. */
	popText: string;
	/** What that text means, which is what it is coloured by. Meaningless while `popText` is empty. */
	popKind: PopKind;
	/** 0-1 through the floating text's lifetime - the renderer rises and fades it by this. */
	popAge: number;
}

export interface BattleAnimationFrame {
	attacker: TokenAnimationState;
	defender: TokenAnimationState;
	/** Every swing and the closing beat have played. */
	done: boolean;
}

/** The weapon each side fights with, null for none. */
export interface FightWeapons {
	attacker: WeaponType | null;
	defender: WeaponType | null;
}

/** Folds the resolved strikes into per-step HP snapshots for both units. */
export function battleAnimationSteps(startAttackerHp: number, startDefenderHp: number, strikes: readonly ResolvedStrike[], weapons: FightWeapons): BattleAnimationStep[] {
	let attackerHp = startAttackerHp;
	let defenderHp = startDefenderHp;

	return strikes.map((strike) => {
		if (strike.side === "attacker") {
			defenderHp = strike.targetHp;
		} else {
			attackerHp = strike.targetHp;
		}

		return { role: strike.side, weapon: weapons[strike.side], connected: strike.connected, critical: strike.critical, damage: strike.damage, attackerHp, defenderHp };
	});
}

/** The moments of a swing, in milliseconds from the start of the fight. */
export interface StrikeTime {
	/** It is the striker's turn: it winds up, if the swing asks for it. */
	start: number;
	/** A critical begins to gather, null for a plain blow. */
	charge: number | null;
	/** A bow begins to be drawn, null for any other weapon. */
	draw: number | null;
	/** The swing itself begins. */
	release: number;
	/** The swing connects. */
	contact: number;
}

function windUp(step: BattleAnimationStep): number {
	return Math.max(step.critical ? CRIT_CHARGE_MS : 0, step.weapon === WeaponType.BOW ? BOW_DRAW_MS : 0);
}

/** A swing lasts until the HP it took have run out of the bar, so that the next one never cuts them short. */
function stepDuration(step: BattleAnimationStep): number {
	const swing = LUNGE_MS + GAP_MS + (step.critical ? CRIT_HOLD_MS : 0);
	const drain = step.damage > 0 ? CONTACT_MS + HP_DRAIN_MS : 0;

	return windUp(step) + Math.max(swing, drain);
}

/** The moments of every swing - what the picture and the sounds of the fight are timed by. */
export function strikeTimes(steps: readonly BattleAnimationStep[]): StrikeTime[] {
	let start = 0;

	return steps.map((step) => {
		const release = start + windUp(step);
		const time = {
			start,
			charge: step.critical ? release - CRIT_CHARGE_MS : null,
			draw: step.weapon === WeaponType.BOW ? release - BOW_DRAW_MS : null,
			release,
			contact: release + CONTACT_MS
		};
		start += stepDuration(step);

		return time;
	});
}

/** Total run time of the animation, in milliseconds. */
export function battleAnimationDuration(steps: readonly BattleAnimationStep[]): number {
	return steps.reduce((total, step) => total + stepDuration(step), 0) + END_HOLD_MS;
}

function lerp(from: number, to: number, t: number): number {
	return from + (to - from) * t;
}

function idle(hp: number, alpha: number): TokenAnimationState {
	return { offsetColumn: 0, offsetRow: 0, flash: 0, critFlash: 0, charge: 0, chargeKind: ChargeKind.CRITICAL, hp, alpha, popText: "", popKind: PopKind.DAMAGE, popAge: 0 };
}

/** One token's floating "Miss" / damage number - the latest strike on it that is still within its lifetime. */
interface Pop {
	text: string;
	kind: PopKind;
	age: number;
}

const NO_POP: Pop = { text: "", kind: PopKind.DAMAGE, age: 0 };

/** Walks every step and returns the pop showing over each token at `elapsed`. */
function popsAt(steps: readonly BattleAnimationStep[], times: readonly StrikeTime[], elapsed: number): { attacker: Pop; defender: Pop } {
	let attacker = NO_POP;
	let defender = NO_POP;

	for (const [index, step] of steps.entries()) {
		const contactAt = times[index].contact;

		if (elapsed >= contactAt && elapsed < contactAt + POP_LIFETIME_MS) {
			const pop: Pop = {
				text: step.connected ? `${step.damage}` : "Miss",
				kind: step.connected ? PopKind.DAMAGE : PopKind.MISS,
				age: clamp01((elapsed - contactAt) / POP_LIFETIME_MS)
			};

			// The attacker's swing lands on the defender, and a counter lands on the attacker.
			if (step.role === "attacker") {
				defender = pop;
			} else {
				attacker = pop;
			}
		}
	}

	return { attacker, defender };
}

/**
 * The token state for both units at `elapsed` ms. `attackerTile` / `defenderTile`
 * fix the lunge direction; the units keep their own tile position, this only
 * adds the wobble on top.
 */
export function battleAnimationFrame(
	steps: readonly BattleAnimationStep[],
	startAttackerHp: number,
	startDefenderHp: number,
	attackerTile: GridPositionData,
	defenderTile: GridPositionData,
	elapsed: number
): BattleAnimationFrame {
	const dx = defenderTile.column - attackerTile.column;
	const dy = defenderTile.row - attackerTile.row;
	const length = Math.hypot(dx, dy) || 1;
	const toDefender = { column: dx / length, row: dy / length };

	let attackerHp = startAttackerHp;
	let defenderHp = startDefenderHp;
	let attackerDeathAt = Number.POSITIVE_INFINITY;
	let defenderDeathAt = Number.POSITIVE_INFINITY;

	const times = strikeTimes(steps);
	let active: { step: BattleAnimationStep; time: StrikeTime; beforeAttackerHp: number; beforeDefenderHp: number } | null = null;

	for (const [index, step] of steps.entries()) {
		const time = times[index];
		const end = time.start + stepDuration(step);
		const beforeAttackerHp = attackerHp;
		const beforeDefenderHp = defenderHp;

		if (step.attackerHp <= 0 && attackerDeathAt === Number.POSITIVE_INFINITY) {
			attackerDeathAt = time.contact;
		}

		if (step.defenderHp <= 0 && defenderDeathAt === Number.POSITIVE_INFINITY) {
			defenderDeathAt = time.contact;
		}

		if (elapsed >= end) {
			attackerHp = step.attackerHp;
			defenderHp = step.defenderHp;
			continue;
		}

		if (elapsed >= time.start) {
			active = { step, time, beforeAttackerHp, beforeDefenderHp };
		}

		break;
	}

	const attackerAlpha = elapsed >= attackerDeathAt ? clamp01(1 - (elapsed - attackerDeathAt) / DEATH_FADE_MS) : 1;
	const defenderAlpha = elapsed >= defenderDeathAt ? clamp01(1 - (elapsed - defenderDeathAt) / DEATH_FADE_MS) : 1;

	const pops = popsAt(steps, times, elapsed);

	if (active === null) {
		return stampPops(
			{
				attacker: idle(attackerHp, attackerAlpha),
				defender: idle(defenderHp, defenderAlpha),
				done: elapsed >= battleAnimationDuration(steps)
			},
			pops
		);
	}

	const { step, time } = active;
	// Negative while the striker still winds up.
	const swingElapsed = elapsed - time.release;
	const contactElapsed = elapsed - time.contact;

	const lunge = LUNGE_TILES * Math.sin(clamp01(swingElapsed / LUNGE_MS) * Math.PI) - leanBack(time, elapsed);
	const charge = step.critical && swingElapsed < 0 ? clamp01(1 + swingElapsed / CRIT_CHARGE_MS) : 0;
	const glint = step.critical && swingElapsed >= 0 ? clamp01(1 - swingElapsed / GLINT_MS) : 0;
	const swingDir = step.role === "attacker" ? toDefender : { column: -toDefender.column, row: -toDefender.row };

	const flash = step.connected && contactElapsed >= 0 ? clamp01(1 - contactElapsed / FLASH_MS) : 0;
	const critFlash = step.connected && step.critical && contactElapsed >= 0 ? clamp01(1 - contactElapsed / (FLASH_MS + CRIT_HOLD_MS)) : 0;
	const recoil = step.connected && contactElapsed >= 0 ? RECOIL_TILES * clamp01(1 - contactElapsed / FLASH_MS) : 0;
	const drain = clamp01(contactElapsed / HP_DRAIN_MS);

	const swinger: TokenAnimationState = {
		offsetColumn: swingDir.column * lunge,
		offsetRow: swingDir.row * lunge,
		flash: glint,
		critFlash: 0,
		charge,
		chargeKind: ChargeKind.CRITICAL,
		hp: step.role === "attacker" ? active.beforeAttackerHp : active.beforeDefenderHp,
		alpha: step.role === "attacker" ? attackerAlpha : defenderAlpha,
		popText: "",
		popKind: PopKind.DAMAGE,
		popAge: 0
	};

	const struck: TokenAnimationState = {
		offsetColumn: swingDir.column * recoil,
		offsetRow: swingDir.row * recoil,
		flash,
		critFlash,
		charge: 0,
		chargeKind: ChargeKind.CRITICAL,
		hp: step.role === "attacker" ? lerp(active.beforeDefenderHp, step.defenderHp, step.connected ? drain : 0) : lerp(active.beforeAttackerHp, step.attackerHp, step.connected ? drain : 0),
		alpha: step.role === "attacker" ? defenderAlpha : attackerAlpha,
		popText: "",
		popKind: PopKind.DAMAGE,
		popAge: 0
	};

	return stampPops(
		{
			attacker: step.role === "attacker" ? swinger : struck,
			defender: step.role === "attacker" ? struck : swinger,
			done: false
		},
		pops
	);
}

/** How far the striker leans away from its target, in tiles: slower and slower as it winds up, gone by the time the swing connects. */
function leanBack(time: StrikeTime, elapsed: number): number {
	if (time.release === time.start) {
		return 0;
	}

	const wound = clamp01((elapsed - time.start) / (time.release - time.start));
	const loosed = clamp01((elapsed - time.release) / CONTACT_MS);

	return WIND_UP_TILES * (1 - (1 - wound) ** 2) * (1 - loosed);
}

/** Writes each token's floating text onto the frame just before it is returned. */
function stampPops(frame: BattleAnimationFrame, pops: { attacker: Pop; defender: Pop }): BattleAnimationFrame {
	frame.attacker.popText = pops.attacker.text;
	frame.attacker.popKind = pops.attacker.kind;
	frame.attacker.popAge = pops.attacker.age;
	frame.defender.popText = pops.defender.text;
	frame.defender.popKind = pops.defender.kind;
	frame.defender.popAge = pops.defender.age;
	return frame;
}
