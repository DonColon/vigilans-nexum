// The songs: a list, what a song is about, its tracks, and a grid to click the notes into.

import { byId, contextOf, element, messageOf } from "./page";
import {
	barSteps,
	fitNotes,
	inScale,
	type Instrument,
	INSTRUMENTS,
	MAX_BARS,
	MAX_TRACKS,
	newSong,
	type Note,
	NOTE_NAMES,
	noteAt,
	problemOf,
	rowsOf,
	SCALES,
	type Song,
	SONG_ID,
	songSteps,
	songText,
	sortNotes,
	soundsUntil,
	STEPS,
	stepSeconds,
	toneName,
	toneNumber,
	USUAL_LEVEL
} from "./song";
import { perform, type Performance, placeOf, playTone } from "./synth";

interface Audio {
	/** The context and where it is heard, once the browser allows sound. */
	start: () => Promise<{ audio: AudioContext; output: AudioNode }>;
	/** Called before a song starts, so that nothing else goes on playing. */
	quiet: () => void;
}

interface Open {
	version: string;
	song: Song;
	/** The song as it was last read or written. */
	saved: string;
	undo: string[];
	redo: string[];
}

const DRAFTS = "vigilans-soundboard-songs";
const ROW = 15;
const RULER = 22;
const KEYS = 46;
const COLUMN = 13;
const COLOURS = ["#7cc4ff", "#ffd45e", "#8fe08a", "#ff9d7a", "#d2a5ff", "#6fe0d2", "#ff8fc0", "#c9d3ea"];
const SHORTEST_EDGE = 5;

