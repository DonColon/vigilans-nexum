// What stands on a map, and what is wrong with a level. Nothing here touches the page.
import { isEnemyBehaviour } from "../../src/game/ai/content/Behaviours";
import { type CampaignDocument, parseCampaign } from "../../src/game/campaign/content/Campaigns";
import { type ChestDocument, type DoorDocument, type LocksDocument, parseLocks } from "../../src/game/locks/content/Locks";
import { isPassable } from "../../src/game/map/content/Terrain";
import { parseTileMapDocument, type TileMapDocument } from "../../src/game/map/content/TileMapFormat";
import { isWinCondition } from "../../src/game/objective/content/Objectives";
import { type DeploymentDocument, type DeploymentPlacement, type DeploymentSlot, parseDeployment, placementId } from "../../src/game/units/content/Deployments";
import { bodyOf, isFigure } from "../../src/game/units/content/SpriteLayers";
import type { WeaponData } from "../../src/game/units/content/UnitCatalog";
import type { UnitDocument } from "../../src/game/units/content/UnitSheets";
import { type HouseDocument, type HousesDocument, parseHouses } from "../../src/game/visit/content/Houses";
import { messageOf } from "../soundboard/page";
import type { ModularArt, UnitLook } from "../unit-builder/compose";
import { parseSketch, type SketchDocument } from "./sketch";

/** The documents a level is made of, by the folder they are in, and the campaign that lists the levels. */
export interface Documents {
	campaign: CampaignDocument;
	maps: TileMapDocument;
	deployments: DeploymentDocument;
	houses: HousesDocument;
	locks: LocksDocument;
	sketches: SketchDocument;
}
export type Folder = keyof Documents;

export type Weapons = Record<string, Pick<WeaponData, "type" | "minRange" | "maxRange">>;

/** What the documents of a level refer to, by id. */
export interface Known {
	units: Record<string, UnitDocument>;
	weapons: Weapons;
	items: Record<string, unknown>;
}

export interface Problem {
	text: string;
	/** Whether the game refuses to load the level because of it. */
	blocks: boolean;
}

/** What each kind of thing is written down as. */
export interface ThingEntries {
	unit: DeploymentPlacement;
	slot: DeploymentSlot;
	house: HouseDocument;
	door: DoorDocument;
	chest: ChestDocument;
}
export type ThingKind = keyof ThingEntries;
export type ThingEntry = ThingEntries[ThingKind];
/** A thing on the map and its place in its list. */
export type Thing = { [K in ThingKind]: { kind: K; index: number; entry: ThingEntries[K] } }[ThingKind];
type Side = "player" | "enemy" | "neutral";

/** The things that have a place on a map: the document and the list they are in. */
export const THINGS: Record<ThingKind, { document: Exclude<Folder, "campaign" | "maps" | "sketches">; list: string }> = {
	unit: { document: "deployments", list: "units" },
	slot: { document: "deployments", list: "slots" },
	house: { document: "houses", list: "houses" },
	door: { document: "locks", list: "doors" },
	chest: { document: "locks", list: "chests" }
};

/** The list a kind of thing is in. Only the list of deploy tiles may be missing; `create` puts it in. */
export function entriesOf(kind: ThingKind, document: Documents[Folder], create = false): ThingEntry[] {
	const { list } = THINGS[kind];
	const lists = document as unknown as Record<string, ThingEntry[] | undefined>;
	if (create) lists[list] ??= [];
	return lists[list] ?? [];
}

/** The loaders of the game, by the folder of what they read. */
const PARSERS: { [F in Folder]: (document: Documents[F]) => unknown } = {
	campaign: parseCampaign,
	maps: parseTileMapDocument,
	deployments: parseDeployment,
	houses: parseHouses,
	locks: parseLocks,
	sketches: parseSketch
};

/** Why the game would refuse to load a document, or null. */
export function refusalOf<F extends Folder>(folder: F, document: Documents[F]): string | null {
	try {
		PARSERS[folder](document);
		return null;
	} catch (error) {
		return messageOf(error);
	}
}

/** The documents a new level begins with, by their paths: nobody on the map yet, won by defeating everyone. */
export function newLevel(battle: string, map: string): Record<string, unknown> {
	return {
		[`deployments/${battle}.deployment.json`]: { format: "vigilans-deployment", version: 1, map, objective: { win: "rout" }, units: [] },
		[`conversations/${battle}.conversations.json`]: { format: "vigilans-conversations", version: 1, conversations: [] },
		[`houses/${battle}.houses.json`]: { format: "vigilans-houses", version: 1, houses: [] },
		[`locks/${battle}.locks.json`]: { format: "vigilans-locks", version: 1, doors: [], chests: [] }
	};
}

/** An id that is not taken: the one wanted, or the same with a number. */
export function freeId(wanted: string, taken: string[]): string {
	if (!taken.includes(wanted)) return wanted;
	let number = 2;
	while (taken.includes(`${wanted}-${number}`)) number++;
	return `${wanted}-${number}`;
}

/** Which side a placed unit is on. */
export const sideOf = (placement: DeploymentPlacement, sheet?: UnitDocument): Side | undefined => (placement.spectator ? "neutral" : sheet?.faction);

