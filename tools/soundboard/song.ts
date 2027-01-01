// A song as a document: what the page changes and tools/sound-generator/export_songs.py turns into music.

/** Steps a beat is divided into: a step is a sixteenth. */
export const STEPS = 4;
export const MAX_BARS = 64;
export const MAX_TRACKS = 8;
/** How loud a note is when it does not say so. */
export const USUAL_LEVEL = 0.7;

export const INSTRUMENTS = ["piano", "harp", "bells", "strings", "choir", "brass", "bass", "drums", "staccato", "snare"] as const;
export type Instrument = (typeof INSTRUMENTS)[number];

/** Written with flats only, as in tools/sound-generator/lib.py. */
export const NOTE_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"];
export const SCALES = { major: [0, 2, 4, 5, 7, 9, 11], minor: [0, 2, 3, 5, 7, 8, 10] };
export type Scale = keyof typeof SCALES;

/** The tones there are, as steps on a keyboard: C2 to C7. */
export const LOWEST = 36;
export const HIGHEST = 96;

/** First step, length in steps, tone, and how loud it is from 0 to 1. */
export type Note = [start: number, length: number, tone: string, level?: number];

export interface Track {
	name: string;
	instrument: Instrument;
	/** 0 to 100 */
	volume: number;
	/** Every note rings on until its bar ends, as with the pedal of a piano. */
	pedal?: boolean;
	notes: Note[];
}

export interface Song {
	format: "vigilans-song";
	version: 1;
	title: string;
	idea: string;
	/** Beats per minute. */
	tempo: number;
	/** Beats per bar. */
	beats: number;
	bars: number;
	/** The bar the song goes back to at its end, counted from 1. What is before it is heard once. */
	loopFrom: number;
	key: string;
	scale: Scale;
	tracks: Track[];
}

export const SONG_ID = /^[a-z0-9]+(-[a-z0-9]+)*$/;

export function toneNumber(tone: string): number {
	const [, name, octave] = /^([A-G]b?)(\d)$/.exec(tone) ?? [];
	const step = NOTE_NAMES.indexOf(name);
	if (step < 0) throw new Error(`"${tone}" is not a tone`);
	return step + 12 * (Number(octave) + 1);
}

export const toneName = (number: number): string => `${NOTE_NAMES[number % 12]}${Math.floor(number / 12) - 1}`;
export const frequencyOf = (number: number): number => 440 * 2 ** ((number - 69) / 12);

export const barSteps = (song: Song): number => song.beats * STEPS;
export const songSteps = (song: Song): number => song.bars * barSteps(song);
/** Seconds a step lasts. */
export const stepSeconds = (song: Song): number => 60 / song.tempo / STEPS;

export function newSong(title: string): Song {
	const track = (name: string, instrument: Instrument, volume: number): Track => ({ name, instrument, volume, notes: [] });
	return {
		format: "vigilans-song",
		version: 1,
		title,
		idea: "",
		tempo: 90,
		beats: 4,
		bars: 16,
		loopFrom: 1,
		key: "C",
		scale: "major",
		tracks: [track("Melody", "piano", 80), track("Accompaniment", "harp", 60), track("Bass", "bass", 70), track("Drums", "drums", 60)]
	};
}

const whole = (value: unknown, from: number, to: number) => Number.isInteger(value) && (value as number) >= from && (value as number) <= to;

