import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import type { IncomingMessage } from "node:http";
import { dirname, join } from "node:path";
import { format, resolveConfig } from "prettier";
import type { Plugin } from "vite";

/** What the page needs to know, and which of it it may change. */
const FOLDERS = ["campaign", "catalog", "conversations", "deployments", "houses", "locks", "maps", "units"];
/** Sketches are for the desk only, so they do not lie with the documents of the game. */
const SKETCHES = "sketches";
const CAMPAIGN = "campaign/campaign.json";
/** Kebab-case, which also keeps every path inside its folder. */
const NAME = "[a-z0-9]+(-[a-z0-9]+)*";
/** What it may write, new files too: the documents of a level, and the list of chapters. */
const WRITABLE = new RegExp(
	`^(campaign/campaign|maps/${NAME}\\.tilemap|deployments/${NAME}\\.deployment|conversations/${NAME}\\.conversations|houses/${NAME}\\.houses|locks/${NAME}\\.locks|sketches/${NAME}\\.sketch)\\.json$`
);

/** Where the files are. */
export interface Places {
	/** src/assets/data */
	data: string;
	sketches: string;
	/** src/asset.manifest.ts */
	manifest: string;
}

const folderOf = (places: Places, folder: string) => (folder === SKETCHES ? places.sketches : join(places.data, folder));
const fileOf = (places: Places, path: string) => join(folderOf(places, path.split("/")[0]), path.split("/")[1]);

export interface StoredDocument {
	/** Tells whether the file is still the one that was read. Empty for a file that is not there yet. */
	version: string;
	data: unknown;
}

export interface DocumentChange extends StoredDocument {
	/** Folder and file, such as `maps/market-square.tilemap.json`. */
	path: string;
}

/** A file is no longer the one the page has read. */
export class ConflictError extends Error {}

const versionOf = (text: string) => createHash("sha1").update(text).digest("hex");

/** A tile map with one row of tiles per line, so that a diff shows where something changed. */
export function mapText(map: { columns: number }): string {
	const kept: string[] = [];
	const keep = (text: string) => `@@${kept.push(text) - 1}@@`;
	const rowsOf = (tiles: number[]) => {
		const rows = Array.from({ length: Math.ceil(tiles.length / map.columns) }, (_, row) => tiles.slice(row * map.columns, (row + 1) * map.columns).join(", "));
		return `[\n${rows.map((row) => `\t\t\t\t${row}`).join(",\n")}\n\t\t\t]`;
	};
	const lightOf = (light: object) =>
		`{ ${Object.entries(light)
			.map(([key, value]) => `"${key}": ${JSON.stringify(value)}`)
			.join(", ")} }`;

	const text = JSON.stringify(
		map,
		(key, value) => {
			if (key === "tiles" || key === "flips") return keep(rowsOf(value));
			if (key === "lights") return value.map((light: object) => keep(lightOf(light)));
			return value;
		},
		"\t"
	);
	return `${text.replace(/"@@(\d+)@@"/g, (_, index) => kept[Number(index)])}\n`;
}

async function textOf(path: string, data: unknown): Promise<string> {
	if (path.startsWith("maps/")) return mapText(data as { columns: number });
	return format(JSON.stringify(data, null, "\t"), { ...(await resolveConfig(".prettierrc", { config: ".prettierrc" })), parser: "json", endOfLine: "lf" });
}

/**
 * The asset manifest with an entry for every document the chapters of the
 * campaign need. The game loads, and a build ships, only what is listed there.
 */
