import { Dimension } from "@/core/math/geometry/Dimension";
import { i18n } from "@/core/i18n/I18n";
import { MenuRequest } from "@/game/ui/states/MenuState";
import { menuHeight } from "@/game/ui/view/UILayout";

/**
 * The question asked before a slot that holds another run is written over:
 * that run is gone for good afterwards. It opens on the row that keeps it.
 */

/** `id` of the question's menu, so `ui:menuConfirmed` can be told from any other menu's. */
export const OVERWRITE_MENU_ID = "overwrite-slot";

/** Wide enough for the question on one line, in either language. */
export const OVERWRITE_MENU_WIDTH = 560;

/** Row ids of the question. */
export const OverwriteRow = {
	OVERWRITE: "overwrite",
	KEEP: "keep"
} as const;

export type OverwriteRow = (typeof OverwriteRow)[keyof typeof OverwriteRow];

/** The question about slot `number`, in the middle of the screen. */
export function overwriteMenuRequest(viewport: Dimension, number: number): MenuRequest {
	const items = [i18n("campaign.overwrite.yes"), i18n("campaign.overwrite.no")];
	const height = menuHeight(items.length, true);

	return {
		id: OVERWRITE_MENU_ID,
		title: i18n("campaign.overwrite.question", { number }),
		items,
		ids: [OverwriteRow.OVERWRITE, OverwriteRow.KEEP],
		selectedIndex: 1,
		width: OVERWRITE_MENU_WIDTH,
		position: { x: Math.round((viewport.width - OVERWRITE_MENU_WIDTH) / 2), y: Math.round((viewport.height - height) / 2) }
	};
}
