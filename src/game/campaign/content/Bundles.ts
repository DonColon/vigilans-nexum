/**
 * The asset bundles in the order they are fetched, each small enough for what
 * the player sees next: the emblem and the fonts of the start screen, then the title
 * screen with its picture, its song and the menus, then everything a battle
 * needs, which is by far the most and comes in behind the title.
 */
export const START_BUNDLE = "Start";
export const TITLE_BUNDLE = "Title";
export const BATTLE_BUNDLE = "BattleMap";

/** The bundle fetched once this one is there, or null after the last. The start bundle is the game's own to load, before its first frame. */
export function bundleAfter(bundle: string): string | null {
	return bundle === TITLE_BUNDLE ? BATTLE_BUNDLE : null;
}