export function manifestWith(manifest: string, chapters: { id: string; map: string }[]): string {
	const lineEnd = manifest.includes("\r\n") ? "\r\n" : "\n";
	let text = manifest.replaceAll("\r\n", "\n");

	for (const { id, map } of chapters) {
		const needed = [
			{ kind: "deployment", name: id, url: `deployments/${id}.deployment.json` },
			{ kind: "houses", name: id, url: `houses/${id}.houses.json` },
			{ kind: "locks", name: id, url: `locks/${id}.locks.json` },
			{ kind: "conversations", name: id, url: `conversations/${id}.conversations.json` },
			{ kind: "map", name: map, url: `maps/${map}.tilemap.json` }
		];
		for (const { kind, name, url } of needed) {
			if (text.includes(`id: "${kind}-${name}"`)) continue;
			const last = [...text.matchAll(new RegExp(`\\t{3}\\{\\n\\t{4}id: "${kind}-[^}]*\\},\\n`, "g"))].at(-1);
			if (!last) throw new Error(`The asset manifest has no place for "${kind}-${name}"`);
			const end = last.index + last[0].length;
			text = `${text.slice(0, end)}\t\t\t{\n\t\t\t\tid: "${kind}-${name}",\n\t\t\t\ttype: "json",\n\t\t\t\turl: "/data/${url}"\n\t\t\t},\n${text.slice(end)}`;
		}
	}
	return text.replaceAll("\n", lineEnd);
}

export function readDocuments(places: Places): Record<string, StoredDocument> {
	const folders = [...FOLDERS, SKETCHES].filter((folder) => folder !== SKETCHES || existsSync(places.sketches));
	const paths = folders.flatMap((folder) =>
		readdirSync(folderOf(places, folder))
			.filter((file) => file.endsWith(".json"))
			.map((file) => `${folder}/${file}`)
	);
	return Object.fromEntries(
		paths.map((path) => {
			const text = readFileSync(fileOf(places, path), "utf8");
			return [path, { version: versionOf(text), data: JSON.parse(text) }];
		})
	);
}

/** Writes all of the changes or, when one of them cannot be, none. A changed campaign brings the asset manifest along. Returns the new versions by path. */
export async function writeDocuments(places: Places, changes: DocumentChange[]): Promise<Record<string, string>> {
	const present = readDocuments(places);
	const files: { path: string; text: string }[] = [];
	let manifestText: string | null = null;

	for (const { path, version, data } of changes) {
		if (!WRITABLE.test(path)) throw new Error(`${path} is not a document the editor may write`);
		const before = Object.hasOwn(present, path) ? present[path].version : "";
		if (before !== version) throw new ConflictError(`${path} was changed outside the editor`);

		const text = await textOf(path, data);
		// Git checks files out with the line endings of the system.
		files.push({ path, text: before && readFileSync(fileOf(places, path), "utf8").includes("\r\n") ? text.replaceAll("\n", "\r\n") : text });
		if (path === CAMPAIGN) manifestText = manifestWith(readFileSync(places.manifest, "utf8"), (data as { chapters: { id: string; map: string }[] }).chapters);
	}

	for (const { path, text } of files) {
		mkdirSync(dirname(fileOf(places, path)), { recursive: true });
		writeFileSync(fileOf(places, path), text);
	}
	if (manifestText !== null) writeFileSync(places.manifest, manifestText);
	return Object.fromEntries(files.map(({ path, text }) => [path, versionOf(text)]));
}

async function bodyOf(request: IncomingMessage): Promise<DocumentChange[]> {
	const chunks: Buffer[] = [];
	for await (const chunk of request) chunks.push(chunk as Buffer);
	return JSON.parse(Buffer.concat(chunks).toString("utf8"));
}

/** Serves the documents under /api/documents: GET reads all of them, PUT writes a list of changes. */
export function levelStore(places: Places): Plugin {
	return {
		name: "level-store",
		configureServer(server) {
			server.middlewares.use("/api/documents", async (request, response) => {
				const answer = (status: number, body: unknown) => {
					response.writeHead(status, { "Content-Type": "application/json", "Cache-Control": "no-store" });
					response.end(JSON.stringify(body));
				};

				try {
					if (request.method === "GET") return answer(200, readDocuments(places));
					if (request.method !== "PUT") return answer(405, { error: "Only GET and PUT" });
					// Another page open in the same browser must not write files here.
					if (request.headers.origin !== `http://${request.headers.host}`) return answer(403, { error: "Only the editor may save" });
					answer(200, await writeDocuments(places, await bodyOf(request)));
				} catch (error) {
					answer(error instanceof ConflictError ? 409 : 400, { error: (error as Error).message });
				}
			});
		}
	};
}
