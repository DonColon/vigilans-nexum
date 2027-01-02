import { ActorData, CutsceneData } from "@/game/cutscene/components/CutsceneComponent";
import { CutsceneStep, isSpoken, SpokenStep, Tile, WALK_PACE, WalkStep } from "@/game/cutscene/content/Cutscenes";
import { GridPositionData } from "@/game/map/components/GridPositionComponent";
import { facingTowards } from "@/game/units/content/Facing";

/*
 * What the steps of a scene do to it. Every function takes the scene as it is
 * and returns it as it is afterwards; what leaves the scene - the textbox, the
 * camera, the music - is the system's.
 */

/** Milliseconds of one hop. */
export const HOP_MS = 320;

/** Milliseconds two figures take to trade places. */
export const EXCHANGE_MS = 1700;

/** Milliseconds the curtain takes between a battle and a scene, one way. */
export const CURTAIN_MS = 450;

/** Milliseconds the curtain stays down after a scene, in which the next one takes it over. */
export const CURTAIN_HOLD_MS = 60;

/** Milliseconds skip has to be held, so that a stray press does not cost the player the scene. */
export const SKIP_HOLD_MS = 600;

/** The tiles from a figure through every corner, one by one. A corner that is not in line is reached across first, then down. */
export function pathThrough(from: GridPositionData, corners: readonly Tile[]): GridPositionData[] {
	const path = [{ column: from.column, row: from.row }];

	for (const [column, row] of corners) {
		let at = path[path.length - 1];

		while (at.column !== column || at.row !== row) {
			at = at.column !== column ? { column: at.column + Math.sign(column - at.column), row: at.row } : { column, row: at.row + Math.sign(row - at.row) };
			path.push(at);
		}
	}

	return path;
}

/** How long a step keeps the next one waiting, in milliseconds. */
export function durationOf(step: CutsceneStep, actors: readonly ActorData[]): number {
	switch (step.type) {
		case "walk": {
			const actor = actors.find(({ id }) => id === step.actor);
			return actor === undefined ? 0 : (pathThrough(actor, step.to).length - 1) * (step.pace ?? WALK_PACE);
		}
		case "hop":
			return HOP_MS * (step.times ?? 1);
		case "exchange":
			return EXCHANGE_MS;
		case "fade":
		case "tint":
		case "wait":
			return step.duration;
		case "together":
			return Math.max(0, ...step.steps.map((inner) => durationOf(inner, actors)));
		default:
			return 0;
	}
}

/** The scene with a step begun: the figures it concerns are set going. */
export function begun(scene: CutsceneData, step: CutsceneStep): CutsceneData {
	const change = (ids: readonly string[], to: (actor: ActorData) => Partial<ActorData>): CutsceneData => ({
		...scene,
		actors: scene.actors.map((actor) => (ids.includes(actor.id) ? ({ ...actor, ...to(actor) } as ActorData) : actor))
	});

	switch (step.type) {
		case "walk":
			return change([step.actor], (actor) => walking(actor, step));
		case "place":
			return change([step.actor], () => ({ column: step.at[0], row: step.at[1], facing: step.facing, path: [], walked: 0 }));
		case "face":
			return change(step.actors, () => ({ facing: step.facing }));
		case "hop":
			return change(step.actors, () => ({ hopping: HOP_MS * (step.times ?? 1) }));
		case "show":
			return change(step.actors, () => ({ hidden: !step.shown }));
		case "lie":
			return change(step.actors, () => ({ lying: step.lying }));
		case "arm":
			return change([step.actor], () => ({ weapon: step.weapon }));
		case "fade":
			return fading(scene, step.to === "black" ? 1 : 0, step.duration);
		case "tint":
			return tinting(scene, step.color, step.duration);
		case "exchange":
			return change(step.actors, (actor) =>
				trading(
					actor,
					scene.actors.find(({ id }) => id !== actor.id && step.actors.includes(id))
				)
			);
		case "tremble":
			return change(step.actors, () => ({ trembling: step.duration }));
		case "together":
			return step.steps.reduce<CutsceneData>((staged, part) => begun(staged, part), scene);
		default:
			return scene;
	}
}

