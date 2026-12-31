// A rough idea of a level: areas, notes and a few sentences. The game never reads it. Nothing here touches the page.
import type { GridArea } from "../../src/game/map/components/GridComponent";
import type { Cell } from "./tiles";

export interface SketchNote extends GridArea {
	text: string;
}

export interface SketchDocument {
	format: "vigilans-sketch";
	version: 1;
	/** What the level is about, in a few sentences. */
	idea: string;
	/** A line for each row of the map, a letter of `BRUSHES` for each tile. Empty until something is drawn. */
	ground: string[];
	notes: SketchNote[];
}

export const NOTHING = ".";
/** What can be drawn, by the letter it is written down as. */
export const BRUSHES: Record<string, { name: string; color: string }> = {
	f: { name: "Forest", color: "#1f8a42" },
	w: { name: "Water", color: "#2f7fe0" },
	p: { name: "Path", color: "#e0b368" },
	"#": { name: "Wall", color: "#5b5470" },
	h: { name: "House", color: "#d8573f" },
	m: { name: "Mountain", color: "#96633a" }
};

export const emptySketch = (): SketchDocument => ({ format: "vigilans-sketch", version: 1, idea: "", ground: [], notes: [] });

export function parseSketch(document: SketchDocument): SketchDocument {
	if (document.format !== "vigilans-sketch" || document.version !== 1) throw new Error("This is not a sketch the editor can read");
	return document;
}

/** The letter on a tile. A map that grew has tiles the sketch does not know. */
export const drawnAt = ({ ground }: SketchDocument, column: number, row: number): string => ground[row]?.[column] ?? NOTHING;

/** Draws on tiles; those outside the map are left out. The sketch takes the size of the map. */
export function drawSketch(sketch: SketchDocument, size: { columns: number; rows: number }, cells: Cell[], letter: string): void {
	const lines = Array.from({ length: size.rows }, (_, row) => Array.from({ length: size.columns }, (_, column) => drawnAt(sketch, column, row)));
	for (const [column, row] of cells) if (lines[row]?.[column] !== undefined) lines[row][column] = letter;
	const isEmpty = lines.every((line) => line.every((each) => each === NOTHING));
	sketch.ground = isEmpty ? [] : lines.map((line) => line.join(""));
}

/** The tiles a pen of a thickness covers around a place. */
export const underPen = (column: number, row: number, thickness: number): Cell[] =>
	Array.from({ length: thickness * thickness }, (_, i) => [column - Math.floor(thickness / 2) + (i % thickness), row - Math.floor(thickness / 2) + Math.floor(i / thickness)]);

const isInside = (area: GridArea, column: number, row: number) => column >= area.column && row >= area.row && column < area.column + area.columns && row < area.row + area.rows;
/** The note at a place, the one added last if there are several, or -1. */
export const noteAt = ({ notes }: SketchDocument, column: number, row: number): number => notes.findLastIndex((note) => isInside(note, column, row));

const span = (start: number, length: number) => (length === 1 ? `${start}` : `${start}-${start + length - 1}`);

export interface SketchContext {
	battle: string;
	map: string;
	columns: number;
	rows: number;
	/** Whoever stands on the map, with the side they are on. */
	units: { id: string; side: string; column: number; row: number }[];
	/** Whether the files are behind what is written here. */
	isUnsaved: boolean;
}

/** The sketch as text, to hand it over. */
export function sketchText(sketch: SketchDocument, { battle, map, columns, rows, units, isUnsaved }: SketchContext): string {
	const list = (heading: string, lines: string[]) => (lines.length ? ["", heading, ...lines] : []);
	const used = Object.entries(BRUSHES).filter(([letter]) => sketch.ground.some((line) => line.includes(letter)));
	const legend = [...used.map(([letter, { name }]) => `${letter} ${name.toLowerCase()}`), `${NOTHING} not drawn`].join(", ");

	return [
		`Level sketch: ${battle}`,
		"",
		`- Map: ${map}, ${columns} × ${rows} tiles, places as column, row from 0, 0 at the top left`,
		`- Files: tools/level-editor/sketches/${battle}.sketch.json, src/assets/data/deployments/${battle}.deployment.json, src/assets/data/maps/${map}.tilemap.json`,
		...(isUnsaved ? ["- Not everything is saved: this text is newer than the files"] : []),
		...list("Idea", sketch.idea ? [sketch.idea] : []),
		...list(
			"Notes",
			sketch.notes.map((note, i) => `${i + 1}. Columns ${span(note.column, note.columns)}, rows ${span(note.row, note.rows)}: ${note.text || "no text"}`)
		),
		...list(
			"Units",
			units.map(({ id, side, column, row }) => `- ${id} (${side}): ${column}, ${row}`)
		),
		...(used.length ? list(`Drawing (${legend})`, ["```", ...sketch.ground, "```"]) : [])
	].join("\n");
}
