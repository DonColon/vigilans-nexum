import { Savegame } from "@/core/model/Savegame";
import { CampaignDocument, chapterById, chapterNumber } from "@/game/campaign/content/Campaigns";

/** The chapter from which the title shows the knights as adults: the story is ten years on, and the city is being rebuilt. */
const GROWN_UP_CHAPTER = 2;

/**
 * The stage of the title picture that goes with the saves: the picture grows
 * with the run that was written last, whatever its slot. Without a save, and
 * for a chapter this campaign does not have, it is the first one.
 */
export function titleStage(campaign: CampaignDocument, saves: Iterable<Savegame>): number {
	const last = [...saves].sort((one, other) => Date.parse(other.modifiedOn) - Date.parse(one.modifiedOn))[0];

	if (last === undefined || chapterById(campaign, last.chapter) === null) {
		return 1;
	}

	// A run saved at the end of a chapter with none after it is past that chapter.
	const reached = chapterNumber(campaign, last.chapter) + (last.completed === true ? 1 : 0);

	return reached >= GROWN_UP_CHAPTER ? 2 : 1;
}
