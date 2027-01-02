/** The sounds the game plays, by the ids of `src/assets/audio/sounds.json`. The generator makes more; those wait for their mechanic. */
export type SoundId = (typeof SoundId)[keyof typeof SoundId];

export const SoundId = {
	CURSOR_MOVE: "ui/cursor-move",
	CONFIRM: "ui/confirm",
	CANCEL: "ui/cancel",
	INVALID: "ui/invalid",
	MENU_OPEN: "ui/menu-open",
	PLAYER_PHASE: "phase/player",
	ENEMY_PHASE: "phase/enemy",
	STEP: "step/grass",
	STEP_ARMOR: "step/armor",
	SWORD: "weapon/sword",
	BOW_DRAW: "weapon/bow-draw",
	BOW: "weapon/bow",
	HIT: "hit/normal",
	CRITICAL: "hit/critical",
	MISS: "hit/miss",
	NO_DAMAGE: "hit/no-damage",
	CRITICAL_CUE: "combat/critical-cue",
	SHIELD_CRACK: "combat/shield-crack",
	SHIELD_BREAK: "combat/shield-break",
	CHAIN: "combat/chain-cue",
	DEFEATED: "unit/defeated",
	DEATH_STING: "unit/death-sting",
	FALL: "unit/fall",
	HP_GAIN: "hp/gain",
	HP_DRAIN: "hp/drain",
	STAFF_CAST: "staff/cast",
	HEAL: "staff/heal",
	EXPERIENCE_TICK: "exp/tick",
	LEVEL_UP: "exp/level-up",
	RUMBLE: "scene/rumble",
	EXPLOSION: "scene/explosion",
	EXCHANGE: "nexus/exchange"
} as const;

/** How many takes a sound has when it has more than one. They are played in turn, so a sound that repeats a lot does not grate. */
const VARIANTS: Partial<Record<SoundId, number>> = {
	[SoundId.STEP]: 4,
	[SoundId.STEP_ARMOR]: 4,
	[SoundId.SWORD]: 3,
	[SoundId.HIT]: 4,
	[SoundId.FALL]: 2,
	[SoundId.EXPERIENCE_TICK]: 3,
	[SoundId.EXPLOSION]: 3
};

/** The files of a sound, as paths under `src/assets/audio` without their ending. */
export function soundFiles(sound: SoundId): string[] {
	const variants = VARIANTS[sound];

	return variants === undefined ? [sound] : Array.from({ length: variants }, (_, index) => `${sound}-${index + 1}`);
}

/** The sounds the music makes room for: it is turned down while they are heard. */
export const DUCKING_SOUNDS: readonly SoundId[] = [SoundId.PLAYER_PHASE, SoundId.ENEMY_PHASE];

/** The asset id a sound file is loaded under. */
export function soundAsset(file: string): string {
	return `sound-${file}`;
}
