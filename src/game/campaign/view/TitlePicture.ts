import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Dimension } from "@/core/math/geometry/Dimension";
import { TitlePart, TitleSceneDocument } from "@/game/campaign/content/TitleScene";

/** How a part is shown at one moment: its cell on the sheet, its place in the picture and how solid it is. */
export interface TitlePose {
	cell: [number, number];
	x: number;
	y: number;
	alpha: number;
}

/** What a part without a pace is shown for - it has one cell, so any number does. */
const STILL_PACE = 1000;

/** A wave between 0 and 1 that is back where it was after `period`. */
function wave(clock: number, period: number): number {
	return 0.5 + 0.5 * Math.sin((2 * Math.PI * clock) / period);
}

/** The part at `now` milliseconds after the title came up, or null while it has not appeared. */
export function titlePose(part: TitlePart, now: number): TitlePose | null {
	const since = part.since ?? 0;

	if (now < since) {
		return null;
	}

	const clock = now + (part.offset ?? 0);
	const play = part.play ?? [0];
	const cell = part.cells[play[Math.floor(clock / (part.pace ?? STILL_PACE)) % play.length]];
	let [x, y] = part.at;
	let alpha = part.fade === undefined ? 1 : Math.min(1, (now - since) / part.fade);

	if (part.drift !== undefined) {
		const [speed, low, high] = part.drift;
		const way = high - low;
		const gone = (x - low + (speed * now) / 1000) % way;

		// The remainder keeps the sign of what was divided, and a part may move to the left.
		x = low + (gone < 0 ? gone + way : gone);
	}

	if (part.bob !== undefined) {
		y += part.bob[0] * Math.round(wave(clock, part.bob[1]));
	}

	if (part.pulse !== undefined) {
		const [period, low] = part.pulse;

		alpha *= low + (1 - low) * wave(clock, period);
	}

	return { cell, x, y, alpha };
}

/** Draws the title picture as it stands at `now`, enlarged to the width of the screen. The logo is left out where something else is read. */
export function drawTitlePicture(graphics: Graphics, sheet: CanvasImageSource, picture: TitleSceneDocument, viewport: Dimension, now: number, withLogo: boolean): void {
	const scale = viewport.width / picture.size[0];

	graphics.imageSmoothing();

	for (const part of withLogo ? [...picture.scene, ...picture.logo] : picture.scene) {
		const pose = titlePose(part, now);

		if (pose === null || pose.alpha === 0) {
			continue;
		}

		const [width, height] = part.size;

		graphics.alpha(pose.alpha);
		graphics.drawImage(sheet, pose.cell[0], pose.cell[1], width, height, Math.round(pose.x * scale), Math.round(pose.y * scale), width * scale, height * scale);
	}

	graphics.alpha(1);
}
