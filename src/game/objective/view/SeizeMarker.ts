/**
 * The look of the seize marker - the tile the battle is won on, flagged so the
 * player can see where to take the commander. It is the red flag of the game's
 * tileset, drawn as large as the tile, so it reads as part of the map's art
 * rather than a UI overlay, whichever tileset the map itself uses; a slow
 * bob is what says "marker, not terrain".
 */
export const SeizeMarkerTheme = {
	/** Spritesheet the flag is on, and the edge length of its tiles in pixels. */
	sheet: "vigilans-24",
	tileSize: 24,
	/** Frame of the flag: `ui_target` in the tileset's list of names. */
	frame: 3414,
	/** How far the flag rises and settles, in source tile pixels. */
	bobAmplitude: 2,
	/** Milliseconds for one full rise and settle. */
	bobPeriod: 1400
} as const;

/** Vertical offset of the flag at `time` ms, in source tile pixels - the bob, never below the tile. */
export function seizeMarkerBob(time: number): number {
	return -Math.round((SeizeMarkerTheme.bobAmplitude * (1 + Math.sin((time / SeizeMarkerTheme.bobPeriod) * 2 * Math.PI))) / 2);
}