/** The weapon a placed unit holds: the first it is given for the battle, else the one of its sheet. */
export function weaponOf({ adds = [], pack = [] }: DeploymentPlacement, sheet: UnitDocument, weapons: Weapons): Weapons[string] | null {
	const given = [...adds, ...pack].find(({ item }) => item in weapons)?.item;
	return weapons[given ?? sheet.weapon] ?? null;
}

const TEAMS: Record<Side, string> = { player: "blue", enemy: "red", neutral: "green" };

/** What a placed unit looks like: a finished figure, the layers it is put together from, or null for a plain token. */
export function looksOf(placement: DeploymentPlacement, sheet: UnitDocument, weapons: Weapons, modular: ModularArt): { figure: string } | UnitLook | null {
	const sprite = placement.sprite ?? sheet.sprite;
	if (!sprite) return null;
	if (isFigure(sprite)) return { figure: sprite };

	const body = bodyOf(modular, sprite, sheet.class);
	if (!body || !(sprite in modular.heads)) return null;
	return { head: sprite, body, weapon: weaponOf(placement, sheet, weapons)?.type ?? null, team: TEAMS[sideOf(placement, sheet) ?? "neutral"] };
}

/** Runs a loader of the game and turns what it throws into a problem. */
function read<D, P>(parse: (document: D) => P, document: D | undefined, problems: Problem[]): P | null {
	try {
		return document ? parse(document) : null;
	} catch (error) {
		problems.push({ text: messageOf(error), blocks: true });
		return null;
	}
}

/** The documents of one level. */
export interface Level {
	map: TileMapDocument;
	deployment?: DeploymentDocument;
	houses?: HousesDocument;
	locks?: LocksDocument;
}

/** What is wrong with a level. */
export function findProblems({ map, deployment, houses, locks }: Level, known: Known): Problem[] {
	const problems: Problem[] = [];
	const say = (text: string) => problems.push({ text, blocks: false });
	const parsed = read(parseTileMapDocument, map, problems);
	const sheet = read(parseDeployment, deployment, problems);
	const homes = read(parseHouses, houses, problems) ?? [];
	const { doors, chests } = read(parseLocks, locks, problems) ?? { doors: [], chests: [] };
	if (!parsed) return problems;

	const onMap = ({ column, row }: DeploymentSlot) => column >= 0 && row >= 0 && column < parsed.columns && row < parsed.rows;
	const canStand = (place: DeploymentSlot) => isPassable(parsed.terrain[place.row * parsed.columns + place.column]);
	const checkReward = (reward: string | undefined, id: string) => {
		if (reward && !(reward in known.weapons) && !(reward in known.items)) say(`${id} gives "${reward}", which is in no catalog`);
	};

	for (const thing of [...homes, ...doors, ...chests]) if (!onMap(thing)) say(`${thing.id} lies outside the map`);
	for (const { id, reward } of [...homes, ...chests]) checkReward(reward, id);
	for (const chest of chests) if (onMap(chest) && !canStand(chest)) say(`${chest.id} cannot be opened: nobody can stand on ${chest.column}, ${chest.row}`);
	if (!sheet) return problems;

	const { area = [], slots = [], units, objective } = sheet;
	const inPlay = ({ column, row }: DeploymentSlot) =>
		!area.length || area.some((part) => column >= part.column && row >= part.row && column < part.column + part.columns && row < part.row + part.rows);
	const taken = new Map<string, string>();
	const checkPlace = (place: DeploymentSlot, name: string, bystander = false) => {
		const key = `${place.column},${place.row}`;
		if (!onMap(place)) return say(`${name} stands outside the map`);
		if (!canStand(place)) say(`${name} stands on ${key}, where nobody can stand`);
		if (!bystander && !inPlay(place)) say(`${name} stands outside the battle area`);
		if (taken.has(key)) say(`${name} and ${taken.get(key)} share ${key}`);
		taken.set(key, name);
	};

	for (const placement of units) {
		const id = placementId(placement);
		if (!known.units[placement.unit]) say(`${id} has no sheet "${placement.unit}"`);
		if (placement.behaviour !== undefined && !isEnemyBehaviour(placement.behaviour)) say(`${id} has the unknown behaviour "${placement.behaviour}"`);
		for (const { item } of [...(placement.pack ?? []), ...(placement.adds ?? [])]) checkReward(item, id);
		checkPlace(placement, id, placement.spectator);
	}
	for (const slot of slots) checkPlace(slot, "A deploy tile");

	const stands = (side: Side) => units.some((placement) => sideOf(placement, known.units[placement.unit]) === side);
	if (!stands("player") && !slots.length) say("Nobody of the player's is on the map, and there is no deploy tile");
	if (!stands("enemy")) say("There is no enemy on the map");

	const ids = units.map(placementId);
	for (const id of [objective?.target, ...(objective?.protect ?? [])]) if (id && !ids.includes(id)) say(`The objective names ${id}, who is not on the map`);
	if (objective && !isWinCondition(objective.win)) say(`The objective has the unknown condition "${objective.win}"`);
	if (objective && ["defeat", "chain"].includes(objective.win) && !objective.target) say(`The objective ${objective.win} needs a target`);
	if (objective?.win === "seize") {
		const { column, row } = objective;
		if (column === undefined || row === undefined) say("The objective seize needs a tile");
		else if (!onMap({ column, row }) || !canStand({ column, row }) || !inPlay({ column, row })) say(`Nobody can reach the tile to seize, ${column}, ${row}`);
	}
	return problems;
}
