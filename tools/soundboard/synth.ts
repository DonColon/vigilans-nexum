// Plays a song in the browser, simpler than the sound generator does.

import { barSteps, frequencyOf, type Instrument, type Song, soundsUntil, stepSeconds, toneNumber, USUAL_LEVEL } from "./song";

interface Voice {
	/** How strong each partial is, from the fundamental up. */
	partials: number[];
	attack: number;
	/** Seconds until a struck or plucked tone has faded to a third; without it a tone is held. */
	decay?: number;
	release: number;
	level: number;
}

const VOICES: Record<Instrument, Voice> = {
	piano: { partials: [1, 0.5, 0.28, 0.16, 0.09, 0.05], attack: 0.004, decay: 1.1, release: 0.25, level: 0.5 },
	harp: { partials: [1, 0.35, 0.19, 0.12], attack: 0.003, decay: 0.55, release: 0.3, level: 0.5 },
	bells: { partials: [1, 0.3, 0.05, 0.12, 0, 0.06], attack: 0.002, decay: 0.9, release: 0.8, level: 0.32 },
	strings: { partials: [1, 0.5, 0.33, 0.22, 0.14, 0.08], attack: 0.25, release: 0.4, level: 0.2 },
	choir: { partials: [1, 0.7, 0.2, 0.06], attack: 0.35, release: 0.5, level: 0.24 },
	brass: { partials: [1, 0.8, 0.6, 0.4, 0.25, 0.15], attack: 0.06, release: 0.15, level: 0.18 },
	bass: { partials: [1, 0.45, 0.12], attack: 0.01, decay: 1.4, release: 0.12, level: 0.6 },
	drums: { partials: [1, 0.6, 0.35, 0.2], attack: 0.002, decay: 0.28, release: 0.1, level: 0.9 },
	staccato: { partials: [1, 0.5, 0.33, 0.22, 0.14, 0.08], attack: 0.012, decay: 0.14, release: 0.08, level: 0.3 },
	snare: { partials: [0.5, 0, 0.2, 0, 0.3, 0, 0.35, 0, 0.3, 0, 0.3, 0, 0.25], attack: 0.001, decay: 0.06, release: 0.05, level: 0.3 }
};

export interface Performance {
	/** Context time the first step is heard at, had it started from the beginning. */
	begin: number;
	setVolume: (track: number, volume: number) => void;
	stop: () => void;
}

export function playTone(audio: AudioContext, output: AudioNode, instrument: Instrument, tone: string, time: number, seconds: number, level = USUAL_LEVEL): OscillatorNode {
	const { partials, attack, decay, release, level: own } = VOICES[instrument];
	const wave = new PeriodicWave(audio, { real: [0, ...partials.map(() => 0)], imag: [0, ...partials], disableNormalization: true });
	const gain = new GainNode(audio, { gain: 0 });
	const source = new OscillatorNode(audio, { type: "custom", periodicWave: wave, frequency: frequencyOf(toneNumber(tone)) });
	const loud = own * level * 0.5;
	const end = time + Math.max(seconds, attack);

	gain.gain.setValueAtTime(0, time);
	gain.gain.linearRampToValueAtTime(loud, time + attack);
	if (decay) gain.gain.setTargetAtTime(0, time + attack, decay);
	gain.gain.setTargetAtTime(0, end, release / 3);
	source.connect(gain).connect(output);
	source.start(time);
	source.stop(end + release * 2);
	return source;
}

/** Plays a song from a step on. Every note is scheduled at once, volumes can still be turned. */
export function perform(audio: AudioContext, output: AudioNode, song: Song, from: number, volumes: number[]): Performance {
	const seconds = stepSeconds(song);
	const begin = audio.currentTime + 0.1 - from * seconds;
	const master = new GainNode(audio, { gain: 0.6 });
	master.connect(output);
	const gains = song.tracks.map((_, i) => new GainNode(audio, { gain: volumes[i] / 100 }));

	song.tracks.forEach((track, i) => {
		gains[i].connect(master);
		for (const note of track.notes) {
			const [start, , tone, level] = note;
			if (start >= from) playTone(audio, gains[i], track.instrument, tone, begin + start * seconds, (soundsUntil(song, track, note) - start) * seconds, level);
		}
	});

	return {
		begin,
		setVolume: (track, volume) => gains[track]?.gain.setTargetAtTime(volume / 100, audio.currentTime, 0.02),
		stop: () => {
			master.gain.setTargetAtTime(0, audio.currentTime, 0.03);
			setTimeout(() => master.disconnect(), 200);
		}
	};
}

/** The bar and beat a step lies in, for people. */
export const placeOf = (song: Song, step: number): string => `Bar ${Math.floor(step / barSteps(song)) + 1}, beat ${Math.floor((step % barSteps(song)) / 4) + 1}`;
