import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { TextAlign } from "@/core/graphics/styles/text/TextAlign";
import { Dimension } from "@/core/math/geometry/Dimension";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { clamp01 } from "@/core/math/utils/Clamp";
import { localizedText } from "@/core/i18n/LocalizedText";
import { ActorData } from "@/game/cutscene/components/CutsceneComponent";
import { SpokenStep } from "@/game/cutscene/content/Cutscenes";
import { exchangeLook } from "@/game/cutscene/view/ExchangeEffect";
import { EXCHANGE_MS, HOP_MS, SKIP_HOLD_MS, walkProgress } from "@/game/cutscene/rules/Staging";
import { MapTheme } from "@/game/map/view/MapTheme";
import { walkPoint } from "@/game/movement/view/PathWalk";
import { NO_PORTRAIT } from "@/game/ui/components/DialogComponent";
import { DialogRequest } from "@/game/ui/states/DialogState";
import { dialogBox, DialogSide } from "@/game/ui/view/UILayout";
import { drawText } from "@/game/ui/view/UIPanel";
import { UITheme } from "@/game/ui/view/UITheme";
import { facingPose, UnitPose, walkingPose } from "@/game/units/view/UnitPose";

/** What the textbox of a scene is called. */
export const CUTSCENE_DIALOG = "cutscene";

/** i18n key of the line that says how to skip. */
export const CUTSCENE_SKIP_KEY = "cutscene.skip";

export const CutsceneTheme = {
	curtain: Color.hex("#05060c"),
	skipFont: { ...UITheme.badge, size: "24px" },
	skip: UITheme.menuItem,
	skipOutline: Color.hex("#05060c"),
	skipBar: Color.hex("#f2cf7a"),
	/** From the top right corner of the screen to the line, in pixels. */
	skipInset: 18,
	skipBarWidth: 160,
	/** Pixels a figure leaves the ground by. */
	hopHeight: 9,
	/** Pixels a shaking figure is thrown to either side by. */
	trembleWidth: 2
} as const;

/** Where a figure is, in tiles, between two of them while it walks. */
export function actorTile(actor: ActorData): { column: number; row: number } {
	if (actor.exchange.length > 0) {
		return actor.exchange[exchangeLook(actor.exchanged / EXCHANGE_MS).arrived ? 1 : 0];
	}

	return actor.path.length === 0 ? { column: actor.column, row: actor.row } : walkPoint(actor.path, walkProgress(actor));
}

/** Which picture of itself a figure shows. */
export function actorPose(actor: ActorData, time: number): UnitPose {
	if (actor.path.length === 0) {
		return facingPose(actor.facing, time);
	}

	const pose = walkingPose(actor.path, walkProgress(actor));

	return actor.gaze === "" ? pose : { ...facingPose(actor.gaze, time), step: pose.step };
}

/** Pixels a shaking figure is off its place, to one side and the other. */
export function trembleShift(trembling: number): number {
	return trembling <= 0 ? 0 : Math.round(Math.sin(trembling / 11) * CutsceneTheme.trembleWidth);
}

/** Pixels a figure is off the ground. */
export function hopRise(hopping: number): number {
	return hopping <= 0 ? 0 : Math.round(Math.sin(((hopping % HOP_MS) / HOP_MS) * Math.PI) * CutsceneTheme.hopHeight);
}

/** The textbox for lines that follow each other. It stands where it covers fewer figures and never the speaker, at the bottom if that makes no difference. */
export function sceneDialog(lines: readonly SpokenStep[], actors: readonly ActorData[], focusRow: number, viewport: Dimension, locale: string, fallbackLocale: string): DialogRequest {
	const top = dialogBox(viewport, DialogSide.TOP);
	const topEnd = top.getPosition().y + top.getHeight();
	const bottomStart = dialogBox(viewport).getPosition().y;
	const speakers = lines.map((line) => (line.type === "say" ? actors.find(({ id }) => id === line.speaker) : undefined));
	const footOf = ({ row }: ActorData) => viewport.height / 2 + (row - focusRow + 0.5) * MapTheme.cellSize;
	const sideFor = (speaker: ActorData | undefined): DialogSide => {
		// A speaker counts for more than everybody else together.
		const weigh = (hides: (foot: number) => boolean) => actors.reduce((sum, actor) => (hides(footOf(actor)) ? sum + (actor === speaker ? actors.length : actor.hidden ? 0 : 1) : sum), 0);

		return weigh((foot) => foot - MapTheme.cellSize < topEnd) < weigh((foot) => foot > bottomStart) ? DialogSide.TOP : DialogSide.BOTTOM;
	};

	return {
		id: CUTSCENE_DIALOG,
		pages: lines.map((line) => localizedText(line.text, locale, fallbackLocale)),
		speakers: speakers.map((speaker) => speaker?.calledBy ?? ""),
		portraits: speakers.map((speaker) => (speaker === undefined ? NO_PORTRAIT : { sprite: speaker.sprite, className: speaker.className, faction: speaker.faction })),
		sides: speakers.map(sideFor)
	};
}

/** How to skip, in the top right corner, and how long it has been held. */
export function drawSkipHint(graphics: Graphics, text: string, viewport: Dimension, held: number): void {
	const { skipInset: inset, skipBarWidth } = CutsceneTheme;
	const right = viewport.width - inset;

	for (const [x, y] of [
		[-1, 0],
		[1, 0],
		[0, -1],
		[0, 1]
	]) {
		drawText(graphics, text, right + x, inset + y, { font: CutsceneTheme.skipFont, color: CutsceneTheme.skipOutline, align: TextAlign.RIGHT });
	}

	drawText(graphics, text, right, inset, { font: CutsceneTheme.skipFont, color: CutsceneTheme.skip, align: TextAlign.RIGHT });

	const width = Math.round(skipBarWidth * clamp01(held / SKIP_HOLD_MS));

	if (width > 0) {
		graphics.fillColor(CutsceneTheme.skipBar).fillRectangle(new Rectangle(right - width, inset + 13, width, 3));
	}
}
