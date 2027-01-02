import { test, expect, suite } from "vitest";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { attackSpeed, computeStrike, doublesAt, weaponTriangle } from "@/game/combat/rules/CombatMath";
import { chapterNumber, parseCampaign } from "@/game/campaign/content/Campaigns";
import { GridComponent, GridData } from "@/game/map/components/GridComponent";
import { isPassable, Terrain, TerrainType } from "@/game/map/content/Terrain";
import { parseTileMapDocument, TileMapDocument } from "@/game/map/content/TileMapFormat";
import { attackableTiles, reachableTiles, tileKey } from "@/game/movement/rules/Pathfinding";
import { behaviourOnTurn, EnemyBehaviour } from "@/game/ai/content/Behaviours";
import { SceneKind, sceneOf } from "@/game/cutscene/content/Cutscenes";
import { ConversationsDocument, conversationBetween, parseConversations } from "@/game/talk/content/Conversations";
import { UnitData, UnitFaction } from "@/game/units/components/UnitComponent";
import { deploymentAsset, DeploymentDocument, DeploymentPlacement, parseDeployment, placementId } from "@/game/units/content/Deployments";
import { buildUnit, placedUnit, UnitDocument } from "@/game/units/content/UnitSheets";
import { Entity } from "@/core/ecs/Entity";
import { enemiesOf } from "@/game/units/rules/UnitLookup";
import campaignDocument from "@/assets/data/campaign/campaign.json";

/**
 * The three fights of chapter 1 as shipped: the campaign sheet, both maps and
 * the deployments. Whether the documents fit together, and that the numbers come
 * out the way the level is designed to play.
 */
