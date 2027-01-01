import { i18n } from "@/core/i18n/I18n";
import { Dimension } from "@/core/math/geometry/Dimension";
import { MenuRequest } from "@/game/ui/states/MenuState";
import { menuHeight } from "@/game/ui/view/UILayout";

/**
 * The question asked before a battle is suspended: written down as it stands
 * and left for the title screen.
 */

/** `id` of the question's menu, so `ui:menuConfirmed` can be told from any other menu's. */
export const SUSPEND_MENU_ID = "suspend-battle";

/** Wide enough for the question on one line, in either language. */
export const SUSPEND_MENU_WIDTH = 560;

/** Row ids of the question. */
export const SuspendRow = {
	SAVE: "save",
	STAY: "stay"
} as const;

export type SuspendRow = (typeof SuspendRow)[keyof typeof SuspendRow];

/** The question, in the middle of the screen. */
export function suspendMenuRequest(viewport: Dimension): MenuRequest {
	const items = [i18n("campaign.suspend.save"), i18n("campaign.suspend.stay")];
	const height = menuHeight(items.length, true);

	return {
		id: SUSPEND_MENU_ID,
		title: i18n("campaign.suspend.question"),
		items,
		ids: [SuspendRow.SAVE, SuspendRow.STAY],
		width: SUSPEND_MENU_WIDTH,
		position: { x: Math.round((viewport.width - SUSPEND_MENU_WIDTH) / 2), y: Math.round((viewport.height - height) / 2) }
	};
}