export async function createSongs({ start, quiet }: Audio): Promise<{ stop: () => void }> {
	const select = (id: string) => byId<HTMLSelectElement>(id);
	const input = (id: string) => byId<HTMLInputElement>(id);
	const songs = new Map<string, Open>();
	const finished = new Set<string>();

	let id = "";
	let chosenTrack = 0;
	let rows: number[] = [];
	let muted = new Set<number>();
	let alone = -1;
	/** The bar playing starts from. */
	let fromBar = 0;
	let running: { performance: Performance; frame: number } | null = null;
	let turn = 0;

	const open = () => songs.get(id) as Open;
	const song = () => open().song;
	const track = () => song().tracks[chosenTrack];
	const textOf = (value: Song) => JSON.stringify(value);
	const isSaved = (one: Open) => textOf(one.song) === one.saved;

	// --- Reading and writing ---

	/** What is not saved yet stays in this browser, so a reload loses nothing. */
	function keepDrafts() {
		const drafts = [...songs].filter(([, one]) => !isSaved(one)).map(([name, one]) => [name, { version: one.version, song: one.song }]);
		try {
			localStorage.setItem(DRAFTS, JSON.stringify(Object.fromEntries(drafts)));
		} catch {
			// Without storage the drafts last as long as the page.
		}
	}

	async function readAll() {
		const stored: Record<string, { version: string; song: Song }> = import.meta.env.DEV ? await (await fetch("/api/songs")).json() : (await import("./bundled")).songs;
		for (const [name, one] of Object.entries(stored)) songs.set(name, { ...one, saved: textOf(one.song), undo: [], redo: [] });

		let drafts: typeof stored = {};
		try {
			drafts = JSON.parse(localStorage.getItem(DRAFTS) ?? "{}");
		} catch {
			// A draft that cannot be read is no draft.
		}
		for (const [name, draft] of Object.entries(drafts)) {
			if (!SONG_ID.test(name) || problemOf(draft.song)) continue;
			songs.set(name, { version: draft.version, song: draft.song, saved: songs.get(name)?.saved ?? "", undo: [], redo: [] });
		}

		const music = await fetch("./audio/music.json");
		if (music.ok) for (const entry of (await music.json()).songs) finished.add(entry.id);
	}

	function say(text: string, problem = false) {
		byId("song-saving").textContent = text;
		byId("song-saving").classList.toggle("problem", problem);
	}

	async function save() {
		const [name, one] = [id, open()];
		sortNotes(one.song);
		const text = textOf(one.song);
		say("Saving");
		try {
			const response = await fetch("/api/songs", { method: "PUT", body: JSON.stringify({ id: name, version: one.version, song: one.song }) });
			const answer = await response.json();
			if (!response.ok) throw new Error(answer.error);
			Object.assign(one, { version: answer.version, saved: text });
			say(`Saved ${name}.song.json`);
		} catch (error) {
			say(messageOf(error), true);
		}
		keepDrafts();
		showState();
	}

	// --- Changes ---

	/** To be called before a change that Undo takes back. */
	function remember(before = textOf(song())) {
		open().undo.push(before);
		open().redo = [];
	}

	function change(act: () => void) {
		const before = textOf(song());
		act();
		if (textOf(song()) !== before) remember(before);
		changed();
	}

	function changed() {
		keepDrafts();
		say(isSaved(open()) ? "" : "Not saved");
		showState();
		draw();
	}

	function step(from: string[], to: string[]) {
		const text = from.pop();
		if (text === undefined) return;
		to.push(textOf(song()));
		open().song = JSON.parse(text);
		chosenTrack = Math.min(chosenTrack, song().tracks.length - 1);
		show();
		changed();
	}

	// --- The grid ---

	const grid = byId<HTMLCanvasElement>("roll");
	const keys = byId<HTMLCanvasElement>("roll-keys");
	const view = byId("roll-view");
	const playhead = byId("roll-head");

	function draw() {
		const now = song();
		rows = rowsOf(now, input("only-key").checked);
		const bar = barSteps(now);
		const width = songSteps(now) * COLUMN;
		const height = rows.length * ROW + RULER;
		if (grid.width !== width || grid.height !== height) Object.assign(grid, { width, height });
		if (keys.height !== height) Object.assign(keys, { width: KEYS, height });

		const pen = contextOf(grid);
		const label = contextOf(keys);
		const home = NOTE_NAMES.indexOf(now.key);
		pen.fillStyle = "#0d1a35";
		pen.fillRect(0, 0, width, height);
		label.fillStyle = "#0d1a35";
		label.fillRect(0, 0, KEYS, height);
		label.font = "600 11px system-ui, sans-serif";
		label.textBaseline = pen.textBaseline = "middle";

		rows.forEach((number, i) => {
			const y = RULER + i * ROW;
			const isHome = number % 12 === home;
			pen.fillStyle = isHome ? "#264079" : inScale(now, number) ? "#1c3160" : "#13244a";
			pen.fillRect(0, y, width, ROW - 1);
			label.fillStyle = isHome ? "#35559b" : "#1c3160";
			label.fillRect(0, y, KEYS, ROW - 1);
			label.fillStyle = "#eef3ff";
			label.fillText(toneName(number), 8, y + ROW / 2);
		});

		pen.font = "600 12px system-ui, sans-serif";
		for (let at = 0; at < songSteps(now); at += STEPS) {
			const isBar = at % bar === 0;
			pen.fillStyle = isBar ? "#5b7fc4" : "#0d1a35";
			pen.fillRect(at * COLUMN, isBar ? 0 : RULER, isBar ? 2 : 1, height);
			if (!isBar) continue;
			const number = at / bar + 1;
			pen.fillStyle = number === fromBar + 1 ? "#7cc4ff" : "#a9bbe0";
			pen.fillText(`${number}${number === now.loopFrom ? "  repeats from here" : ""}`, at * COLUMN + 7, RULER / 2);
		}

		// The other tracks lie behind the chosen one.
		const order = now.tracks.map((_, i) => i).sort((a, b) => Number(a === chosenTrack) - Number(b === chosenTrack));
		for (const index of order) {
			const own = now.tracks[index];
			const front = index === chosenTrack;
			for (const note of own.notes) {
				const [first, length, tone, level = USUAL_LEVEL] = note;
				const y = RULER + rows.indexOf(toneNumber(tone)) * ROW;
				pen.fillStyle = COLOURS[index];
				if (front && own.pedal) {
					pen.globalAlpha = 0.16;
					pen.fillRect(first * COLUMN, y + 4, (soundsUntil(now, own, note) - first) * COLUMN - 1, ROW - 9);
				}
				pen.globalAlpha = front ? 0.4 + 0.6 * level : 0.22;
				pen.fillRect(first * COLUMN + 1, y + 1, length * COLUMN - 2, ROW - 3);
			}
		}
		pen.globalAlpha = 1;
		playhead.style.height = `${height}px`;
		if (!running) placeHead(fromBar * bar);
	}

	const placeHead = (at: number) => (playhead.style.transform = `translateX(${KEYS + at * COLUMN}px)`);

	/** Brings the notes of the chosen track, or the middle, into view. */
	function scrollToNotes() {
		const places = track().notes.map(([, , tone]) => rows.indexOf(toneNumber(tone)));
		const middle = places.length ? (Math.min(...places) + Math.max(...places)) / 2 : rows.findIndex((number) => number <= 67);
		view.scrollTop = RULER + middle * ROW - view.clientHeight / 2;
	}

	async function hear(tone: string, instrument: Instrument, level: number) {
		if (running) return;
		const { audio, output } = await start();
		playTone(audio, output, instrument, tone, audio.currentTime, 0.4, level);
	}

	let hand: { note: Note; before: string; mode: "move" | "stretch"; grip: number } | null = null;

	const cellOf = (event: PointerEvent | MouseEvent) => {
		const box = grid.getBoundingClientRect();
		const x = event.clientX - box.left;
		const y = event.clientY - box.top;
		const row = Math.floor((y - RULER) / ROW);
		return { x, step: Math.max(0, Math.min(songSteps(song()) - 1, Math.floor(x / COLUMN))), row, tone: toneName(rows[Math.max(0, Math.min(rows.length - 1, row))]) };
	};
	const nearEnd = (note: Note, x: number) => x > (note[0] + note[1]) * COLUMN - SHORTEST_EDGE;

	grid.onpointerdown = (event) => {
		const { x, step: at, row, tone } = cellOf(event);
		if (row < 0) {
			if (event.button) return;
			fromBar = Math.floor(at / barSteps(song()));
			if (running) play();
			else draw();
			return;
		}

		const before = textOf(song());
		const found = noteAt(track(), at, tone);
		if (event.button === 2) {
			if (found) change(() => (track().notes = track().notes.filter((note) => note !== found)));
			return;
		}
		if (event.button) return;

		grid.setPointerCapture(event.pointerId);
		if (found) {
			hand = { note: found, before, mode: nearEnd(found, x) ? "stretch" : "move", grip: at - found[0] };
		} else {
			const level = Number(select("note-level").value);
			const note: Note = level === USUAL_LEVEL ? [at, 1, tone] : [at, 1, tone, level];
			track().notes.push(note);
			hand = { note, before, mode: "stretch", grip: 0 };
			// A click alone makes a note as long as chosen; pulling it says otherwise.
			note[1] = Math.min(Number(select("note-length").value), songSteps(song()) - at);
			draw();
		}
		hear(hand.note[2], track().instrument, hand.note[3] ?? USUAL_LEVEL).catch(fail);
	};

	let pulledFrom = -1;
	grid.addEventListener("pointerdown", (event) => (pulledFrom = event.clientX));
	grid.onpointermove = (event) => {
		const { x, step: at, row, tone } = cellOf(event);
		if (!hand) {
			const over = row < 0 ? undefined : noteAt(track(), at, tone);
			grid.style.cursor = row < 0 ? "pointer" : !over ? "crosshair" : nearEnd(over, x) ? "ew-resize" : "grab";
			byId("roll-place").textContent = row < 0 ? `Play from bar ${Math.floor(at / barSteps(song())) + 1}` : `${placeOf(song(), at)}, ${tone}`;
			return;
		}
		// A shaking hand is no pull.
		if (Math.abs(event.clientX - pulledFrom) < 4 && tone === hand.note[2]) return;

		const { note } = hand;
		if (hand.mode === "stretch") {
			note[1] = Math.max(1, at - note[0] + 1);
		} else {
			const moved = Math.max(0, Math.min(songSteps(song()) - note[1], at - hand.grip));
			if (tone !== note[2]) hear(tone, track().instrument, note[3] ?? USUAL_LEVEL).catch(fail);
			note[0] = moved;
			note[2] = tone;
		}
		draw();
	};
	const letGo = () => {
		if (!hand) return;
		const { note, before } = hand;
		hand = null;
		// Two notes of one tone cannot lie on top of each other: the one put down last stays.
		track().notes = track().notes.filter((other) => other === note || other[2] !== note[2] || other[0] !== note[0]);
		if (textOf(song()) !== before) remember(before);
		changed();
	};
	grid.onpointerup = letGo;
	grid.onpointercancel = letGo;
	grid.oncontextmenu = (event) => event.preventDefault();

	// --- Playing ---

	const volumes = () => song().tracks.map(({ volume }, i) => (muted.has(i) || (alone >= 0 && alone !== i) ? 0 : volume));
	const turnVolumes = () => volumes().forEach((volume, i) => running?.performance.setVolume(i, volume));

	function fail(error: unknown) {
		say(messageOf(error), true);
	}

	function stop() {
		turn++;
		if (running) {
			cancelAnimationFrame(running.frame);
			running.performance.stop();
		}
		running = null;
		byId("song-play").textContent = "Play";
		const record = byId<HTMLAudioElement>("song-finished");
		record.pause();
		if (id) placeHead(fromBar * barSteps(song()));
	}

	async function play(from = fromBar * barSteps(song())) {
		stop();
		quiet();
		const mine = turn;
		const { audio, output } = await start();
		if (mine !== turn) return;

		const now = song();
		const current = { performance: perform(audio, output, now, from, volumes()), frame: 0 };
		running = current;
		byId("song-play").textContent = "Stop";

		const tick = () => {
			const at = (audio.currentTime - current.performance.begin) / stepSeconds(now);
			if (at >= songSteps(now)) {
				if (input("song-loop").checked) play((song().loopFrom - 1) * barSteps(song())).catch(fail);
				else stop();
				return;
			}
			const place = Math.max(from, at);
			placeHead(place);
			const x = place * COLUMN;
			if (!hand && (x < view.scrollLeft || x > view.scrollLeft + view.clientWidth - KEYS - 40)) view.scrollLeft = x - 40;
			current.frame = requestAnimationFrame(tick);
		};
		tick();
	}

	// --- What stands around the grid ---

	function showState() {
		const one = open();
		byId<HTMLButtonElement>("song-undo").disabled = !one.undo.length;
		byId<HTMLButtonElement>("song-redo").disabled = !one.redo.length;
		byId<HTMLButtonElement>("song-save").disabled = isSaved(one);
		byId("song-list").replaceChildren(
			...[...songs]
				.sort(([a], [b]) => a.localeCompare(b))
				.map(([name, other]) => {
					const button = element("button", { ariaPressed: String(name === id) }, other.song.title || name);
					if (!isSaved(other)) button.append(" •");
					button.title = isSaved(other) ? name : `${name}, not saved`;
					button.onclick = () => choose(name);
					return button;
				})
		);
	}

	function showTracks() {
		byId("tracks").replaceChildren(
			...song().tracks.map((own, i) => {
				const name = element("input", { type: "text", value: own.name, ariaLabel: `Name of track ${i + 1}` });
				name.onchange = () => change(() => (own.name = name.value.trim() || `Track ${i + 1}`));
				const instrument = element("select", { ariaLabel: `Instrument of ${own.name}` }, ...INSTRUMENTS.map((kind) => new Option(kind[0].toUpperCase() + kind.slice(1), kind)));
				instrument.value = own.instrument;
				instrument.onchange = () => change(() => (own.instrument = instrument.value as Instrument));
				const volume = element("input", { type: "range", min: "0", max: "100", value: String(own.volume), ariaLabel: `Volume of ${own.name}` });
				volume.oninput = () => running?.performance.setVolume(i, volumes()[i] && Number(volume.value));
				volume.onchange = () => change(() => (own.volume = Number(volume.value)));
				const toggle = (text: string, pressed: boolean, act: () => void, hint: string) => {
					const button = element("button", { textContent: text, ariaPressed: String(pressed), title: hint });
					button.onclick = () => {
						act();
						showTracks();
						turnVolumes();
					};
					return button;
				};
				const pick = element("button", { className: "pick", textContent: "Edit", ariaPressed: String(i === chosenTrack) });
				pick.onclick = () => {
					chosenTrack = i;
					showTracks();
					draw();
					scrollToNotes();
				};
				const remove = element("button", { textContent: "Remove", disabled: song().tracks.length === 1 });
				remove.onclick = () => {
					stop();
					change(() => song().tracks.splice(i, 1));
					chosenTrack = Math.min(chosenTrack, song().tracks.length - 1);
					muted = new Set();
					alone = -1;
					showTracks();
					draw();
				};

				const line = element("li", { className: i === chosenTrack ? "chosen" : "" }, element("i"), pick, name, instrument, element("label", {}, "Volume ", volume));
				(line.firstElementChild as HTMLElement).style.background = COLOURS[i];
				line.append(
					toggle("Alone", alone === i, () => (alone = alone === i ? -1 : i), "Hear only this track"),
					toggle("Mute", muted.has(i), () => (muted.has(i) ? muted.delete(i) : muted.add(i)), "Do not hear this track"),
					toggle("Ring", own.pedal === true, () => change(() => (own.pedal ? delete own.pedal : (own.pedal = true))), "Every note rings on until its bar ends, as with the pedal of a piano"),
					remove
				);
				return line;
			})
		);
		byId<HTMLButtonElement>("track-add").disabled = song().tracks.length >= MAX_TRACKS;
	}

	function showBasics() {
		const now = song();
		input("song-title").value = now.title;
		byId<HTMLTextAreaElement>("song-idea").value = now.idea;
		for (const field of ["tempo", "beats", "bars", "loopFrom"] as const) input(`song-${field}`).value = String(now[field]);
		select("song-key").value = now.key;
		select("song-scale").value = now.scale;
		byId("song-length").textContent = `${Math.round(songSteps(now) * stepSeconds(now))} seconds`;
		byId("song-listen").hidden = !finished.has(id);
		byId("song-file").textContent = `${id}.song.json`;
	}

	function show() {
		showBasics();
		showTracks();
		draw();
		showState();
	}

	function choose(name: string) {
		if (id) stop();
		id = name;
		chosenTrack = 0;
		fromBar = 0;
		muted = new Set();
		alone = -1;
		byId("song").hidden = false;
		byId("song-none").hidden = true;
		byId("song-text").hidden = true;
		say(isSaved(open()) ? "" : "Not saved");
		show();
		view.scrollLeft = 0;
		scrollToNotes();
	}

	// --- Buttons and fields ---

	select("song-key").replaceChildren(...NOTE_NAMES.map((name) => new Option(name)));
	select("song-scale").replaceChildren(...Object.keys(SCALES).map((name) => new Option(name)));
	input("song-bars").max = String(MAX_BARS);

	input("song-title").onchange = () => change(() => (song().title = input("song-title").value.trim()));
	const idea = byId<HTMLTextAreaElement>("song-idea");
	idea.onchange = () => change(() => (song().idea = idea.value));

	for (const field of ["tempo", "beats", "bars", "loopFrom"] as const) {
		const box = input(`song-${field}`);
		box.onchange = () => {
			stop();
			const wanted = { ...song(), [field]: Number(box.value), tracks: [{ ...song().tracks[0], notes: [] }] };
			if (field === "bars") wanted.loopFrom = Math.min(wanted.loopFrom, wanted.bars);
			const problem = problemOf(wanted);
			if (!problem)
				change(() => {
					song()[field] = Number(box.value);
					fitNotes(song());
				});
			fromBar = Math.min(fromBar, song().bars - 1);
			showBasics();
			draw();
			if (problem) say(problem, true);
		};
	}
	select("song-key").onchange = () => change(() => (song().key = select("song-key").value));
	select("song-scale").onchange = () => change(() => (song().scale = select("song-scale").value as Song["scale"]));
	input("only-key").onchange = () => {
		draw();
		scrollToNotes();
	};

	byId("track-add").onclick = () => {
		stop();
		change(() => song().tracks.push({ name: `Track ${song().tracks.length + 1}`, instrument: "strings", volume: 60, notes: [] }));
		chosenTrack = song().tracks.length - 1;
		showTracks();
		draw();
	};
	byId("song-undo").onclick = () => step(open().undo, open().redo);
	byId("song-redo").onclick = () => step(open().redo, open().undo);
	byId("song-save").onclick = save;
	byId("song-save").hidden = !import.meta.env.DEV;
	byId("song-play").onclick = () => (running ? stop() : play().catch(fail));
	byId("song-listen").onclick = () => {
		stop();
		quiet();
		const record = byId<HTMLAudioElement>("song-finished");
		record.src = `./audio/music/${id}.mp3`;
		record.hidden = false;
		record.play().catch(fail);
	};

	byId("song-copy").onclick = async () => {
		sortNotes(song());
		const text = songText(id, song(), isSaved(open()));
		try {
			await navigator.clipboard.writeText(text);
			byId("song-copy").textContent = "Copied";
		} catch {
			Object.assign(byId<HTMLTextAreaElement>("song-text"), { value: text, hidden: false }).select();
			byId("song-copy").textContent = "Selected below";
		}
		setTimeout(() => (byId("song-copy").textContent = "Copy for Claude"), 2000);
	};

	const dialog = byId<HTMLDialogElement>("song-new");
	byId("song-add").onclick = () => {
		byId<HTMLFormElement>("song-form").reset();
		byId("song-problem").textContent = "";
		dialog.showModal();
	};
	byId("song-cancel").onclick = () => dialog.close();
	byId<HTMLFormElement>("song-form").onsubmit = (event) => {
		event.preventDefault();
		const title = input("song-name").value.trim();
		const name = title
			.toLowerCase()
			.normalize("NFD")
			.replace(/[\u0300-\u036f]/g, "")
			.replace(/[^a-z0-9]+/g, "-")
			.replace(/^-|-$/g, "");
		const problem = !SONG_ID.test(name) ? "Write a name with letters or numbers." : songs.has(name) ? `${name} exists already.` : "";
		byId("song-problem").textContent = problem;
		if (problem) return;
		songs.set(name, { version: "", song: newSong(title), saved: "", undo: [], redo: [] });
		dialog.close();
		choose(name);
		keepDrafts();
	};

	document.addEventListener("keydown", (event) => {
		if (byId("songs-page").hidden || dialog.open || !id) return;
		const target = event.target as HTMLElement;
		const writing = target.matches("textarea, input:not([type=range], [type=checkbox])");
		const command = event.ctrlKey || event.metaKey;
		const key = event.key.toLowerCase();
		const act = (run: () => void) => {
			event.preventDefault();
			run();
		};
		if (command && key === "s") {
			// A field that is still being written in counts too.
			target.blur();
			act(() => byId("song-save").click());
		} else if (writing) return;
		else if (command && key === "z") act(() => byId(event.shiftKey ? "song-redo" : "song-undo").click());
		else if (command && key === "y") act(() => byId("song-redo").click());
		else if (key === " " && !target.matches("button, select, input, audio")) act(() => byId("song-play").click());
	});

	await readAll();
	showStart();

	function showStart() {
		const first = [...songs.keys()].sort((a, b) => a.localeCompare(b))[0];
		if (first) choose(first);
		else byId("song").hidden = true;
	}

	return { stop };
}
