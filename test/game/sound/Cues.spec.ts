import { expect, suite, test } from "vitest";
import type { BattleAnimationStep } from "@/game/combat/components/BattleAnimationComponent";
import { battleAnimationDuration, strikeTimes } from "@/game/combat/view/BattleAnimation";
import { SoundId } from "@/game/sound/content/Sounds";
import { experienceCues, shieldCue, soundsBetween, stepCues, strikeCues } from "@/game/sound/rules/Cues";
import { focusSound, ScreenFocus } from "@/game/sound/rules/ScreenFocus";
import { ANSWER_MS, audibleSounds, REPEAT_MS } from "@/game/sound/rules/SoundMix";

const strike = (changes: Partial<BattleAnimationStep> = {}): BattleAnimationStep => ({
	role: "attacker",
	weapon: null,
	connected: true,
	critical: false,
	damage: 5,
	attackerHp: 20,
	defenderHp: 15,
	...changes
});

suite("Sound Cues Test Suite", () => {
	test("a swing sounds as it starts, a hit so that its blow falls on the contact", () => {
		const steps = [strike({ weapon: "sword" }), strike({ role: "defender", weapon: "bow" })];

		// A swing connects 90 ms in and lasts until the bar has run out, 320 ms later; the hit peaks 60 ms after it starts.
		expect(strikeTimes(steps)).toEqual([
			{ start: 0, charge: null, draw: null, release: 0, contact: 90 },
			{ start: 410, charge: null, draw: 410, release: 860, contact: 950 }
		]);
		expect(strikeCues(steps, strikeTimes(steps))).toEqual([
			{ at: 0, sound: SoundId.SWORD },
			{ at: 30, sound: SoundId.HIT },
			{ at: 90, sound: SoundId.HP_DRAIN },
			{ at: 410, sound: SoundId.BOW_DRAW },
			{ at: 860, sound: SoundId.BOW },
			{ at: 890, sound: SoundId.HIT },
			{ at: 950, sound: SoundId.HP_DRAIN }
		]);
	});

	test("a miss, a blow that does nothing and a critical each have their own sound", () => {
		const heard = (step: BattleAnimationStep) => strikeCues([step], strikeTimes([step])).map(({ sound }) => sound);

		expect(heard(strike({ connected: false, damage: 0 }))).toEqual([SoundId.MISS]);
		expect(heard(strike({ damage: 0 }))).toEqual([SoundId.NO_DAMAGE]);
		expect(heard(strike({ damage: 0, critical: true }))).toEqual([SoundId.CRITICAL_CUE, SoundId.NO_DAMAGE]);
		expect(heard(strike({ critical: true }))).toEqual([SoundId.CRITICAL_CUE, SoundId.CRITICAL, SoundId.HP_DRAIN]);
	});

	test("a weapon without a sound of its own is only heard landing", () => {
		const steps = [strike({ weapon: "axe" })];

		expect(strikeCues(steps, strikeTimes(steps)).map(({ sound }) => sound)).toEqual([SoundId.HIT, SoundId.HP_DRAIN]);
	});

	test("every cue lies inside the animation", () => {
		const steps = [strike({ connected: false }), strike({ critical: true, weapon: "bow" })];

		for (const { at } of strikeCues(steps, strikeTimes(steps))) {
			expect(at).toBeGreaterThanOrEqual(0);
			expect(at).toBeLessThan(battleAnimationDuration(steps));
		}
	});

	test("a shield cracks at the first strike that lands on it, and breaks at the first strike at all", () => {
		const steps = [strike({ connected: false }), strike({ role: "defender" }), strike()];
		const times = strikeTimes(steps);

		expect(shieldCue(steps, times, "defender", false)).toEqual({ at: 910, sound: SoundId.SHIELD_CRACK });
		expect(shieldCue(steps, times, "defender", true)).toEqual({ at: 90, sound: SoundId.SHIELD_BREAK });
	});

	test("a walk has a footfall per tile, and plate clinks", () => {
		expect(stepCues(4, 110, "citizen")).toEqual([0, 110, 220].map((at) => ({ at, sound: SoundId.STEP })));
		expect(stepCues(2, 110, "armored-knight")).toEqual([{ at: 0, sound: SoundId.STEP_ARMOR }]);
	});

	test("the experience bar plays a note every five points", () => {
		expect(experienceCues(10, 12).map(({ at }) => at)).toEqual([0, 60]);
		expect(experienceCues(0, 12)).toEqual([]);
	});

	test("a cue is heard once, in the frame that reaches it", () => {
		const cues = [
			{ at: 0, sound: SoundId.SWORD },
			{ at: 30, sound: SoundId.HIT }
		];

		expect(soundsBetween(cues, -1, 0)).toEqual([SoundId.SWORD]);
		expect(soundsBetween(cues, 0, 30)).toEqual([SoundId.HIT]);
		expect(soundsBetween(cues, 30, 60)).toEqual([]);
	});
});