suite("Level 01 Test Suite", () => {
	const assets = ServiceRegistry.get<AssetStorage>(AssetStorage);
	const map = parseTileMapDocument(assets.getJson<TileMapDocument>("map-market-square"));
	const grid = GridComponent.fromTileMap(map, 32);
	const terrain = (column: number, row: number) => GridComponent.terrainAt(grid, column, row);

	const sheet = (scenario: string) => parseDeployment(assets.getJson(deploymentAsset(scenario))) as DeploymentDocument;
	const place = (placement: DeploymentPlacement): UnitData => placedUnit(buildUnit(assets.getJson<UnitDocument>(`unit-${placement.unit}`)), placement);
	const placed = (scenario: string, id: string) => place(sheet(scenario).units.find((placement) => placementId(placement) === id) as DeploymentPlacement);

	suite("The campaign", () => {
		test("All three fights are chapter 1, and the campaign begins with them", () => {
			const campaign = parseCampaign(campaignDocument);

			expect(campaign.chapters.slice(0, 3).map((chapter) => chapter.id)).toStrictEqual(["bellum-duel", "bellum-brawl", "bellum-soldier"]);
			expect(chapterNumber(campaign, "bellum-duel")).toBe(1);
			expect(chapterNumber(campaign, "bellum-brawl")).toBe(1);
			expect(chapterNumber(campaign, "bellum-soldier")).toBe(1);
			expect(chapterNumber(campaign, "nowhere")).toBe(0);
		});

		test("The first entry cannot continue a chapter", () => {
			expect(() => parseCampaign({ ...campaignDocument, chapters: [{ ...campaignDocument.chapters[1] }] })).toThrow(/continues/);
		});
	});

	/** A stretch of a map as text, one letter per tile - what a fight is balanced on. */
	const sketch = (field: GridData, column: number, row: number, columns: number, rows: number) => {
		const letters: Record<TerrainType, string> = { plain: ".", bush: "b", tree: "T", wall: "#", fort: "F", water: "w", fire: "f", forest: "o", mountain: "m" };

		return Array.from({ length: rows }, (_, y) => Array.from({ length: columns }, (_, x) => letters[GridComponent.terrainAt(field, column + x, row + y) ?? Terrain.WALL]).join(""));
	};

	suite("The market square", () => {
		test("The field of the brawl is laid out tile by tile as it was balanced", () => {
			// prettier-ignore
			expect(sketch(grid, 7, 7, 17, 17)).toStrictEqual([
				".................",
				".###.##...##.###.",
				".###.##....F.###.",
				".................",
				".................",
				".##....bTb....##.",
				".##...T...T...##.",
				".....b.....b.....",
				".....T..b..T.....",
				".....b.....b.....",
				".##...T...T...##.",
				".##....bTb....##.",
				".................",
				".................",
				".###.##.....####.",
				".###.##....#####.",
				"................."
			]);
		});

		test("Is the map at its full size, with the park, the crate and the town hall where they were drawn", () => {
			expect(map).toMatchObject({ columns: 31, rows: 31 });
			expect(terrain(15, 12)).toBe(Terrain.TREE); // a tree of the park
			expect(terrain(14, 12)).toBe(Terrain.BUSH); // a bush
			expect(terrain(15, 15)).toBe(Terrain.BUSH); // the bush in the middle of the park
			expect(terrain(15, 14)).toBe(Terrain.PLAIN); // the park's grass
			expect(terrain(13, 11)).toBe(Terrain.PLAIN); // the plaza around the park
			expect(terrain(15, 1)).toBe(Terrain.WALL); // the town hall's roof
			expect(terrain(15, 5)).toBe(Terrain.WALL); // the town hall
			expect(terrain(9, 24)).toBe(Terrain.FORT); // the fruit crate
		});
	});

	for (const scenario of ["bellum-duel", "bellum-brawl"]) {
		suite(`The ${scenario} deployment`, () => {
			const { units, preparations, objective } = sheet(scenario);

			test("Everyone stands on open ground on a tile of their own, and the army is fixed", () => {
				for (const placement of units) {
					expect(isPassable(terrain(placement.column, placement.row) as (typeof Terrain)[keyof typeof Terrain]), placementId(placement)).toBe(true);
				}

				expect(new Set(units.map((placement) => tileKey(placement.column, placement.row))).size).toBe(units.length);
				expect(preparations).toBe(false);
			});

			test("Its target is on the map, on the enemy's side", () => {
				const target = units.find((placement) => placementId(placement) === objective?.target) as DeploymentPlacement;

				expect(place(target).faction).toBe(UnitFaction.ENEMY);
			});

			test("Every fighter can walk to every other", () => {
				const [first, ...rest] = units.filter((placement) => placement.spectator !== true);
				const reached = new Set(reachableTiles(grid, { column: first.column, row: first.row }, 10_000, new Set()).map((tile) => tileKey(tile.column, tile.row)));

				for (const placement of rest) {
					expect(reached.has(tileKey(placement.column, placement.row)), placementId(placement)).toBe(true);
				}
			});
		});
	}

	suite("The duel", () => {
		const dardan = placed("bellum-duel", "dardan-niveli");
		const hasan = placed("bellum-duel", "hasan-duel");
		const strike = (attacker: UnitData, weapon: UnitData["weapon"], defender: UnitData, ground: (typeof Terrain)[keyof typeof Terrain]) =>
			computeStrike({ attacker, attackerWeapon: weapon as NonNullable<UnitData["weapon"]>, defender, defenderWeapon: defender.weapon, defenderTerrain: ground, distance: weapon?.minRange ?? 1 });

		test("Dardan carries the wooden sword readied, three stones and one remedy, under their story names", () => {
			expect(dardan.inventory.map((entry) => [entry.id, entry.uses])).toStrictEqual([
				["bronze-sword", 45],
				["bronze-bow", 3],
				["vulnerary", 1]
			]);
			expect(dardan.weapon?.id ?? dardan.inventory[0].id).toBe("bronze-sword");
			expect(dardan.inventory[0].equipped).toBe(true);
			expect(dardan.inventory[1].weapon?.might).toBe(4);
			expect(dardan.inventory[0].name).not.toBe("Bronze Sword");
		});

		suite("The park", () => {
			const park = GridComponent.confinedTo(grid, sheet("bellum-duel").area ?? []);
			const inside = (column: number, row: number) => GridComponent.inPlay(park, column, row);

			test("Is the octagon inside the kerb, and everything else is out of play and shut", () => {
				expect(inside(15, 15)).toBe(true);
				expect(inside(14, 12)).toBe(true);
				expect(inside(12, 14)).toBe(true);
				expect(inside(13, 12)).toBe(false); // the corner beyond the bush
				expect(inside(11, 15)).toBe(false);
				expect(inside(15, 19)).toBe(false);
				expect(GridComponent.terrainAt(park, 13, 12)).toBe(Terrain.WALL);
				expect(GridComponent.terrainAt(park, 15, 11)).toBe(Terrain.WALL);
				expect(GridComponent.terrainAt(park, 14, 12)).toBe(Terrain.BUSH);
				expect(GridComponent.terrainAt(park, 15, 15)).toBe(Terrain.BUSH);
				expect(GridComponent.terrainAt(park, 15, 14)).toBe(Terrain.PLAIN);
			});

			test("Nobody can walk out of it, however far they go", () => {
				const reach = reachableTiles(park, { column: 13, row: 15 }, 10_000, new Set());

				expect(reach.length).toBeGreaterThan(20);
				expect(reach.every((tile) => inside(tile.column, tile.row))).toBe(true);
			});

			test("Not even a reach overlay shows beyond it", () => {
				const reach = reachableTiles(park, { column: 13, row: 15 }, dardan.stats.movement, new Set());

				expect(attackableTiles(park, reach, 1, 3).every((tile) => inside(tile.column, tile.row))).toBe(true);
			});

			test("The duellists stand inside it, and the friends watch from beyond the trees", () => {
				for (const placement of sheet("bellum-duel").units) {
					expect(inside(placement.column, placement.row), placementId(placement)).toBe(placement.spectator !== true);
				}
			});

			test("Dardan can reach a bush on the first turn, and throw from it", () => {
				const reach = reachableTiles(park, { column: 13, row: 15 }, dardan.stats.movement, new Set());

				expect(reach.some((tile) => tile.column === 12 && tile.row === 14)).toBe(true);
				expect(reach.some((tile) => tile.column === 15 && tile.row === 15)).toBe(true); // the one between the two
				expect(dardan.inventory[1].weapon?.maxRange).toBe(3);
			});
		});

		test("Hasan hits harder and takes as much; Dardan is quicker - and the fight can be won in a few turns", () => {
			expect(hasan.stats.hp).toBeGreaterThanOrEqual(dardan.stats.hp);
			expect(hasan.stats.strength).toBeGreaterThan(dardan.stats.strength);
			expect(dardan.stats.speed).toBeGreaterThan(hasan.stats.speed);

			const stone = strike(dardan, dardan.inventory[1].weapon, hasan, Terrain.PLAIN);
			const wood = strike(dardan, dardan.inventory[0].weapon, hasan, Terrain.PLAIN);
			const inBush = strike(hasan, hasan.weapon, dardan, Terrain.BUSH);
			const onGrass = strike(hasan, hasan.weapon, dardan, Terrain.PLAIN);

			expect(stone).toMatchObject({ damage: 5, hit: 90 });
			expect(wood).toMatchObject({ damage: 4, hit: 100 });
			expect(onGrass).toMatchObject({ damage: 5, hit: 91 });
			expect(inBush).toMatchObject({ damage: 4, hit: 71 });

			// Three stones and a tap fell him, and four of his hits in a bush do not fell Dardan.
			expect(3 * stone.damage + wood.damage).toBeGreaterThanOrEqual(hasan.stats.hp);
			expect(4 * inBush.damage).toBeLessThan(dardan.stats.hp);
			// The remedy gives back more than two of his hits take in a bush, and as much as two on the grass.
			expect(dardan.inventory[2].item?.heal).toBe(2 * onGrass.damage);
		});
	});

	suite("The brawl", () => {
		suite("The market", () => {
			const market = GridComponent.confinedTo(grid, sheet("bellum-brawl").area ?? []);
			const inside = (column: number, row: number) => GridComponent.inPlay(market, column, row);

			test("Is the seventeen tiles square around the park, and everything else is out of play and shut", () => {
				expect(inside(7, 7)).toBe(true);
				expect(inside(23, 23)).toBe(true);
				expect(inside(6, 15)).toBe(false);
				expect(inside(24, 15)).toBe(false);
				expect(inside(15, 6)).toBe(false);
				expect(inside(15, 24)).toBe(false);
				expect(GridComponent.terrainAt(market, 15, 6)).toBe(Terrain.WALL);
			});

			test("Both armies stand inside it, and every fighter can walk to every other without leaving it", () => {
				const [first, ...rest] = sheet("bellum-brawl").units;
				const reach = reachableTiles(market, { column: first.column, row: first.row }, 10_000, new Set());
				const reached = new Set(reach.map((tile) => tileKey(tile.column, tile.row)));

				expect(reach.every((tile) => inside(tile.column, tile.row))).toBe(true);

				for (const placement of [first, ...rest]) {
					expect(inside(placement.column, placement.row), placementId(placement)).toBe(true);
					expect(reached.has(tileKey(placement.column, placement.row)), placementId(placement)).toBe(true);
				}
			});
		});

		test("The enemy's weapons are the level's: slats and sticks, the stones and the leader's plank", () => {
			const weaponOf = (id: string) => placed("bellum-brawl", id).weapon?.type;

			expect(weaponOf("older-child-1")).toBe("lance");
			expect(weaponOf("older-child-2")).toBe("lance");
			expect(weaponOf("older-child-3")).toBe("sword");
			expect(weaponOf("older-child-4")).toBe("sword");
			expect(weaponOf("stone-girl")).toBe("bow");
			expect(weaponOf("blond-leader")).toBe("axe");
			expect(placed("bellum-brawl", "blond-leader")).toMatchObject({ level: 2, stats: expect.objectContaining({ hp: 20, strength: 6, speed: 6, defense: 5 }) });
		});

		test("The orphans bring five kinds of weapon, and everyone who strikes up close has a target to go for", () => {
			const orphan = (id: string) => placed("bellum-brawl", id);
			const against = (id: string, enemy: string) => weaponTriangle(orphan(id).weapon!.type, orphan(enemy).weapon!.type);

			expect(["dardan-niveli", "hasan-eyletmez", "maksimo-auditore", "ivan-grussinskin", "lina-yukari", "leona-kaori"].map((id) => orphan(id).weapon?.id)).toStrictEqual([
				"bronze-sword",
				"bronze-axe",
				"bronze-bow",
				"bronze-lance",
				"bronze-battle-staff",
				"soothe"
			]);
			expect(against("dardan-niveli", "blond-leader")).toBe("advantage");
			expect(against("hasan-eyletmez", "older-child-1")).toBe("advantage");
			expect(against("hasan-eyletmez", "older-child-3")).toBe("disadvantage");
			expect(against("ivan-grussinskin", "older-child-3")).toBe("advantage");
			expect(against("ivan-grussinskin", "blond-leader")).toBe("disadvantage");
			expect(against("lina-yukari", "older-child-1")).toBe("advantage");
		});

		test("Hasan can choose: the pan he picked up against the sticks, the wooden sword of the duel against the plank", () => {
			const hasan = placed("bellum-brawl", "hasan-eyletmez");
			const [pan, sword] = hasan.inventory;
			const against = (weapon: typeof pan, enemy: string) => weaponTriangle(weapon.weapon!.type, placed("bellum-brawl", enemy).weapon!.type);

			expect(hasan.inventory).toHaveLength(2);
			expect(pan.equipped).toBe(true);
			expect(sword.name).toBe(placed("bellum-duel", "hasan-duel").weapon?.name);
			expect([against(pan, "older-child-1"), against(sword, "older-child-1")]).toStrictEqual(["advantage", "disadvantage"]);
			expect([against(pan, "older-child-3"), against(sword, "older-child-3")]).toStrictEqual(["disadvantage", "neutral"]);
			expect([against(pan, "blond-leader"), against(sword, "blond-leader")]).toStrictEqual(["neutral", "advantage"]);
		});

		test("The leader holds his post through turn 2 and charges from turn 3", () => {
			const leader = sheet("bellum-brawl").units.find((placement) => placement.id === "blond-leader") as DeploymentPlacement;

			expect(leader.behaviour).toBe("hold");
			expect(behaviourOnTurn(EnemyBehaviour.HOLD, leader.chargeFromTurn as number, 2)).toBe(EnemyBehaviour.HOLD);
			expect(behaviourOnTurn(EnemyBehaviour.HOLD, leader.chargeFromTurn as number, 3)).toBe(EnemyBehaviour.CHARGE);
			expect(behaviourOnTurn(EnemyBehaviour.HOLD, 0, 99)).toBe(EnemyBehaviour.HOLD);
		});

		test("Those who watch the duel stand as in the scene before it: empty hands, eyes on the fight", () => {
			const scene = sceneOf(ServiceRegistry.get<AssetStorage>(AssetStorage), "bellum-duel", SceneKind.OPENING);

			for (const placement of sheet("bellum-duel").units.filter(({ spectator }) => spectator === true)) {
				const unit = placed("bellum-duel", placementId(placement));
				const actor = scene?.cast.find(({ unit: id }) => id === placement.unit);

				expect(unit).toMatchObject({ weapon: null, inventory: [], facing: actor?.facing });
				expect([placement.column, placement.row]).toStrictEqual(actor?.at);
			}
		});

		test("A placement's name goes on the map in the player's language, and the weapon goes under it", () => {
			const stones = placed("bellum-brawl", "stone-girl");

			expect(["Reiches Mädchen", "Rich Girl"]).toContain(stones.name);
			expect(stones.weapon?.name).toBe(stones.inventory[0].name);
		});
	});

	suite("The soldier", () => {
		const orphanage = parseTileMapDocument(assets.getJson<TileMapDocument>("map-bellum-orphanage-war"));
		const yard = GridComponent.confinedTo(GridComponent.fromTileMap(orphanage, 32), sheet("bellum-soldier").area ?? []);
		const inside = (column: number, row: number) => GridComponent.inPlay(yard, column, row);
		const { units } = sheet("bellum-soldier");

		test("The yard is laid out tile by tile as it was balanced", () => {
			// prettier-ignore
			expect(sketch(yard, 8, 2, 15, 11)).toStrictEqual([
				"..f#f#f#f#f#f..",
				"f............##",
				"f..###f#f#.....",
				".f#f###f####f.f",
				".f#########f#..",
				"f.#f###f#####..",
				"f.......bf....f",
				".fff.f....fffff",
				".fffwff.f.bfff.",
				"f.ffff.........",
				".f...f...f....."
			]);
		});

		test("The yard and its gate are in play, and the burning map around them is not", () => {
			expect(orphanage).toMatchObject({ columns: 31, rows: 17 });
			expect(inside(8, 2)).toBe(true);
			expect(inside(22, 12)).toBe(true);
			expect(inside(15, 13)).toBe(true); // the gate
			expect(inside(14, 13)).toBe(false); // the fence beside it
			expect(inside(15, 14)).toBe(false); // the road beyond
			expect(inside(7, 8)).toBe(false); // the wall
		});

		test("Fire shuts a tile whatever burns on it, and the well and the house are no ground either", () => {
			expect(GridComponent.terrainAt(yard, 15, 9)).toBe(Terrain.PLAIN);
			expect(GridComponent.terrainAt(yard, 16, 8)).toBe(Terrain.BUSH); // a bush that has not caught
			expect(GridComponent.terrainAt(yard, 17, 8)).toBe(Terrain.FIRE); // the one beside it has
			expect(GridComponent.terrainAt(yard, 14, 10)).toBe(Terrain.FIRE); // burning grass
			expect(GridComponent.terrainAt(yard, 14, 11)).toBe(Terrain.PLAIN); // the open way to the soldier's left
			expect(GridComponent.terrainAt(yard, 12, 10)).toBe(Terrain.WATER); // the well
			expect(GridComponent.terrainAt(yard, 15, 6)).toBe(Terrain.WALL); // the orphanage
			expect(GridComponent.terrainAt(yard, 15, 13)).toBe(Terrain.PLAIN);
		});

		test("The children stand before the house, the soldier before the gate, and they can walk to one another", () => {
			const soldier = units.find((placement) => placement.unit === "red-soldier") as DeploymentPlacement;
			const children = units.filter((placement) => placement !== soldier);
			const reach = reachableTiles(yard, { column: soldier.column, row: soldier.row }, 10_000, new Set());
			const reached = new Set(reach.map((tile) => tileKey(tile.column, tile.row)));

			expect(soldier).toMatchObject({ column: 15, row: 12 });
			expect(children).toHaveLength(6);
			expect(reach.every((tile) => inside(tile.column, tile.row))).toBe(true);
			expect(new Set(units.map((placement) => tileKey(placement.column, placement.row))).size).toBe(units.length);

			for (const child of children) {
				expect(place(child).faction, placementId(child)).toBe(UnitFaction.PLAYER);
				expect(reached.has(tileKey(child.column, child.row)), placementId(child)).toBe(true);
			}
		});

		test("Everyone carries the level's weapon, and Dardan can use his dagger", () => {
			const weaponOf = (id: string) => placed("bellum-soldier", id).weapon;

			expect(weaponOf("dardan-niveli")).toMatchObject({ id: "bronze-knife", type: "knife", might: 2, name: expect.stringMatching(/Rostiger Dolch|Rusty Dagger/) });

			// A fight entered on its own hands out what the children carry over from the brawl.
			const packOf = (scenario: string, id: string) => sheet(scenario).units.find((placement) => placementId(placement) === id)?.pack;

			for (const { unit } of units.filter((placement) => placement.unit !== "red-soldier")) {
				expect(packOf("bellum-soldier", unit), unit).toStrictEqual(packOf("bellum-brawl", unit));
			}
		});

		test("He never leaves the gate, and three children find room beside him while others throw from two tiles away", () => {
			const soldier = units.find((placement) => placement.unit === "red-soldier") as DeploymentPlacement;
			const start = units.find((placement) => placement.unit === "dardan-niveli") as DeploymentPlacement;
			const blocked = new Set([tileKey(soldier.column, soldier.row)]);
			const ground = reachableTiles(yard, { column: start.column, row: start.row }, 10_000, blocked);
			const at = (distance: number) => ground.filter((tile) => Math.abs(tile.column - soldier.column) + Math.abs(tile.row - soldier.row) === distance);

			expect(soldier.behaviour).toBe(EnemyBehaviour.HOLD);
			expect(soldier.chargeFromTurn).toBeUndefined();
			expect(at(1)).toHaveLength(3); // the fourth side is the gate behind him
			expect(at(2).length).toBeGreaterThanOrEqual(1);
		});

		test("He is a slow Armored Knight: no child is struck twice in one fight, and every child at full health survives one blow", () => {
			const soldier = placed("bellum-soldier", "red-soldier");
			const children = units.filter((placement) => placement.unit !== "red-soldier").map(place);

			expect(soldier).toMatchObject({ className: "armored-knight", weapon: expect.objectContaining({ id: "iron-lance" }), stats: expect.objectContaining({ speed: 6, movement: 4 }) });

			for (const child of children) {
				const blow = computeStrike({
					attacker: soldier,
					attackerWeapon: soldier.weapon as NonNullable<UnitData["weapon"]>,
					defender: child,
					defenderWeapon: child.weapon,
					defenderTerrain: Terrain.PLAIN,
					distance: 1
				});

				expect(doublesAt(soldier, soldier.weapon, attackSpeed(child, child.weapon)), child.id).toBe(false);
				expect(blow.damage, child.id).toBeLessThan(child.stats.hp);
			}
		});

		test("He is the boss: no child's blow counts for much, and his fell a child in two", () => {
			const soldier = placed("bellum-soldier", "red-soldier");
			const hasan = placed("bellum-soldier", "hasan-eyletmez");
			const lina = placed("bellum-soldier", "lina-yukari");
			const onGround = (attacker: UnitData, defender: UnitData) =>
				computeStrike({ attacker, attackerWeapon: attacker.weapon as NonNullable<UnitData["weapon"]>, defender, defenderWeapon: defender.weapon, defenderTerrain: Terrain.PLAIN, distance: 1 });

			expect(soldier).toMatchObject({ boss: true, level: 13, faction: UnitFaction.ENEMY, stats: expect.objectContaining({ hp: 27, strength: 11, defense: 9 }) });
			expect(onGround(hasan, soldier).damage).toBe(4); // the pan is an axe, his weapon a lance
			expect(onGround(lina, soldier).damage).toBe(0);
			expect(2 * onGround(soldier, lina).damage).toBeGreaterThanOrEqual(lina.stats.hp);
		});
	});

	test("Dardan and Hasan can talk in the duel, and every page has a speaker of the fight and both languages", () => {
		const [conversation] = parseConversations(assets.getJson<ConversationsDocument>("conversations-bellum-duel"));
		const fighters = sheet("bellum-duel").units.map(placementId);

		expect(conversationBetween([conversation], "dardan-niveli", "hasan-duel")).toBe(conversation);

		for (const page of conversation.pages) {
			expect(conversation.between).toContain(page.speaker);
			expect(fighters).toContain(page.speaker);
			expect(Object.keys(page.text).sort()).toStrictEqual(["de", "en"]);
		}
	});

	suite("Spectators", () => {
		test("Leave the fight's side altogether: neither army is up against them", () => {
			const leona = placed("bellum-duel", "leona-kaori");
			const unit = (data: UnitData) => ({ getComponent: () => ({ read: () => data }) }) as unknown as Entity;
			const units = [unit(leona), unit(placed("bellum-duel", "dardan-niveli")), unit(placed("bellum-duel", "hasan-duel"))];

			expect(leona.faction).toBe(UnitFaction.NEUTRAL);
			expect(enemiesOf(units, UnitFaction.ENEMY)).toHaveLength(1);
			expect(enemiesOf(units, UnitFaction.PLAYER)).toHaveLength(1);
		});
	});

	test("A pack with no entries, or a part-used item with no uses, is a mistake in the sheet", () => {
		const document = { format: "vigilans-deployment", version: 1, map: "market-square" };

		expect(() => parseDeployment({ ...document, units: [{ unit: "bandit", column: 1, row: 1, pack: [] }] })).toThrow(/pack/);
		expect(() => parseDeployment({ ...document, units: [{ unit: "bandit", column: 1, row: 1, pack: [{ item: "bronze-bow", uses: 0 }] }] })).toThrow(/uses/);
		expect(() => parseDeployment({ ...document, units: [{ unit: "bandit", column: 1, row: 1, adds: [] }] })).toThrow(/pack/);
	});
});
