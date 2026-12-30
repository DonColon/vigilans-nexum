import { SoundId } from "@/game/sound/content/Sounds";

/** Milliseconds a gesture's answer keeps the sounds it stands for quiet - a few frames, the time the events it sets off need to land. */
export const ANSWER_MS = 100;

/** Milliseconds before the same sound may start again. Shorter than the repeat of a held cursor. */
export const REPEAT_MS = 40;

/** What a press is answered with, strongest first. */
const ANSWERS: readonly SoundId[] = [SoundId.INVALID, SoundId.CANCEL, SoundId.CONFIRM];

/**
 * What stays quiet after an answer. Backing out of a menu opens the one before
 * it or picks the unit up again, which is not a second answer; a confirmed row
 * may well unfold the next menu.
 */
const QUIET_AFTER: Partial<Record<SoundId, readonly SoundId[]>> = {
	[SoundId.INVALID]: [...ANSWERS, SoundId.MENU_OPEN, SoundId.CURSOR_MOVE],
	[SoundId.CANCEL]: [...ANSWERS, SoundId.MENU_OPEN, SoundId.CURSOR_MOVE],
	[SoundId.CONFIRM]: [SoundId.CONFIRM, SoundId.CURSOR_MOVE]
};

/**
 * Which of the requested sounds are heard, so that one press gets one answer.
 * `age` tells how many milliseconds ago a sound last started - Infinity for one
 * that never did.
 */
export function audibleSounds(requested: readonly SoundId[], age: (sound: SoundId) => number): SoundId[] {
	const strongest = ANSWERS.filter((answer) => requested.includes(answer));
	const wanted = [...new Set([...strongest, ...requested])];
	const heard: SoundId[] = [];

	for (const sound of wanted) {
		const answered = ANSWERS.some((answer) => (heard.includes(answer) || age(answer) < ANSWER_MS) && QUIET_AFTER[answer]?.includes(sound));

		if (!answered && age(sound) >= REPEAT_MS) {
			heard.push(sound);
		}
	}

	return heard;
}
