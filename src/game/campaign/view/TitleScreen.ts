import { Color } from "@/core/graphics/color/Color";
import { Dimension } from "@/core/math/geometry/Dimension";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { MenuStyle } from "@/game/ui/components/MenuComponent";
import { DEFAULT_MENU_WIDTH, menuHeight } from "@/game/ui/view/UILayout";
import { UITheme } from "@/game/ui/view/UITheme";

/**
 * The title screen's look around its picture ([[drawTitlePicture]]): the
 * tagline on the ledge, and the menu over the roofs of the city, clear of the
 * knights. The menu itself is the UI feature's; this only says where it goes.
 */

/** `id` of the title menu, so `ui:menuConfirmed` can be told from any other menu's. */
export const TITLE_MENU_ID = "title";

/** Row ids of the title menu. */
export const TitleRow = {
	NEW_GAME: "new",
	CONTINUE: "continue",
	OPTIONS: "options"
} as const;

export type TitleRow = (typeof TitleRow)[keyof typeof TitleRow];

/** i18n keys of the title menu's rows, by row id. */
export const TITLE_ROW_KEY: Record<TitleRow, string> = {
	[TitleRow.NEW_GAME]: "campaign.newGame",
	[TitleRow.CONTINUE]: "campaign.continue",
	[TitleRow.OPTIONS]: "menu.options"
};

/** i18n key of the line under the knights. */
export const TITLE_TAGLINE_KEY = "campaign.tagline";

/** Milliseconds the screen takes to fade in from black. */
export const TITLE_FADE_IN = 600;

/** How far in the title is at `now` milliseconds: 0 (black) to 1 (fully shown). */
export function titleAlpha(now: number): number {
	return Math.min(1, Math.max(0, now / TITLE_FADE_IN));
}

export const TitleTheme = {
	background: Color.hex("#0d1120"),
	taglineFont: UITheme.subheading,
	tagline: UITheme.menuItem,
	/** The tagline's left end and centre line, as shares of the screen: on the rock below the knights. */
	taglineX: 0.02,
	taglineY: 0.955,
	/** Room for it up to the edge of the rock, and the distance of its lines. */
	taglineWidth: 0.42,
	taglineLineHeight: 24,
	/** When the tagline comes in, in milliseconds - with the last letters of the logo. */
	taglineSince: 3300,
	/** Room between the menu and the right and lower edge of the screen. */
	menuMargin: 56,
	/** Darkens the roofs behind the menu, so that its rows can be read: the blue of the panels (`UITheme.panelFill`), which lets the city through. */
	menuShade: Color.hex("#1b2138"),
	menuShadeAlpha: 0.62,
	menuShadePadding: 20,
	/** How much of the picture is left behind the save slots. */
	slotsShadeAlpha: 0.72
} as const;

/** The rows the title menu offers: the saved run when there is one, and always a fresh one and the settings. */
export function titleRows(hasSave: boolean): TitleRow[] {
	return hasSave ? [TitleRow.CONTINUE, TitleRow.NEW_GAME, TitleRow.OPTIONS] : [TitleRow.NEW_GAME, TitleRow.OPTIONS];
}

/** Top-left point of the title menu: in the lower right corner, where no knight stands. */
export function titleMenuPosition(viewport: Dimension, rows: number): { x: number; y: number } {
	return { x: viewport.width - TitleTheme.menuMargin - DEFAULT_MENU_WIDTH, y: viewport.height - TitleTheme.menuMargin - menuHeight(rows, false, MenuStyle.BARE) };
}

/** The ground behind the title menu, a little larger than its rows. */
export function titleMenuShade(viewport: Dimension, rows: number): Rectangle {
	const { x, y } = titleMenuPosition(viewport, rows);
	const padding = TitleTheme.menuShadePadding;

	return new Rectangle(x - padding, y - padding, DEFAULT_MENU_WIDTH + 2 * padding, menuHeight(rows, false, MenuStyle.BARE) + 2 * padding);
}

/** How far in the tagline is at `now` milliseconds: 0 until the logo stands, then up to 1. */
export function taglineAlpha(now: number): number {
	return titleAlpha(now - TitleTheme.taglineSince);
}
