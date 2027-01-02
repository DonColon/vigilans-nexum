import { localizedText } from "@/core/i18n/LocalizedText";
import { NO_PORTRAIT } from "@/game/ui/components/DialogComponent";
import { DialogRequest } from "@/game/ui/states/DialogState";
import { DialogSide } from "@/game/ui/view/UILayout";
import { UnitData } from "@/game/units/components/UnitComponent";
import { Conversation, ConversationPageDocument } from "@/game/talk/content/Conversations";

/**
 * The page's text in `locale`, falling back to `fallbackLocale` and then to
 * whatever language it was written in - an untranslated page still reads,
 * rather than showing an empty box.
 */
export function pageText(page: ConversationPageDocument, locale: string, fallbackLocale: string): string {
	return localizedText(page.text, locale, fallbackLocale);
}

/**
 * The two speakers hold an end of the screen each, Radiant Dawn style: whoever
 * opens the conversation keeps the top for all of their pages, and whoever
 * answers keeps the bottom. Any further voice joins the answering side.
 */
export function conversationSides(conversation: Conversation): DialogSide[] {
	const opener = conversation.pages[0]?.speaker;

	return conversation.pages.map((page) => (page.speaker === opener ? DialogSide.TOP : DialogSide.BOTTOM));
}

/**
 * Lays a conversation out as a textbox: one page per page, each labelled with
 * the speaker's first name and pinned to that speaker's end of the screen. The
 * text is not broken by hand - the box wraps it to its own width.
 *
 * `unitOf` resolves a unit id to its sheet, for the name and the face, so a character is never
 * spelled out twice - an id with no unit behind it is left as it is rather than
 * silently losing its label.
 */
export function conversationDialog(conversation: Conversation, locale: string, fallbackLocale: string, unitOf: (unitId: string) => UnitData | null): DialogRequest {
	const speakers = conversation.pages.map((page) => unitOf(page.speaker));

	return {
		id: `talk-${conversation.id}`,
		pages: conversation.pages.map((page) => pageText(page, locale, fallbackLocale)),
		speakers: conversation.pages.map((page, index) => speakers[index]?.firstName || speakers[index]?.name || page.speaker),
		portraits: speakers.map((unit) => (unit === null ? NO_PORTRAIT : { sprite: unit.sprite, className: unit.className, faction: unit.faction })),
		sides: conversationSides(conversation)
	};
}
