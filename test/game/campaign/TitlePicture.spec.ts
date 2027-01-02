import { afterEach, expect, suite, test, vi } from "vitest";
import titleOne from "@/assets/data/title/title-1.json";
import titleTwo from "@/assets/data/title/title-2.json";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { Query } from "@/core/ecs/Query";
import { World } from "@/core/ecs/World";
import { Display } from "@/core/graphics/Display";
import { Spritesheet } from "@/core/graphics/components/Spritesheet";
import { Dimension } from "@/core/math/geometry/Dimension";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { Savegame } from "@/core/model/Savegame";
import { CampaignRenderSystem } from "@/game/campaign/systems/CampaignRenderSystem";
import { TitleComponent, TitleData } from "@/game/campaign/components/TitleComponent";
import { CampaignDocument } from "@/game/campaign/content/Campaigns";
import { parseTitleScene, TITLE_STAGES, TitlePart, titleSceneAsset, TitleSceneDocument, titleSheetAsset } from "@/game/campaign/content/TitleScene";
import { titleStage } from "@/game/campaign/rules/TitleStage";
import { titlePose } from "@/game/campaign/view/TitlePicture";
import { taglineAlpha, titleMenuPosition, titleMenuShade, TitleTheme } from "@/game/campaign/view/TitleScreen";
import { DEFAULT_MENU_WIDTH } from "@/game/ui/view/UILayout";

