import { byId, contextOf, element, messageOf } from "./page";
import { createRequests } from "./requests";
import { type Cue, PACES, SEQUENCES } from "./sequences";
import { createSongs } from "./songs";

/** An entry of src/assets/audio/sounds.json. */
interface Sound {
	id: string;
	files: string[];
	duration: number;
	peak: number;
	description: string;
}

interface Note {
	change: boolean;
	text: string;
}

const STORAGE = "vigilans-soundboard";
const WAVE_BARS = 60;

const title = (text: string) => text[0].toUpperCase() + text.slice(1);

const { sounds }: { sounds: Sound[] } = await (await fetch("./audio/sounds.json")).json();
const soundById = new Map(sounds.map((sound) => [sound.id, sound]));

function soundOf(id: string): Sound {
	const sound = soundById.get(id);
	if (!sound) throw new Error(`There is no sound "${id}"`);
	return sound;
}

// --- Notes, kept in this browser ---

function readNotes(): Record<string, Note> {
	try {
		return JSON.parse(localStorage.getItem(STORAGE) ?? "{}");
	} catch {
		return {};
	}
}

const notes = readNotes();

function saveNotes() {
	const count = Object.values(notes).filter(({ change }) => change).length;
	const parts = [count && `${count} to change`, requests.count() && `${requests.count()} new`].filter(Boolean);
	byId("marked").textContent = parts.join(", ") || `${sounds.length} sounds`;

	try {
		localStorage.setItem(STORAGE, JSON.stringify(notes));
	} catch {
		// Without storage the notes last as long as the page.
	}
}

// --- Playback ---

let playback: { audio: AudioContext; output: GainNode } | null = null;
const buffers = new Map<string, Promise<AudioBuffer>>();
const turns = new Map<string, number>();

/** Browsers allow sound only after a click, so the context starts with the first one. */
async function startAudio(): Promise<AudioContext> {
	if (!playback) {
		const audio = new AudioContext();
		playback = { audio, output: new GainNode(audio, { gain: Number(byId<HTMLInputElement>("volume").value) / 100 }) };
		playback.output.connect(audio.destination);
	}

	const { audio } = playback;
	await audio.resume();
	return audio;
}

function load(file: string): Promise<AudioBuffer> {
	const known = buffers.get(file);
	if (known) return known;

	const decoder = new OfflineAudioContext(2, 1, 44100);
	const loading = fetch(`./audio/${file}.mp3`)
		.then((response) => (response.ok ? response.arrayBuffer() : Promise.reject(new Error(`Could not load ${file}`))))
		.then((data) => decoder.decodeAudioData(data));
	loading.catch(() => buffers.delete(file));
	buffers.set(file, loading);
	return loading;
}

/** The files of a set take turns, as in the game. */
function nextFile(id: string): string {
	const { files } = soundOf(id);
	const turn = turns.get(id) ?? 0;
	turns.set(id, turn + 1);
	return files[turn % files.length];
}

function play(buffer: AudioBuffer, time: number): AudioBufferSourceNode {
	if (!playback) throw new Error("The audio has not started");
	const source = new AudioBufferSourceNode(playback.audio, { buffer });
	source.connect(playback.output);
	source.start(time);
	return source;
}

function fail(error: unknown) {
	byId("now").textContent = messageOf(error);
}

// --- Sequences ---

let chosen = Object.keys(SEQUENCES)[0];
let run: { sources: AudioBufferSourceNode[]; frame: number } | null = null;
let request = 0;
let songs: { stop: () => void } | null = null;

const lengthOf = ([, id]: Cue) => soundOf(id).duration;
const endOf = (sequence: Cue[]) => Math.max(...sequence.map((entry) => entry[0] + lengthOf(entry)));

function drawTimeline() {
	const sequence = SEQUENCES[chosen];
	const end = endOf(sequence);
	const rows: number[] = [];
	const bars = sequence.map((entry) => {
		const [start, id] = entry;
		const free = rows.findIndex((until) => until <= start);
		const row = free < 0 ? rows.length : free;
		rows[row] = start + Math.max(lengthOf(entry), 0.12);
		const bar = element("i", { title: id });
		bar.style.cssText = `left:${(start / end) * 100}%;width:${(lengthOf(entry) / end) * 100}%;top:${10 + row * 19}px`;
		return bar;
	});

	byId("timeline").replaceChildren(...bars, byId("playhead"));
	byId("timeline").style.height = `${Math.max(100, rows.length * 19 + 20)}px`;
	for (const button of byId("sequences").children) button.ariaPressed = String(button.textContent === chosen);
}

