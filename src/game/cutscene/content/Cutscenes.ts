import { GameError } from "@/core/GameError";
import { AssetStorage } from "@/core/assets/AssetStorage";
import { LocalizedText } from "@/core/i18n/LocalizedText";
import { scenarioAsset } from "@/game/map/content/Scenario";
import { MusicId } from "@/game/sound/content/Music";
import { SoundId } from "@/game/sound/content/Sounds";
import { UnitFaction } from "@/game/units/components/UnitComponent";
import { Facing } from "@/game/units/content/Facing";
import { assertWeaponType, WeaponType } from "@/game/units/content/UnitCatalog";

/**
 * The scenes of a scenario, authored in
 * `src/assets/data/cutscenes/<scenario>.cutscenes.json`. A scene has a cast -
 * figures of its own, which are not the battle's units - and steps that are
 * played one after another. A scenario without a document has no scenes.
 */

/** When a scene is played: before the first turn, after a victory, or in place of the banner of a victory or a defeat. */
export type SceneKind = (typeof SceneKind)[keyof typeof SceneKind];

export const SceneKind = {
	OPENING: "opening",
	CLOSING: "closing",
	TAKEOVER: "takeover",
	DEFEAT: "defeat"
} as const;

/** A tile, as `[column, row]`. */
export type Tile = [number, number];

/** A figure of the scene, and where it stands as the scene begins. */
export interface CastMember {
	/** What the steps call it. */
	id: string;
	/** The unit sheet its name, looks and class come from. Left out for somebody who is never a unit; then it has a `name`. */
	unit?: string;
	/** Replaces the sheet's name above the textbox. */
	name?: LocalizedText;
	/** Replaces the sheet's `sprite`. Without either it is only a voice: it has a name and no face. */
	sprite?: string;
	side?: UnitFaction;
	/** What it holds; nothing when left out. */
	weapon?: WeaponType;
	at: Tile;
	facing: Facing;
	/** Not on the map until a `show` step. */
	hidden?: boolean;
}

/** Said by a figure, its name above the box. */
export interface SayStep {
	type: "say";
	speaker: string;
	text: LocalizedText;
}

/** A line of narration, with nobody's name above it. */
export interface NarrateStep {
	type: "narrate";
	text: LocalizedText;
}

/** Walks in straight lines from corner to corner. */
export interface WalkStep {
	type: "walk";
	actor: string;
	to: Tile[];
	/** Milliseconds per tile, [[WALK_PACE]] when left out. */
	pace?: number;
	/** Keeps looking this way while walking: a step back. */
	facing?: Facing;
}

export interface FaceStep {
	type: "face";
	actors: string[];
	facing: Facing;
}

/** A little jump: cheering, laughing, a start. */
export interface HopStep {
	type: "hop";
	actors: string[];
	/** How often, once when left out. */
	times?: number;
}

export interface ShowStep {
	type: "show";
	actors: string[];
	/** False takes them off the map. */
	shown: boolean;
}

/** Knocks figures to the ground, or has them get up. */
export interface LieStep {
	type: "lie";
	actors: string[];
	/** False gets them up again. */
	lying: boolean;
}

/** Puts something into a figure's hand, or nothing. */
export interface ArmStep {
	type: "arm";
	actor: string;
	weapon: WeaponType | "";
}

/** Turns the view to a tile. The steps go on meanwhile. */
export interface CameraStep {
	type: "camera";
	at: Tile;
	cut?: boolean;
}

/** To black and back, over so many milliseconds. */
export interface FadeStep {
	type: "fade";
	to: "black" | "clear";
	duration: number;
}

/** Bathes the scene in a colour over so many milliseconds, or takes the colour away when "". */
export interface TintStep {
	type: "tint";
	/** As `#rrggbb`. The scene is multiplied by it, so white changes nothing. */
	color: string;
	duration: number;
}

/** Two figures trade places in a light of their own: each takes the other's tile and the way it looked. */
export interface ExchangeStep {
	type: "exchange";
	actors: [string, string];
}

/** Figures shake with what they feel, for so many milliseconds. The next step does not wait for it. */
export interface TrembleStep {
	type: "tremble";
	actors: string[];
	duration: number;
}

/** The ground trembles. The steps go on meanwhile. */
export interface ShakeStep {
	type: "shake";
	duration: number;
}

/** Shows another place, as the asset `map-<map>`, or the battle's own map again when "". The view cuts there. Mostly done in the dark. */
export interface MapStep {
	type: "map";
	map: string;
	at: Tile;
}

/** Puts a figure onto a tile, without a walk. */
export interface PlaceStep {
	type: "place";
	actor: string;
	at: Tile;
	facing: Facing;
}

export interface WaitStep {
	type: "wait";
	duration: number;
}

/** Plays a song, or lets the one playing fade out. */
export interface MusicStep {
	type: "music";
	song: MusicId | "";
	/** Seconds into the song it begins at. */
	from?: number;
}

export interface SoundStep {
	type: "sound";
	sound: SoundId;
}

/** Several steps at once; the scene goes on when the longest is over. Nothing is said in them. */
export interface TogetherStep {
	type: "together";
	steps: SilentStep[];
}

export type SpokenStep = SayStep | NarrateStep;
export type SilentStep =
	WalkStep | FaceStep | HopStep | ShowStep | LieStep | ArmStep | CameraStep | FadeStep | TintStep | ExchangeStep | TrembleStep | ShakeStep | MapStep | PlaceStep | WaitStep | MusicStep | SoundStep;
export type CutsceneStep = SpokenStep | SilentStep | TogetherStep;

export interface CutsceneScript {
	/** The tile the view begins on. */
	camera: Tile;
	cast: CastMember[];
	steps: CutsceneStep[];
}

