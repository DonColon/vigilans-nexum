import { Component } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";
import { SceneKind } from "@/game/cutscene/content/Cutscenes";
import { GridPositionData } from "@/game/map/components/GridPositionComponent";
import { UnitFaction } from "@/game/units/components/UnitComponent";
import { Facing } from "@/game/units/content/Facing";
import { WeaponType } from "@/game/units/content/UnitCatalog";

/** A figure of the scene as it stands right now. */
export interface ActorData extends JsonSchema {
	id: string;
	name: string;
	/** What the textbox calls it: the first name of somebody who has one. */
	calledBy: string;
	sprite: string;
	className: string;
	faction: UnitFaction;
	weapon: WeaponType | "";
	column: number;
	row: number;
	facing: Facing;
	hidden: boolean;
	/** On the ground, knocked down. */
	lying: boolean;
	/** The tiles of the walk it is on, the one it came from first; empty while it stands. */
	path: GridPositionData[];
	/** Milliseconds it has been walking, and takes per tile. */
	walked: number;
	pace: number;
	/** It looks this way while walking, or where it is going when "". */
	gaze: Facing | "";
	/** Milliseconds of hopping left. */
	hopping: number;
	/** Milliseconds of shaking left. */
	trembling: number;
	/** The tile it leaves and the one it takes while it trades places with somebody; empty otherwise. */
	exchange: GridPositionData[];
	/** Milliseconds since that began, and the way it looks afterwards. */
	exchanged: number;
	exchangeFacing: Facing;
}

export interface CutsceneData extends JsonSchema {
	scenario: string;
	scene: SceneKind;
	actors: ActorData[];
	/** The step that is played next. */
	index: number;
	/** Milliseconds until it is. */
	pause: number;
	/** The textbox is open on the steps before `index`. */
	talking: boolean;
	/** How black the screen is, 0 to 1, where that is going, and how much it changes per millisecond. */
	dark: number;
	darkTarget: number;
	darkSpeed: number;
	/** The colour the scene is bathed in, or "", how much of it there is, 0 to 1, where that is going, and how much it changes per millisecond. */
	tint: string;
	tinted: number;
	tintTarget: number;
	tintSpeed: number;
	/** The battle is still on screen and the curtain comes down over it; the scene begins behind it. */
	entering: boolean;
	/** The scene is over but for the curtain that comes down on it. */
	leaving: boolean;
	/** Milliseconds skip has been held. */
	skipHeld: number;
	/** Played or skipped to its end; it stays up until what follows it takes over. */
	over: boolean;
}

/** The scene being played: its figures, how far it has got, and the curtain. */
export class CutsceneComponent extends Component<CutsceneData> {
	public static readonly type = "cutscene";

	/** A scene at its first step. */
	public static opening(scenario: string, scene: SceneKind, actors: ActorData[]): CutsceneData {
		return {
			scenario,
			scene,
			actors,
			index: 0,
			pause: 0,
			talking: false,
			dark: 0,
			darkTarget: 0,
			darkSpeed: 0,
			tint: "",
			tinted: 0,
			tintTarget: 0,
			tintSpeed: 0,
			entering: false,
			leaving: false,
			skipHeld: 0,
			over: false
		};
	}
}