function stop() {
	request++;
	run?.sources.forEach((source) => source.stop());
	if (run) cancelAnimationFrame(run.frame);
	run = null;
	byId("play").textContent = "Play";
	byId("now").textContent = "";
	byId("playhead").style.left = "0";
	for (const bar of byId("timeline").querySelectorAll("i")) bar.classList.remove("playing");
}

async function start() {
	stop();
	songs?.stop();
	const mine = request;
	const sequence = SEQUENCES[chosen];
	byId("play").textContent = "Loading";

	try {
		const [loaded, audio] = await Promise.all([Promise.all(sequence.map(([, id]) => load(nextFile(id)))), startAudio()]);
		if (mine !== request) return;

		const begin = audio.currentTime + 0.08;
		const end = endOf(sequence);
		const bars = [...byId("timeline").querySelectorAll("i")];
		const current = { sources: loaded.map((buffer, i) => play(buffer, begin + sequence[i][0])), frame: 0 };
		run = current;
		byId("play").textContent = "Stop";

		const tick = () => {
			const time = audio.currentTime - begin;
			if (time > end) return stop();

			byId("playhead").style.left = `${Math.max(0, time / end) * 100}%`;
			sequence.forEach((entry, i) => bars[i].classList.toggle("playing", time >= entry[0] && time < entry[0] + Math.max(lengthOf(entry), 0.12)));
			byId("now").textContent = sequence.findLast(([second]) => second <= time)?.[1] ?? "";
			current.frame = requestAnimationFrame(tick);
		};
		tick();
	} catch (error) {
		if (mine !== request) return;
		stop();
		fail(error);
	}
}

// --- Single sounds ---

function drawWave(canvas: HTMLCanvasElement, buffer: AudioBuffer) {
	const samples = buffer.getChannelData(0);
	const size = samples.length / WAVE_BARS;
	const peaks = Array.from({ length: WAVE_BARS }, (_, i) => samples.subarray(Math.floor(i * size), Math.floor((i + 1) * size)).reduce((peak, value) => Math.max(peak, Math.abs(value)), 0));
	const loudest = Math.max(...peaks) || 1;
	const context = contextOf(canvas);
	context.fillStyle = "#5b86d8";
	peaks.forEach((peak, i) => {
		const height = Math.max(2, (peak / loudest) * canvas.height);
		context.fillRect(i * 4, (canvas.height - height) / 2, 3, height);
	});
}

function soundCard(sound: Sound): HTMLLIElement {
	const note = (notes[sound.id] ??= { change: false, text: "" });
	const canvas = element("canvas", { width: WAVE_BARS * 4, height: 38 });
	const field = element("input", { type: "text", value: note.text, placeholder: "What should sound different?", ariaLabel: `Note on ${sound.id}`, hidden: !note.change });
	const change = element("button", { className: "change", textContent: "Change", ariaPressed: String(note.change) });
	const card = element("li");
	card.dataset.search = `${sound.id} ${sound.description}`.toLowerCase();

	const button = element("button", { textContent: "▶ Play", ariaLabel: `Play ${sound.id}` });
	let sources: AudioBufferSourceNode[] = [];

	// A set is heard whole, one file after the other. A second click starts it over.
	button.onclick = async () => {
		try {
			const [loaded, audio] = await Promise.all([Promise.all(sound.files.map(load)), startAudio()]);
			for (const source of sources) source.stop();
			const begin = audio.currentTime;
			const current = loaded.map((buffer, i) => play(buffer, begin + i * (PACES[sound.id] ?? sound.duration)));
			sources = current;
			card.classList.add("playing");
			current[current.length - 1].onended = () => sources === current && card.classList.remove("playing");
		} catch (error) {
			fail(error);
		}
	};

	change.onclick = () => {
		note.change = !note.change;
		change.ariaPressed = String(note.change);
		field.hidden = !note.change;
		if (note.change) field.focus();
		saveNotes();
	};
	field.oninput = () => {
		note.text = field.value;
		saveNotes();
	};

	card.append(
		element(
			"div",
			{},
			element("small", { textContent: `${sound.files.length > 1 ? `set of ${sound.files.length}, ` : ""}${sound.duration.toFixed(2)} s, peak ${sound.peak.toFixed(2)} s` }),
			element("b", { textContent: sound.id })
		)
	);
	card.append(canvas, element("p", { textContent: sound.description }), element("div", { className: "row" }, button, change), field);
	load(sound.files[0])
		.then((buffer) => drawWave(canvas, buffer))
		.catch(fail);
	return card;
}

