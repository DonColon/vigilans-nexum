import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { TextAlign } from "@/core/graphics/styles/text/TextAlign";
import { Dimension } from "@/core/math/geometry/Dimension";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { clamp01 } from "@/core/math/utils/Clamp";
import { drawStartPicture, startPromptAlpha } from "@/game/campaign/view/StartScreen";
import { TitleTheme } from "@/game/campaign/view/TitleScreen";
import { PhaseBannerTheme } from "@/game/turn/view/PhaseBanner";
import { drawText } from "@/game/ui/view/UIPanel";
import { UITheme } from "@/game/ui/view/UITheme";

/**
 * The chapter card's clock and look: the night sky and the emblem of the start
 * screen, and under them the chapter's number and its title. They come in one
 * after the other - the number, the title letter by letter, a gold line that
 * opens under it - and then the card is held until the player presses. Like
 * the outcome banner it only takes the press once it has been up long enough
 * to be read.
 */

/** i18n key of the small line, with the chapter's number. */
export const CHAPTER_LABEL_KEY = "campaign.chapter";

/** i18n key of the line under the title, once the card takes a press. */
export const CHAPTER_BEGIN_KEY = "campaign.begin";

/** Milliseconds the card takes to come out of the dark. */
export const CHAPTER_FADE_IN = 400;

/** Milliseconds the card has to be up before a press is taken - the press that chose the save slot does not skip it. */
export const CHAPTER_HOLD_MS = 1200;

/** How far in the card is at `now` milliseconds: 0 (black) to 1 (fully shown). */
export function chapterCardAlpha(now: number): number {
	return clamp01(now / CHAPTER_FADE_IN);
}

/** Whether a press at `now` milliseconds in is taken. */
export function chapterCardAcceptsPress(now: number): boolean {
	return now >= CHAPTER_HOLD_MS;
}

export const ChapterCardTheme = {
	labelFont: PhaseBannerTheme.labelFont,
	label: PhaseBannerTheme.label,
	titleFont: PhaseBannerTheme.titleFont,
	title: UITheme.panelEdge,
	beginFont: PhaseBannerTheme.labelFont,
	begin: UITheme.menuItem,
	line: Color.hex("#f2cf7a"),
	/** Centre lines of the texts and of the gold line, as shares of the screen's height: all under the emblem. */
	labelY: 0.69,
	titleY: 0.77,
	lineY: 0.835,
	beginY: 0.91,
	/** When each of them begins to come in, in milliseconds, and how long it takes. */
	labelAt: 250,
	titleAt: 500,
	lineAt: 900,
	inTime: 450,
	/** Milliseconds from one letter to the next, and the most the whole title may be spread over. */
	letterStep: 40,
	lettersSpread: 700,
	/** Pixels a text rises by while it comes in. */
	rise: 18,
	/** How far the gold line reaches beyond the title on either side. */
	lineReach: 48
} as const;

/** How far in something is that begins at `start`: quick at first, then settling. 0 to 1. */
export function comingIn(now: number, start: number): number {
	return 1 - (1 - clamp01((now - start) / ChapterCardTheme.inTime)) ** 3;
}

/** When the letter at `index` of a title this long begins to come in. */
export function letterStart(index: number, length: number): number {
	const step = Math.min(ChapterCardTheme.letterStep, ChapterCardTheme.lettersSpread / Math.max(1, length));

	return ChapterCardTheme.titleAt + index * step;
}

/** What the card says, in the player's language. */
export interface ChapterCardText {
	label: string;
	title: string;
	begin: string;
}

/** Draws the card as it stands `elapsed` milliseconds after it went up. Without the emblem's sheet there is only the sky behind the words. */
export function drawChapterCard(graphics: Graphics, emblem: CanvasImageSource | null, viewport: Dimension, text: ChapterCardText, elapsed: number): void {
	drawStartPicture(graphics, emblem, viewport, { clock: elapsed, progress: 100, elapsed });

	const centreX = Math.round(viewport.width / 2);
	const label = comingIn(elapsed, ChapterCardTheme.labelAt);

	graphics.alpha(label);
	drawText(graphics, text.label, centreX, Math.round(viewport.height * ChapterCardTheme.labelY + (1 - label) * ChapterCardTheme.rise), {
		font: ChapterCardTheme.labelFont,
		color: ChapterCardTheme.label,
		align: TextAlign.CENTER
	});

	const width = drawLetters(graphics, text.title, centreX, Math.round(viewport.height * ChapterCardTheme.titleY), elapsed);

	drawLine(graphics, centreX, Math.round(viewport.height * ChapterCardTheme.lineY), width / 2 + ChapterCardTheme.lineReach, comingIn(elapsed, ChapterCardTheme.lineAt));

	if (chapterCardAcceptsPress(elapsed)) {
		const since = elapsed - CHAPTER_HOLD_MS;

		graphics.alpha(comingIn(elapsed, CHAPTER_HOLD_MS) * startPromptAlpha(since));
		drawText(graphics, text.begin, centreX, Math.round(viewport.height * ChapterCardTheme.beginY), {
			font: ChapterCardTheme.beginFont,
			color: ChapterCardTheme.begin,
			align: TextAlign.CENTER
		});
	}

	const dark = 1 - chapterCardAlpha(elapsed);

	if (dark > 0) {
		graphics
			.alpha(dark)
			.fillColor(TitleTheme.background)
			.fillRectangle(new Rectangle(0, 0, viewport.width, viewport.height));
	}

	graphics.alpha(1);
}

/** The title, each letter rising into its place a moment after the one before it. Returns how wide it is. */
function drawLetters(graphics: Graphics, title: string, centreX: number, y: number, elapsed: number): number {
	graphics.fontStyle(ChapterCardTheme.titleFont);

	const width = graphics.measureText(title).width;
	const letters = [...title];
	// Measured with all that stands before it, so a letter lands where the whole line would have it.
	const places = letters.map((_, index) => centreX - width / 2 + graphics.measureText(letters.slice(0, index).join("")).width);

	for (const [index, letter] of letters.entries()) {
		const shown = comingIn(elapsed, letterStart(index, letters.length));

		graphics.alpha(shown);
		drawText(graphics, letter, Math.round(places[index]), Math.round(y + (1 - shown) * ChapterCardTheme.rise), { font: ChapterCardTheme.titleFont, color: ChapterCardTheme.title });
	}

	return width;
}

/** The gold line under the title: it opens from the middle and goes out towards both ends. */
function drawLine(graphics: Graphics, centreX: number, y: number, reach: number, opened: number): void {
	const half = Math.round(reach * opened);

	if (half === 0) {
		return;
	}

	const gold = ChapterCardTheme.line;
	const gradient = graphics.createLinearGradient(centreX - half, 0, centreX + half, 0);

	gradient.addColorStop(0, "rgba(242, 207, 122, 0)");
	gradient.addColorStop(0.5, gold.asHEX());
	gradient.addColorStop(1, "rgba(242, 207, 122, 0)");
	graphics
		.alpha(opened)
		.fillGradient(gradient)
		.fillRectangle(new Rectangle(centreX - half, y, half * 2, 2));
}