suite("Sound Mix Test Suite", () => {
	const never = () => Infinity;
	const after = (sound: SoundId, ms: number) => (asked: SoundId) => (asked === sound ? ms : Infinity);

	test("one press gets one answer, the strongest", () => {
		expect(audibleSounds([SoundId.CONFIRM, SoundId.CANCEL, SoundId.CANCEL], never)).toEqual([SoundId.CANCEL]);
		expect(audibleSounds([SoundId.CANCEL, SoundId.INVALID], never)).toEqual([SoundId.INVALID]);
	});

	test("a confirmed row may unfold the next menu, backing out into one is silent", () => {
		expect(audibleSounds([SoundId.MENU_OPEN], after(SoundId.CONFIRM, 16))).toEqual([SoundId.MENU_OPEN]);
		expect(audibleSounds([SoundId.MENU_OPEN], after(SoundId.CANCEL, 16))).toEqual([]);
		expect(audibleSounds([SoundId.MENU_OPEN], after(SoundId.CANCEL, ANSWER_MS))).toEqual([SoundId.MENU_OPEN]);
	});

	test("the same sound does not start twice at once, and a held cursor still ticks", () => {
		expect(audibleSounds([SoundId.HIT], after(SoundId.HIT, 16))).toEqual([]);
		// The map cursor repeats every 45 ms.
		expect(REPEAT_MS).toBeLessThan(45);
	});

	test("what is no answer to a press is never held back by one", () => {
		expect(audibleSounds([SoundId.PLAYER_PHASE, SoundId.CANCEL, SoundId.HIT], never)).toEqual([SoundId.CANCEL, SoundId.PLAYER_PHASE, SoundId.HIT]);
	});
});

suite("Screen Focus Test Suite", () => {
	const focus = (changes: Partial<ScreenFocus> = {}): ScreenFocus => ({ screen: "map", on: "1,1", step: 0, panels: 0, holding: false, ...changes });

	test("a highlight that moves within one screen ticks", () => {
		expect(focusSound(focus(), focus({ on: "2,1" }))).toBe(SoundId.CURSOR_MOVE);
		expect(focusSound(focus(), focus())).toBeNull();
		expect(focusSound(focus(), focus({ screen: "roster", on: "3" }))).toBeNull();
	});

	test("a panel that opens rustles, one that closes does not", () => {
		expect(focusSound(null, focus({ panels: 1 }))).toBe(SoundId.MENU_OPEN);
		expect(focusSound(focus({ panels: 1 }), focus({ screen: "submenu", panels: 2 }))).toBe(SoundId.MENU_OPEN);
		expect(focusSound(focus({ panels: 1 }), focus())).toBeNull();
	});

	test("a step into the screen confirms, a step back cancels, and picking up or putting down confirms", () => {
		expect(focusSound(focus(), focus({ step: 1 }))).toBe(SoundId.CONFIRM);
		expect(focusSound(focus({ step: 1 }), focus())).toBe(SoundId.CANCEL);
		expect(focusSound(focus(), focus({ holding: true }))).toBe(SoundId.CONFIRM);
		expect(focusSound(focus({ holding: true }), focus())).toBe(SoundId.CONFIRM);
	});
});