/** What keeps a document from being a song, or nothing. */
export function problemOf(value: unknown): string {
	const song = value as Song;
	if (song?.format !== "vigilans-song" || song.version !== 1) return "This is not a song.";
	if (typeof song.title !== "string" || typeof song.idea !== "string") return "The title or the idea is missing.";
	if (!whole(song.tempo, 30, 240)) return "The tempo has to be from 30 to 240.";
	if (!whole(song.beats, 2, 7)) return "A bar has 2 to 7 beats.";
	if (!whole(song.bars, 1, MAX_BARS)) return `A song has 1 to ${MAX_BARS} bars.`;
	if (!whole(song.loopFrom, 1, song.bars)) return "The song has to repeat from one of its bars.";
	if (!NOTE_NAMES.includes(song.key) || !Object.hasOwn(SCALES, song.scale)) return "The key is unknown.";
	if (!Array.isArray(song.tracks) || !song.tracks.length || song.tracks.length > MAX_TRACKS) return `A song has 1 to ${MAX_TRACKS} tracks.`;

	for (const { name, instrument, volume, notes } of song.tracks) {
		if (typeof name !== "string" || !INSTRUMENTS.includes(instrument) || !whole(volume, 0, 100) || !Array.isArray(notes)) return `The track "${name}" is not complete.`;
		for (const [start, length, tone, level = USUAL_LEVEL] of notes) {
			const number = /^[A-G]b?\d$/.test(tone) && NOTE_NAMES.includes(tone.slice(0, -1)) ? toneNumber(tone) : -1;
			if (number < LOWEST || number > HIGHEST) return `The track "${name}" has a tone "${tone}", outside of ${toneName(LOWEST)} to ${toneName(HIGHEST)}.`;
			if (!whole(start, 0, songSteps(song) - 1) || !whole(length, 1, songSteps(song) - start) || !(level > 0 && level <= 1))
				return `The track "${name}" has a note that does not fit: ${start}, ${length}, ${tone}.`;
		}
	}
	return "";
}

export const inScale = (song: Song, number: number): boolean => SCALES[song.scale].includes((number - NOTE_NAMES.indexOf(song.key) + 12) % 12);

/** The rows of the grid from high to low: every tone, or those of the key and the ones in use. */
export function rowsOf(song: Song, onlyKey: boolean): number[] {
	const used = new Set(song.tracks.flatMap(({ notes }) => notes.map(([, , tone]) => toneNumber(tone))));
	const all = Array.from({ length: HIGHEST - LOWEST + 1 }, (_, i) => HIGHEST - i);
	return onlyKey ? all.filter((number) => inScale(song, number) || used.has(number)) : all;
}

export const noteAt = (track: Track, step: number, tone: string): Note | undefined => track.notes.findLast(([start, length, own]) => own === tone && step >= start && step < start + length);

/** The step a note stops ringing at. */
export function soundsUntil(song: Song, track: Track, [start, length]: Note): number {
	const bar = barSteps(song);
	return track.pedal ? Math.max(start + length, Math.ceil((start + 1) / bar) * bar) : start + length;
}

/** After fewer bars or beats: takes out what no longer fits, and shortens what sticks out. */
export function fitNotes(song: Song): void {
	const end = songSteps(song);
	song.loopFrom = Math.min(song.loopFrom, song.bars);
	for (const track of song.tracks) {
		track.notes = track.notes.filter(([start]) => start < end);
		for (const note of track.notes) note[1] = Math.min(note[1], end - note[0]);
	}
}

/** Notes in the order they are heard, so that the file stays the same however they were drawn. */
export function sortNotes(song: Song): void {
	for (const track of song.tracks) track.notes.sort((a, b) => a[0] - b[0] || toneNumber(a[2]) - toneNumber(b[2]));
}

/** The song as text for Claude: a line per bar, and in it each note as beat, tone and length in beats. */
export function songText(id: string, song: Song, saved: boolean): string {
	const bar = barSteps(song);
	const beat = (steps: number) => String(steps / STEPS);
	const trackLines = (track: Track) => {
		const bars = Array.from({ length: song.bars }, (_, i) => track.notes.filter(([start]) => Math.floor(start / bar) === i));
		const lines = bars.flatMap((notes, i) =>
			notes.length
				? [`${i + 1}: ${notes.map(([start, length, tone, level]) => `${beat((start % bar) + STEPS)} ${tone} ${beat(length)}${level === undefined ? "" : ` @${level}`}`).join(", ")}`]
				: []
		);
		return ["", `${track.name} (${track.instrument}, volume ${track.volume}${track.pedal ? ", notes ring until the bar ends" : ""})`, ...(lines.length ? lines : ["empty"])];
	};

	return [
		`Song sketch: ${id}`,
		"",
		`- Title: ${song.title || "none"}`,
		`- ${song.tempo} beats per minute, ${song.beats} beats per bar, ${song.bars} bars, ${song.key} ${song.scale}, repeats from bar ${song.loopFrom}`,
		`- File: tools/soundboard/songs/${id}.song.json`,
		...(saved ? [] : ["- Not everything is saved: this text is newer than the file"]),
		"",
		"Idea",
		song.idea.trim() || "none",
		"",
		"Notes (bar: beat tone length in beats @loudness)",
		...song.tracks.flatMap(trackLines)
	].join("\n");
}
