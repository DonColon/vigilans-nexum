import { expect, suite, test } from "vitest";
import layersDocument from "@/assets/sprites/modular/modular.json";
import { Facing, facingTowards } from "@/game/units/content/Facing";
import { bodyOf, drain, isFigure, recolour, SpriteAssets, spriteColors, SpriteLayers, spriteParts } from "@/game/units/content/SpriteLayers";
import { fightingPose, IDLE_STEP_MS, PoseRow, standingPose, walkingPose } from "@/game/units/view/UnitPose";

/**
 * How a unit's figure is put together and which picture of it is shown. The
 * layers are the shipped ones, as tools/art-generator/sprites describes them.
 */
suite("Unit Figure Test Suite", () => {
	const layers = layersDocument as unknown as SpriteLayers;
	const outfit = { body: "citizen", head: "dardan", weapon: "sword" };

	suite("Layers", () => {
		test("From the front the weapon lies over body and head, and the hand over the weapon", () => {
			// Idle, first step: head at 24,19 and hand at 17,36, anchors 24,16 and 24,24.
			expect(spriteParts(layers, outfit, 0, 0)).toStrictEqual([
				{ sheet: "sprite-body-citizen", tile: 0, x: 0, y: 0 },
				{ sheet: "sprite-head-dardan", tile: 0, x: 0, y: 3 },
				{ sheet: "sprite-weapon-sword", tile: 0, x: -7, y: 12 },
				// The hands are the four rows below the body's: 4 * 4.
				{ sheet: "sprite-body-citizen", tile: 16, x: 0, y: 0 }
			]);
		});

		test("From behind the body hides the weapon, and there is no hand to see", () => {
			// Walking up, second step: head 24,18, hand 31,35, the third view.
			expect(spriteParts(layers, outfit, 3, 1)).toStrictEqual([
				{ sheet: "sprite-weapon-sword", tile: 2, x: 7, y: 11 },
				{ sheet: "sprite-body-citizen", tile: 13, x: 0, y: 0 },
				{ sheet: "sprite-head-dardan", tile: 2, x: 0, y: 2 }
			]);
		});

		test("An unarmed unit has empty hands", () => {
			const unarmed = { ...outfit, weapon: null };

			expect(spriteParts(layers, unarmed, 1, 0).map(({ sheet }) => sheet)).toStrictEqual(["sprite-body-citizen", "sprite-head-dardan", "sprite-body-citizen"]);
			expect(spriteParts(layers, unarmed, 3, 0).map(({ sheet }) => sheet)).toStrictEqual(["sprite-body-citizen", "sprite-head-dardan"]);
		});

		test("A name with a group is a finished figure, one without is a head", () => {
			expect(isFigure("story/riku")).toBe(true);
			expect(isFigure("dardan")).toBe(false);
			expect(SpriteAssets.figure("story/riku")).toBe("sprite-figure-story/riku");
		});

		test("A figure with a body of its own in a class wears it, everybody else what the class wears", () => {
			expect(bodyOf(layers, "red-soldier", "armored-knight")).toBe("red-soldier_armored-knight");
			expect(bodyOf(layers, "red-soldier", "citizen")).toBe("citizen");
			expect(bodyOf(layers, "great-helm", "armored-knight")).toBe("armored-knight");
			expect(bodyOf(layers, "dardan", "no-such-class")).toBeNull();
		});
	});

	suite("Colours", () => {
		test("The key colours become those of the side and the skin, everything else stays, and so does what is see-through", () => {
			const swaps = spriteColors(layers, "red", "skind");
			// Team shade 0 is #1c2543, for red #3f1a26; skin shade 5 is #fae3cb, for skind #d3a886.
			const pixels = new Uint8ClampedArray([0x1c, 0x25, 0x43, 255, 0xfa, 0xe3, 0xcb, 255, 1, 2, 3, 255, 0x1c, 0x25, 0x43, 0]);

			recolour(pixels, swaps);

			expect([...pixels]).toStrictEqual([0x3f, 0x1a, 0x26, 255, 0xd3, 0xa8, 0x86, 255, 1, 2, 3, 255, 0x1c, 0x25, 0x43, 0]);
		});

		test("A drained figure is grey, a fifth darker, and as solid as before", () => {
			const pixels = new Uint8ClampedArray([200, 100, 50, 90]);

			drain(pixels);

			// (200 * .3 + 100 * .59 + 50 * .11) * .8 = 99.6
			expect([...pixels]).toStrictEqual([100, 100, 100, 90]);
		});
	});

	suite("Facing", () => {
		const from = { column: 4, row: 4 };

		test.each([
			[Facing.LEFT, 2, 4],
			[Facing.RIGHT, 5, 4],
			[Facing.UP, 4, 1],
			[Facing.DOWN, 4, 5],
			// Sideways on a diagonal, the longer way otherwise.
			[Facing.RIGHT, 5, 5],
			[Facing.UP, 5, 2],
			[Facing.DOWN, 4, 4]
		])("Looks %s towards %i,%i", (facing, column, row) => {
			expect(facingTowards(from, { column, row })).toBe(facing);
		});
	});

	suite("Poses", () => {
		test("A standing unit goes through its four pictures, one that has acted holds still", () => {
			expect([0, 1, 2, 3, 4].map((step) => standingPose(step * IDLE_STEP_MS, false).step)).toStrictEqual([0, 1, 2, 3, 0]);
			expect(standingPose(2 * IDLE_STEP_MS, true)).toStrictEqual({ row: PoseRow.IDLE, step: 0 });
		});

		test("A walking unit looks where it goes, two pictures to a tile", () => {
			const path = [
				{ column: 1, row: 1 },
				{ column: 2, row: 1 },
				{ column: 2, row: 2 }
			];

			// Two tiles: a quarter of the way is half the first one.
			expect(walkingPose(path, 0)).toStrictEqual({ row: PoseRow.WALK_RIGHT, step: 0 });
			expect(walkingPose(path, 0.25)).toStrictEqual({ row: PoseRow.WALK_RIGHT, step: 1 });
			expect(walkingPose(path, 0.5)).toStrictEqual({ row: PoseRow.WALK_DOWN, step: 2 });
			expect(walkingPose(path, 1)).toStrictEqual({ row: PoseRow.WALK_DOWN, step: 0 });
			expect(walkingPose([path[0]], 0.5)).toStrictEqual({ row: PoseRow.WALK_DOWN, step: 0 });
		});

		test("A fighter stands sideways to its opponent, or is caught in a step up or down", () => {
			expect(fightingPose(Facing.LEFT).row).toBe(PoseRow.IDLE);
			expect(fightingPose(Facing.RIGHT).row).toBe(PoseRow.IDLE_RIGHT);
			expect(fightingPose(Facing.UP).row).toBe(PoseRow.WALK_UP);
			expect(fightingPose(Facing.DOWN).row).toBe(PoseRow.WALK_DOWN);
		});
	});
});
