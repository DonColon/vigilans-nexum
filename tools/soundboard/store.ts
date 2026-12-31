import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import type { IncomingMessage } from "node:http";
import { join } from "node:path";
import type { Plugin } from "vite";
import { problemOf, type Song, SONG_ID } from "./song.ts";

const ENDING = ".song.json";

export interface StoredSong {
	/** Tells whether the file is still the one that was read. Empty for a song that has no file yet. */
	version: string;
	song: Song;
}

/** The file is no longer the one the page has read. */
export class ConflictError extends Error {}

const versionOf = (text: string) => createHash("sha1").update(text.replaceAll("\r\n", "\n")).digest("hex");

/** A song as its file: a line per note, so that a diff shows which ones changed. */
export function songFile(song: Song): string {
	const kept: string[] = [];
	const text = JSON.stringify(
		song,
		(key, value) => (key === "notes" ? value.map((note: unknown[]) => `@@${kept.push(`[${note.map((part) => JSON.stringify(part)).join(", ")}]`) - 1}@@`) : value),
		"\t"
	);
	return `${text.replace(/"@@(\d+)@@"/g, (_, index) => kept[Number(index)])}\n`;
}

export function readSongs(folder: string): Record<string, StoredSong> {
	const files = existsSync(folder) ? readdirSync(folder).filter((file) => file.endsWith(ENDING)) : [];
	return Object.fromEntries(
		files.map((file) => {
			const text = readFileSync(join(folder, file), "utf8");
			return [file.slice(0, -ENDING.length), { version: versionOf(text), song: JSON.parse(text) }];
		})
	);
}

/** Writes a song and returns its new version. */
export function writeSong(folder: string, id: string, { version, song }: StoredSong): string {
	if (!SONG_ID.test(id)) throw new Error(`"${id}" is no name for a song`);
	const problem = problemOf(song);
	if (problem) throw new Error(problem);
	const present = readSongs(folder);
	if ((Object.hasOwn(present, id) ? present[id].version : "") !== version) throw new ConflictError(`${id} was changed outside of this page`);

	const text = songFile(song);
	mkdirSync(folder, { recursive: true });
	writeFileSync(join(folder, `${id}${ENDING}`), text);
	return versionOf(text);
}

async function bodyOf(request: IncomingMessage): Promise<StoredSong & { id: string }> {
	const chunks: Buffer[] = [];
	for await (const chunk of request) chunks.push(chunk as Buffer);
	return JSON.parse(Buffer.concat(chunks).toString("utf8"));
}

/** Serves the songs under /api/songs: GET reads all of them, PUT writes one. */
export function songStore(folder: string): Plugin {
	return {
		name: "song-store",
		configureServer(server) {
			server.middlewares.use("/api/songs", async (request, response) => {
				const answer = (status: number, body: unknown) => {
					response.writeHead(status, { "Content-Type": "application/json", "Cache-Control": "no-store" });
					response.end(JSON.stringify(body));
				};

				try {
					if (request.method === "GET") return answer(200, readSongs(folder));
					if (request.method !== "PUT") return answer(405, { error: "Only GET and PUT" });
					// Another page open in the same browser must not write files here.
					if (request.headers.origin !== `http://${request.headers.host}`) return answer(403, { error: "Only the soundboard may save" });
					const { id, ...stored } = await bodyOf(request);
					answer(200, { version: writeSong(folder, id, stored) });
				} catch (error) {
					answer(error instanceof ConflictError ? 409 : 400, { error: (error as Error).message });
				}
			});
		}
	};
}