/** The title picture: which stage is shown, how its parts move, and that the shipped ones are whole. */
suite("Title Picture Test Suite", () => {
	const part = (changes: Partial<TitlePart> = {}): TitlePart => ({ name: "part", at: [10, 20], size: [4, 4], cells: [[0, 0]], ...changes });
	const shipped = (stage: number): TitleSceneDocument => parseTitleScene(stage === 1 ? titleOne : titleTwo);

	suite("The stage", () => {
		const campaign: CampaignDocument = {
			format: "vigilans-campaign",
			version: 1,
			chapters: [
				{ id: "children", title: { en: "1" }, map: "m", prologue: true },
				{ id: "soldier", title: { en: "1" }, map: "m", continues: true, prologue: true },
				{ id: "grown-up", title: { en: "2" }, map: "m" }
			]
		};
		const save = (id: number, chapter: string, modifiedOn: string) => ({ id, chapter, modifiedOn }) as Savegame;

		test("Without a save, and through all of the first chapter, the children are shown", () => {
			expect(titleStage(campaign, [])).toBe(1);
			expect(titleStage(campaign, [save(1, "soldier", "2026-01-01T00:00:00.000Z")])).toBe(1);
			// Saved at its end, the prologue lies behind the run.
			expect(titleStage(campaign, [{ ...save(1, "soldier", "2026-01-01T00:00:00.000Z"), completed: true }])).toBe(2);
		});

		test("From the second chapter on the knights are adults", () => {
			expect(titleStage(campaign, [save(1, "grown-up", "2026-01-01T00:00:00.000Z")])).toBe(2);
		});

		test("With several runs the one written last decides, whatever its slot", () => {
			const older = save(1, "grown-up", "2026-01-01T00:00:00.000Z");
			const newer = save(3, "children", "2026-02-01T00:00:00.000Z");

			expect(titleStage(campaign, [older, newer])).toBe(1);
			expect(titleStage(campaign, [newer, { ...older, modifiedOn: "2026-03-01T00:00:00.000Z" }])).toBe(2);
		});

		test("A chapter the campaign does not have falls back to the first stage", () => {
			expect(titleStage(campaign, [save(1, "gone", "2026-01-01T00:00:00.000Z")])).toBe(1);
		});
	});

	suite("The movement of a part", () => {
		test("A part that only stands is the same at any time", () => {
			expect(titlePose(part(), 0)).toStrictEqual({ cell: [0, 0], x: 10, y: 20, alpha: 1 });
			expect(titlePose(part(), 99_999)).toStrictEqual(titlePose(part(), 0));
		});

		test("Cells are played in their order, each for its pace, and over again", () => {
			const waving = part({
				cells: [
					[0, 0],
					[4, 0]
				],
				play: [0, 1, 1],
				pace: 100
			});

			expect([0, 100, 299, 300].map((now) => titlePose(waving, now)?.cell[0])).toStrictEqual([0, 4, 4, 0]);
			expect(titlePose({ ...waving, offset: 100 }, 0)?.cell[0]).toBe(4);
		});

		test("What drifts comes back in on the other side, in both directions", () => {
			expect(titlePose(part({ drift: [10, 0, 100] }), 8_000)?.x).toBe(90);
			expect(titlePose(part({ drift: [10, 0, 100] }), 10_000)?.x).toBe(10);
			expect(titlePose(part({ drift: [-10, 0, 100] }), 2_000)?.x).toBe(90);
		});

		test("A ship bobs by whole pixels", () => {
			const ship = part({ bob: [1, 1000] });

			expect(titlePose(ship, 250)?.y).toBe(21);
			expect(titlePose(ship, 750)?.y).toBe(20);
		});

		test("A star never fades further than its share", () => {
			const star = part({ pulse: [1000, 0.25] });

			expect(titlePose(star, 250)?.alpha).toBeCloseTo(1);
			expect(titlePose(star, 750)?.alpha).toBeCloseTo(0.25);
		});

		test("A part with a moment of its own is not there before it, and may fade in", () => {
			const letters = part({ since: 1000, fade: 200 });

			expect(titlePose(letters, 999)).toBeNull();
			expect(titlePose(letters, 1100)?.alpha).toBeCloseTo(0.5);
			expect(titlePose(letters, 5000)?.alpha).toBe(1);
		});
	});

	suite("The list of parts", () => {
		const document = { format: "vigilans-title", version: 1, stage: 1, size: [640, 360], sheet: [640, 100], scene: [part()], logo: [] };

		test.each([
			["no object", null, /not an object/],
			["another format", { ...document, format: "vigilans-campaign" }, /format/],
			["another version", { ...document, version: 2 }, /version/],
			["no size", { ...document, size: undefined }, /size/],
			["no logo", { ...document, logo: undefined }, /scene and a logo/],
			["a part without a place", { ...document, scene: [{ ...part(), at: [1] }] }, /needs a place/],
			["a part without cells", { ...document, scene: [part({ cells: [] })] }, /does not have/],
			["a part that plays a cell it lacks", { ...document, scene: [part({ play: [1] })] }, /does not have/]
		])("%s is refused", (_, broken, message) => {
			expect(() => parseTitleScene(broken)).toThrow(message);
		});

		test.each(TITLE_STAGES)("stage %i keeps every cell on its sheet and ends with the whole logo", (stage) => {
			const picture = shipped(stage);
			const [width, height] = picture.sheet;

			for (const { name, cells, size } of [...picture.scene, ...picture.logo]) {
				expect(
					cells.every(([x, y]) => x >= 0 && y >= 0 && x + size[0] <= width && y + size[1] <= height),
					name
				).toBe(true);
			}

			expect(picture.stage).toBe(stage);
			expect(picture.logo.every((entry) => titlePose(entry, 5000) !== null)).toBe(true);
			expect(picture.scene.filter(({ name }) => name === "ship" || name === "moored ship")).toHaveLength(6);
		});
	});

	suite("The screen", () => {
		const viewport = { width: 1280, height: 720 } as Dimension;

		test("The menu stays in the lower right corner, clear of the knights, and its ground around it", () => {
			for (const rows of [1, 2]) {
				const { x, y } = titleMenuPosition(viewport, rows);
				const shade = titleMenuShade(viewport, rows);

				// The ledge ends at 608.
				expect(shade.getPosition().x).toBeGreaterThan(620);
				expect(shade.getPosition().x).toBeLessThan(x);
				expect(x + DEFAULT_MENU_WIDTH).toBeLessThan(viewport.width);
				expect(shade.getPosition().y + shade.getHeight()).toBeLessThan(viewport.height);
				expect(shade.getPosition().y).toBeLessThan(y);
			}
		});

		test("The tagline waits for the logo", () => {
			expect(taglineAlpha(TitleTheme.taglineSince)).toBe(0);
			expect(taglineAlpha(TitleTheme.taglineSince + 10_000)).toBe(1);
		});

		suite("Drawing", () => {
			const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
			const world = ServiceRegistry.get<World>(World);
			const display = new Display("title-picture-test", { dimension: { width: 1280, height: 720 } }).addLayer("background", 0);
			world.registerComponent(TitleComponent);

			/** The parts drawn for a title with this data, as the calls that put them on the screen. */
			const drawn = (data: Partial<TitleData>) => {
				const screen = world.createEntity();
				screen.addComponent(TitleComponent, { ...TitleComponent.open(), ...data } as TitleData);

				const graphics = display.getLayer("background");
				const images = vi.spyOn(graphics, "drawImage").mockImplementation(() => undefined);
				vi.spyOn(graphics, "fillRectangle").mockReturnValue(graphics);
				vi.spyOn(graphics, "fillRoundRectangle").mockReturnValue(graphics);
				const system = new CampaignRenderSystem(11).initialize();
				vi.spyOn(Query.prototype, "getSingleResult").mockReturnValueOnce(screen).mockReturnValueOnce(null).mockReturnValueOnce(null);

				system.execute();
				system.dispose();
				world.unregisterEntity(screen);

				return [...images.mock.calls];
			};

			afterEach(() => vi.restoreAllMocks());

			test("Nothing is drawn before the store has answered, and then the stage's parts at twice their size", () => {
				const picture = shipped(1);
				const image = new Image();
				assets.setJson(titleSceneAsset(1), picture);
				assets.setSpritesheet(titleSheetAsset(1), { getImage: () => image } as Spritesheet);

				expect(drawn({ stage: 0 })).toHaveLength(0);
				vi.restoreAllMocks();

				const calls = drawn({ stage: 1, elapsed: 300, menuOpened: true });
				const sky = picture.scene[0];

				expect(calls.length).toBe(picture.scene.filter((entry) => titlePose(entry, 300) !== null).length);
				const withLogo = [...picture.scene, ...picture.logo].filter((entry) => titlePose(entry, 5000) !== null).length;

				vi.restoreAllMocks();
				expect(drawn({ stage: 1, elapsed: 5000, menuOpened: true })).toHaveLength(withLogo);
				vi.restoreAllMocks();
				// Behind the settings, which the menu makes room for, the logo is gone.
				expect(drawn({ stage: 1, elapsed: 5000, menuOpened: false }).length).toBeLessThan(withLogo);
				expect(calls[0]).toStrictEqual([image, ...sky.cells[0], ...sky.size, 0, 0, sky.size[0] * 2, sky.size[1] * 2]);
			});
		});
	});

	test("The clock of the picture starts with the picture", () => {
		const waiting = TitleComponent.advanced(TitleComponent.open(), 500);

		expect(waiting.elapsed).toBe(0);
		expect(TitleComponent.advanced(TitleComponent.showing(waiting, 2), 500)).toMatchObject({ stage: 2, elapsed: 500 });
	});
});