function walking(actor: ActorData, step: WalkStep): Partial<ActorData> {
	const path = pathThrough(actor, step.to);

	return path.length < 2 ? {} : { path, walked: 0, pace: step.pace ?? WALK_PACE, gaze: step.facing ?? "" };
}

function trading(actor: ActorData, other: ActorData | undefined): Partial<ActorData> {
	if (other === undefined) {
		return {};
	}

	const tiles = [actor, other].map(({ column, row }) => ({ column, row }));

	return { exchange: tiles, exchanged: 0, exchangeFacing: other.facing, path: [], walked: 0 };
}

function fading(scene: CutsceneData, target: number, duration: number): CutsceneData {
	return duration === 0 ? { ...scene, dark: target, darkTarget: target } : { ...scene, darkTarget: target, darkSpeed: 1 / duration };
}

/** A colour that goes keeps its name until it is gone. */
function tinting(scene: CutsceneData, color: string, duration: number): CutsceneData {
	const tintTarget = color === "" ? 0 : 1;
	const change = { tint: color === "" ? scene.tint : color, tintTarget };

	return duration === 0 ? { ...scene, ...change, tinted: tintTarget } : { ...scene, ...change, tintSpeed: 1 / duration };
}

function approached(value: number, target: number, change: number): number {
	return value < target ? Math.min(target, value + change) : Math.max(target, value - change);
}

/** The scene `elapsed` milliseconds later: walks, hops, the curtain and the colour go on by themselves, whatever is being said. */
export function aged(scene: CutsceneData, elapsed: number): CutsceneData {
	const dark = approached(scene.dark, scene.darkTarget, scene.darkSpeed * elapsed);
	const tinted = approached(scene.tinted, scene.tintTarget, scene.tintSpeed * elapsed);

	return { ...scene, dark, tinted, pause: Math.max(0, scene.pause - elapsed), actors: scene.actors.map((actor) => agedActor(actor, elapsed)) };
}

function agedActor(before: ActorData, elapsed: number): ActorData {
	const hopping = Math.max(0, before.hopping - elapsed);
	const actor = { ...before, trembling: Math.max(0, before.trembling - elapsed) };

	if (actor.exchange.length > 0) {
		const exchanged = actor.exchanged + elapsed;

		return exchanged < EXCHANGE_MS ? { ...actor, hopping, exchanged } : { ...actor, ...actor.exchange[1], facing: actor.exchangeFacing, hopping, exchange: [], exchanged: 0 };
	}

	if (actor.path.length === 0) {
		return { ...actor, hopping };
	}

	const walked = actor.walked + elapsed;
	const last = actor.path.length - 1;

	if (walked < last * actor.pace) {
		return { ...actor, hopping, walked };
	}

	const facing = actor.gaze === "" ? facingTowards(actor.path[last - 1], actor.path[last]) : actor.gaze;

	return { ...actor, ...actor.path[last], facing, hopping, path: [], walked: 0 };
}

/** How far along its walk a figure is, 0 to 1. */
export function walkProgress({ path, walked, pace }: ActorData): number {
	return path.length < 2 ? 1 : Math.min(1, walked / ((path.length - 1) * pace));
}

/** Whether a scene begins behind the curtain and lifts it itself: it goes black before anything takes time. */
export function opensDark(steps: readonly CutsceneStep[]): boolean {
	const first = steps.findIndex((step) => isSpoken(step) || durationOf(step, []) > 0 || (step.type === "fade" && step.to === "black"));
	const step = steps[first];

	return step?.type === "fade" && step.to === "black" && step.duration === 0;
}

/** The lines that follow each other from `index` on: they share one textbox. */
export function linesFrom(steps: readonly CutsceneStep[], index: number): SpokenStep[] {
	const lines: SpokenStep[] = [];

	for (let at = index; at < steps.length; at++) {
		const step = steps[at];

		if (!isSpoken(step)) {
			break;
		}

		lines.push(step);
	}

	return lines;
}