export interface CutscenesDocument {
	format: "vigilans-cutscenes";
	version: 1;
	scenes: Partial<Record<SceneKind, CutsceneScript>>;
}

/** Milliseconds a figure takes for a tile unless its step says otherwise. */
export const WALK_PACE = 200;

/** Whether the step is a page of the textbox. */
export function isSpoken(step: CutsceneStep): step is SpokenStep {
	return step.type === "say" || step.type === "narrate";
}

/** Asset id of a scenario's scenes. */
export function cutscenesAsset(scenario: string): string {
	return scenarioAsset("cutscenes", scenario);
}

/** The scene a scenario has for this moment, or null. A document that cannot be read counts as none: the battle goes on without it. */
export function sceneOf(assets: AssetStorage, scenario: string, kind: SceneKind): CutsceneScript | null {
	const asset = cutscenesAsset(scenario);

	if (!assets.hasJson(asset)) {
		return null;
	}

	try {
		return parseCutscenes(assets.getJson<CutscenesDocument>(asset)).scenes[kind] ?? null;
	} catch (error) {
		console.error(`Cutscenes "${asset}" could not be read:`, error);
		return null;
	}
}

/** Checks a document for what would otherwise only show up in the middle of a scene. */
export function parseCutscenes(document: CutscenesDocument): CutscenesDocument {
	if (document.format !== "vigilans-cutscenes" || document.version !== 1) {
		throw new GameError(`Cutscene sheet is "${document.format}" version ${document.version}, expected "vigilans-cutscenes" version 1`);
	}

	for (const [kind, scene] of Object.entries(document.scenes)) {
		if (!contains(SceneKind, kind)) {
			throw new GameError(`There is no scene called "${kind}"`);
		}

		checkScene(kind, scene);
	}

	return document;
}

function checkScene(kind: string, { camera, cast, steps }: CutsceneScript): void {
	const ids = cast.map(({ id }) => id);

	if (new Set(ids).size !== ids.length) {
		throw new GameError(`Two figures of the scene "${kind}" share an id`);
	}

	if (steps.length === 0 || !isTile(camera) || !cast.every((member) => isTile(member.at) && contains(Facing, member.facing))) {
		throw new GameError(`The scene "${kind}" needs steps, a tile for the view, and a tile and a facing for everybody in it`);
	}

	for (const member of cast) {
		if (member.unit === undefined && Object.keys(member.name ?? {}).length === 0) {
			throw new GameError(`"${member.id}" in the scene "${kind}" has neither a unit sheet nor a name`);
		}

		if (member.weapon !== undefined) {
			assertWeaponType(member.weapon, `The scene "${kind}"`);
		}
	}

	for (const [index, step] of steps.entries()) {
		const problem = problemOf(step, ids);

		if (problem !== null) {
			throw new GameError(`Step ${index} of the scene "${kind}" ${problem}`);
		}
	}
}

/** What is wrong with a step, or null. */
function problemOf(step: CutsceneStep, cast: readonly string[]): string | null {
	const missing = actorsOf(step).find((actor) => !cast.includes(actor));

	if (missing !== undefined) {
		return `names "${missing}", who is not in it`;
	}

	switch (step.type) {
		case "say":
		case "narrate":
			return Object.keys(step.text ?? {}).length > 0 ? null : "has no text";
		case "walk":
			return step.to.length > 0 && step.to.every(isTile) && (step.pace === undefined || step.pace > 0) ? null : "walks nowhere";
		case "face":
			return contains(Facing, step.facing) ? null : `faces "${step.facing}"`;
		case "camera":
			return isTile(step.at) ? null : "has no tile to look at";
		case "map":
			return typeof step.map === "string" && isTile(step.at) ? null : "shows no place, or has no tile to look at";
		case "place":
			return isTile(step.at) && contains(Facing, step.facing) ? null : "puts somebody nowhere";
		case "fade":
			return (step.to === "black" || step.to === "clear") && step.duration >= 0 ? null : "fades to nothing";
		case "tint":
			return (step.color === "" || /^#[0-9a-f]{6}$/i.test(step.color)) && step.duration >= 0 ? null : `has no colour "${step.color}"`;
		case "exchange":
			return step.actors.length === 2 && step.actors[0] !== step.actors[1] ? null : "takes two";
		case "tremble":
		case "shake":
		case "wait":
			return step.duration >= 0 ? null : "has no duration";
		case "music":
			return (step.song === "" || contains(MusicId, step.song)) && (step.from === undefined || step.from >= 0) ? null : `plays the unknown song "${step.song}"`;
		case "sound":
			return contains(SoundId, step.sound) ? null : `plays the unknown sound "${step.sound}"`;
		case "together":
			return step.steps.map((inner) => (isSpoken(inner) ? "speaks inside a together" : problemOf(inner, cast))).find((problem) => problem !== null) ?? null;
		case "arm":
			if (step.weapon !== "") {
				assertWeaponType(step.weapon, "A cutscene");
			}
			return null;
		case "hop":
		case "show":
		case "lie":
			return null;
		default:
			return `is of the unknown type "${(step as { type: string }).type}"`;
	}
}

function actorsOf(step: CutsceneStep): string[] {
	if ("actors" in step) {
		return step.actors;
	}

	if ("actor" in step) {
		return [step.actor];
	}

	return "speaker" in step ? [step.speaker] : [];
}

function isTile(tile: unknown): tile is Tile {
	return Array.isArray(tile) && tile.length === 2 && tile.every(Number.isInteger);
}

function contains(values: Record<string, string>, value: string): boolean {
	return Object.values(values).includes(value);
}
