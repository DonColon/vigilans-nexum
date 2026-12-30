import { test, expect, suite } from "vitest";
import { battleAnimationDuration, battleAnimationFrame, battleAnimationSteps, BOW_DRAW_MS, CRIT_CHARGE_MS, strikeTimes } from "@/game/combat/view/BattleAnimation";
import { BattleAnimationStep } from "@/game/combat/components/BattleAnimationComponent";
import { ResolvedStrike } from "@/game/combat/rules/BattleForecast";

suite("Battle Animation Test Suite", () => {
	const attackerTile = { column: 4, row: 10 };
	const defenderTile = { column: 4, row: 14 };

	test("battleAnimationSteps folds the strikes into per-swing HP snapshots", () => {
		const strikes: ResolvedStrike[] = [
			{ side: "attacker", connected: true, critical: false, damage: 4, targetHp: 22 },
			{ side: "defender", connected: true, critical: false, damage: 7, targetHp: 13 },
			{ side: "attacker", connected: false, critical: false, damage: 0, targetHp: 22 }
		];

		expect(battleAnimationSteps(20, 26, strikes, { attacker: null, defender: null })).toStrictEqual([
			{ role: "attacker", weapon: null, connected: true, critical: false, damage: 4, attackerHp: 20, defenderHp: 22 },
			{ role: "defender", weapon: null, connected: true, critical: false, damage: 7, attackerHp: 13, defenderHp: 22 },
			{ role: "attacker", weapon: null, connected: false, critical: false, damage: 0, attackerHp: 13, defenderHp: 22 }
		]);
	});

	const steps: BattleAnimationStep[] = [
		{ role: "attacker", weapon: null, connected: true, critical: false, damage: 4, attackerHp: 20, defenderHp: 22 },
		{ role: "defender", weapon: null, connected: true, critical: false, damage: 7, attackerHp: 13, defenderHp: 22 },
		{ role: "attacker", weapon: null, connected: false, critical: false, damage: 0, attackerHp: 13, defenderHp: 22 }
	];

	const frame = (elapsed: number) => battleAnimationFrame(steps, 20, 26, attackerTile, defenderTile, elapsed);

	test("A critical swing runs longer than a plain one", () => {
		const plain = battleAnimationDuration([steps[0]]);
		const crit = battleAnimationDuration([{ ...steps[0], critical: true }]);

		expect(crit).toBeGreaterThan(plain);
	});

	test("The HP bar runs out before the next swing starts", () => {
		const second = strikeTimes(steps)[1].start;

		expect(frame(second - 1).defender.hp).toBeCloseTo(22, 1);
		expect(frame(second - 1).defender.hp).toBeGreaterThan(22);
	});

	test("A bow is drawn, leaning away from the target, before the arrow is loosed", () => {
		const shot: BattleAnimationStep = { ...steps[0], weapon: "bow" };
		const [time] = strikeTimes([shot]);
		const drawn = battleAnimationFrame([shot], 20, 26, attackerTile, defenderTile, time.release - 1);

		expect(time).toStrictEqual({ start: 0, charge: null, draw: 0, release: BOW_DRAW_MS, contact: BOW_DRAW_MS + 90 });
		expect(drawn.attacker.offsetRow).toBeLessThan(0); // the target stands below
		expect(drawn.attacker.charge).toBe(0);
		expect(drawn.defender).toMatchObject({ hp: 26, flash: 0, popText: "" });
	});

	test("A critical gathers, glints and only then lands", () => {
		const blow: BattleAnimationStep = { ...steps[0], critical: true };
		const [time] = strikeTimes([blow]);
		const at = (elapsed: number) => battleAnimationFrame([blow], 20, 26, attackerTile, defenderTile, elapsed);

		expect(time.release).toBe(CRIT_CHARGE_MS);
		expect(at(CRIT_CHARGE_MS / 2).attacker).toMatchObject({ charge: 0.5, flash: 0 });
		expect(at(time.release).attacker).toMatchObject({ charge: 0, flash: 1 });
		expect(at(time.release).defender).toMatchObject({ hp: 26, critFlash: 0 });
		expect(at(time.contact).defender.critFlash).toBe(1);
	});

	test("A critical shot takes the longer of the two wind-ups, not both", () => {
		const [time] = strikeTimes([{ ...steps[0], critical: true, weapon: "bow" }]);

		expect(time).toMatchObject({ charge: 0, draw: CRIT_CHARGE_MS - BOW_DRAW_MS, release: CRIT_CHARGE_MS });
	});

	test("At the start nothing has moved and HP is untouched", () => {
		const start = frame(0);

		expect(start.attacker).toMatchObject({ offsetColumn: 0, offsetRow: 0, flash: 0, hp: 20, alpha: 1 });
		expect(start.defender).toMatchObject({ offsetColumn: 0, offsetRow: 0, flash: 0, hp: 26, alpha: 1 });
		expect(start.done).toBe(false);
	});

	test("Mid-swing the striker lunges toward the target and the target flashes and bleeds", () => {
		// ~140ms into the second swing (Hasan's counter; the first one's drain ran to 410ms): past contact, HP draining.
		const mid = frame(410 + 140);

		expect(mid.defender.offsetRow).toBeLessThan(0); // Hasan lunges up, toward Dardan
		expect(mid.attacker.flash).toBeGreaterThan(0); // Dardan is the one struck
		expect(mid.attacker.hp).toBeLessThan(20);
		expect(mid.attacker.hp).toBeGreaterThan(13);
	});

	test("Once every swing has played the tokens rest on the final HP and report done", () => {
		expect(battleAnimationDuration(steps)).toBe(2 * (90 + 320) + (200 + 70) + 420);

		const over = frame(5000);
		expect(over).toMatchObject({
			attacker: { offsetColumn: 0, offsetRow: 0, flash: 0, hp: 13, alpha: 1 },
			defender: { offsetColumn: 0, offsetRow: 0, flash: 0, hp: 22, alpha: 1 },
			done: true
		});
	});

	test("A connecting swing pops the damage number over the struck token", () => {
		const oneHit: BattleAnimationStep[] = [{ role: "attacker", weapon: null, connected: true, critical: false, damage: 4, attackerHp: 20, defenderHp: 22 }];
		const shot = (elapsed: number) => battleAnimationFrame(oneHit, 20, 26, attackerTile, defenderTile, elapsed);

		// The swing contacts at 90ms; the number rides the defender, not the swinger.
		expect(shot(90).defender.popText).toBe("4");
		expect(shot(90).defender.popAge).toBeCloseTo(0, 1);
		expect(shot(90).attacker.popText).toBe("");

		// It ages as time passes, then is gone once its lifetime runs out.
		expect(shot(90 + 280).defender.popAge).toBeGreaterThan(0.4);
		expect(shot(90 + 560).defender.popText).toBe("");
	});

	test('A missed swing pops "Miss" instead of a number', () => {
		// Step 2 is the miss; it starts after the first two swings (2 * 410ms).
		const missContact = frame(2 * 410 + 90);
		expect(missContact.defender.popText).toBe("Miss");
	});

	test("A counter pops its damage over the attacker", () => {
		// Step 1 is Hasan's counter for 7, contacting at 410 + 90.
		expect(frame(410 + 90).attacker.popText).toBe("7");
	});

	test("A lethal blow fades the fallen unit out", () => {
		const lethal: BattleAnimationStep[] = [{ role: "attacker", weapon: null, connected: true, critical: false, damage: 26, attackerHp: 20, defenderHp: 0 }];
		const shot = (elapsed: number) => battleAnimationFrame(lethal, 20, 26, attackerTile, defenderTile, elapsed);

		expect(shot(90).defender.alpha).toBeCloseTo(1, 1); // fade just starting
		expect(shot(90 + 420).defender.alpha).toBeCloseTo(0, 1); // fully faded
		expect(shot(2000).done).toBe(true);
	});
});
