// @vitest-environment node
import { afterEach, beforeEach, expect, suite, test } from "vitest";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fitNotes, newSong, noteAt, problemOf, rowsOf, songText, soundsUntil, sortNotes, toneName, toneNumber } from "../../tools/soundboard/song";
import { ConflictError, readSongs, writeSong } from "../../tools/soundboard/store";

/** The songs of the soundboard: what a song may hold, what the page does to it, and how it is written. */
suite("Songs Test Suite", () => {
	const song = () => {
		const made = newSong("Test");
		made.tracks[0].notes.push([16, 4, "E4"], [0, 6, "C4", 0.9], [0, 4, "Gb4"]);
		return made;
	};

	test("every song in the repository is one the page and the generator can read", () => {
		const songs = readSongs("tools/soundboard/songs");

		expect(Object.keys(songs)).toContain("title-screen");
		expect(Object.entries(songs).map(([id, { song: own }]) => [id, problemOf(own)])).toEqual(Object.keys(songs).map((id) => [id, ""]));
	});

	test("tones and numbers are the same thing", () => {
		expect(toneNumber("A4")).toBe(69);
		expect(toneNumber("C2")).toBe(36);
		expect(toneName(70)).toBe("Bb4");
		expect(() => toneNumber("H4")).toThrow("H4");
	});

	test("says what is wrong with a song", () => {
		expect(problemOf(song())).toBe("");
		expect(problemOf(null)).toContain("not a song");
		expect(problemOf({ ...song(), tempo: 500 })).toContain("tempo");
		expect(problemOf({ ...song(), loopFrom: 17 })).toContain("repeat");
		expect(problemOf({ ...song(), key: "H" })).toContain("key");
		expect(problemOf({ ...song(), tracks: [] })).toContain("tracks");

		for (const note of [
			[0, 4, "C9"],
			[0, 0, "C4"],
			[250, 20, "C4"],
			[0, 4, "C4", 2]
		]) {
			const wrong = song();
			wrong.tracks[1].notes.push(note as never);
			expect(problemOf(wrong)).toContain("Accompaniment");
		}
	});

	test("the grid shows the tones of the key and the ones in use", () => {
		const rows = rowsOf(song(), true).map(toneName);

		expect(rows).toContain("Gb4");
		expect(rows).not.toContain("Gb3");
		expect(rowsOf(song(), false)).toHaveLength(61);
	});

	test("finds the note under the pointer", () => {
		const [track] = song().tracks;

		expect(noteAt(track, 5, "C4")).toEqual([0, 6, "C4", 0.9]);
		expect(noteAt(track, 6, "C4")).toBeUndefined();
	});

	test("with the pedal a note rings until its bar ends", () => {
		const own = song();
		const [track] = own.tracks;

		expect(soundsUntil(own, track, [2, 2, "C4"])).toBe(4);
		track.pedal = true;
		expect(soundsUntil(own, track, [2, 2, "C4"])).toBe(16);
		expect(soundsUntil(own, track, [16, 2, "C4"])).toBe(32);
		expect(soundsUntil(own, track, [14, 6, "C4"])).toBe(20);
	});

	test("a shorter song loses what no longer fits", () => {
		const own = song();
		own.tracks[0].notes.push([14, 8, "D4"]);
		own.loopFrom = 5;
		own.bars = 1;
		fitNotes(own);

		expect(own.loopFrom).toBe(1);
		expect(own.tracks[0].notes).toEqual([
			[0, 6, "C4", 0.9],
			[0, 4, "Gb4"],
			[14, 2, "D4"]
		]);
		expect(problemOf(own)).toBe("");
	});

	test("the text names bars, beats and tones", () => {
		const own = song();
		own.idea = "Quiet";
		sortNotes(own);
		const text = songText("test", own, false);

		expect(text).toContain("Song sketch: test");
		expect(text).toContain("90 beats per minute, 4 beats per bar, 16 bars, C major, repeats from bar 1");
		expect(text).toContain("Not everything is saved");
		expect(text).toContain("Melody (piano, volume 80)\n1: 1 C4 1.5 @0.9, 1 Gb4 1\n2: 1 E4 1");
		expect(text).toContain("Drums (drums, volume 60)\nempty");
		expect(songText("test", own, true)).not.toContain("Not everything is saved");
	});

	suite("files", () => {
		let folder: string;
		beforeEach(() => (folder = mkdtempSync(join(tmpdir(), "songs-"))));
		afterEach(() => rmSync(folder, { recursive: true, force: true }));

		test("a song is written with a line per note and read again", () => {
			const version = writeSong(folder, "test", { version: "", song: song() });

			expect(readFileSync(join(folder, "test.song.json"), "utf8")).toContain('\t\t\t\t[0, 6, "C4", 0.9],\n');
			expect(readSongs(folder)).toEqual({ test: { version, song: song() } });
			expect(readSongs(join(folder, "none"))).toEqual({});
		});

		test("a file that was changed meanwhile is not overwritten, whatever its line endings", () => {
			const version = writeSong(folder, "test", { version: "", song: song() });
			const file = join(folder, "test.song.json");

			expect(() => writeSong(folder, "test", { version: "", song: song() })).toThrow(ConflictError);
			writeFileSync(file, readFileSync(file, "utf8").replaceAll("\n", "\r\n"));
			expect(writeSong(folder, "test", { version, song: song() })).toBe(version);
		});

		test("refuses names that leave the folder, and what is no song", () => {
			expect(() => writeSong(folder, "../test", { version: "", song: song() })).toThrow("no name");
			expect(() => writeSong(folder, "test", { version: "", song: { ...song(), bars: 0 } })).toThrow("bars");
			expect(readSongs(folder)).toEqual({});
		});
	});
});
