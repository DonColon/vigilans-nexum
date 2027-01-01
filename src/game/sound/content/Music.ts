/** The songs the game plays, by the ids of `src/assets/audio/music.json`. */
export type MusicId = (typeof MusicId)[keyof typeof MusicId];

export const MusicId = {
	TITLE: "title-screen",
	FRIENDLY_DUEL: "friendly-duel",
	MARKET_BRAWL: "market-brawl",
	BATTLE_MAP: "battle-map"
} as const;

/** The song of each battle, by its scenario. One that is not listed is fought without music. */
const BATTLE_SONGS: ReadonlyMap<string, MusicId> = new Map([
	["bellum-duel", MusicId.FRIENDLY_DUEL],
	["bellum-brawl", MusicId.MARKET_BRAWL],
	["bellum-soldier", MusicId.BATTLE_MAP]
]);

/** The song a battle is fought to, or null when it has none. */
export function battleSong(scenario: string): MusicId | null {
	return BATTLE_SONGS.get(scenario) ?? null;
}

/** The asset id of `src/assets/audio/music.json`, the list the sound generator writes. */
export const MUSIC_LIST_ASSET = "music-list";

/** The seconds a song wraps between. What lies before them is its opening, heard once. */
export interface MusicLoop {
	loopStart: number;
	loopEnd: number;
}

/** The asset id a song is loaded under. */
export function musicAsset(id: MusicId): string {
	return `music-${id}`;
}

/** Where a song wraps, out of the list. Throws when the list does not have it: every song of the game is generated. */
export function musicLoop(list: unknown, id: MusicId): MusicLoop {
	const song = (list as { songs?: (MusicLoop & { id: string })[] } | null)?.songs?.find((entry) => entry.id === id);

	if (song === undefined || !(song.loopEnd > song.loopStart)) {
		throw new Error(`The list of songs has no "${id}" with a loop`);
	}

	return { loopStart: song.loopStart, loopEnd: song.loopEnd };
}