function filterSounds() {
	const wanted = byId<HTMLInputElement>("search").value.toLowerCase().trim();

	for (const section of byId("groups").querySelectorAll("section")) {
		for (const card of section.querySelectorAll("li")) card.hidden = !card.dataset.search?.includes(wanted);
		section.hidden = !section.querySelector("li:not([hidden])");
	}

	byId("none").hidden = Boolean(byId("groups").querySelector("section:not([hidden])"));
}

async function copyFeedback() {
	const marked = sounds.filter(({ id }) => notes[id].change).map(({ id }) => `- ${id}: ${notes[id].text || "no note"}`);
	const list = (heading: string, lines: string[]) => [heading, "", ...(lines.length ? lines : ["- none"])];
	const text = [...list("Sounds to change", marked), "", ...list("Sounds to add", requests.lines())].join("\n");

	try {
		await navigator.clipboard.writeText(text);
		byId("copy").textContent = "Copied";
	} catch {
		Object.assign(byId<HTMLTextAreaElement>("feedback"), { value: text, hidden: false }).select();
		byId("copy").textContent = "Selected below";
	}

	setTimeout(() => (byId("copy").textContent = "Copy feedback"), 2000);
}

const groups = Map.groupBy(sounds, ({ id }) => id.split("/")[0]);
const requests = createRequests({
	storage: "vigilans-soundboard-new",
	pattern: /^[a-z0-9]+(-[a-z0-9]+)*\/[a-z0-9]+(-[a-z0-9]+)*$/,
	hint: "Write the sound as category/name, such as door/open: lower case, hyphens instead of spaces.",
	exists: (id) => soundById.has(id),
	categories: [...groups.keys()],
	changed: saveNotes
});
byId("groups").replaceChildren(
	...[...groups].map(([folder, members]) => element("section", {}, element("h2", { textContent: title(folder) }), element("ul", { className: "sounds" }, ...members.map(soundCard))))
);
byId("sequences").replaceChildren(
	...Object.keys(SEQUENCES).map((name) => {
		const button = element("button", { textContent: name });
		button.onclick = () => {
			chosen = name;
			drawTimeline();
			start();
		};
		return button;
	})
);
byId("play").onclick = () => (byId("play").textContent === "Play" ? start() : stop());
byId("volume").oninput = () => playback && (playback.output.gain.value = Number(byId<HTMLInputElement>("volume").value) / 100);
byId("search").oninput = filterSounds;
byId("copy").onclick = copyFeedback;
drawTimeline();
saveNotes();

// --- The two pages ---

/** The songs are set up when they are first looked at: their grid needs its place on the page. */
let preparing: Promise<unknown> | null = null;

function showPage() {
	const page = location.hash === "#songs" ? "songs" : "sounds";
	for (const button of document.querySelectorAll<HTMLButtonElement>("#pages button")) button.ariaPressed = String(button.dataset.page === page);
	byId("sounds-page").hidden = byId("sounds-head").hidden = page !== "sounds";
	byId("songs-page").hidden = page !== "songs";
	stop();
	songs?.stop();

	if (page === "songs") {
		preparing ??= createSongs({
			start: async () => {
				const audio = await startAudio();
				if (!playback) throw new Error("The audio has not started");
				return { audio, output: playback.output };
			},
			quiet: stop
		}).then(
			(created) => (songs = created),
			(error) => (byId("song-none").textContent = `The songs could not be read: ${messageOf(error)}`)
		);
	}
}

for (const button of document.querySelectorAll<HTMLButtonElement>("#pages button")) button.onclick = () => (location.hash = button.dataset.page ?? "");
window.addEventListener("hashchange", showPage);
showPage();
