/**
 * The layers a unit's figure is put together from, as
 * `tools/art-generator/sprites` writes them to `sprites/modular/modular.json`.
 * Only what a unit on foot needs is described here: no class of the game rides
 * yet. `tools/unit-builder/compose.js` puts the same layers together, mounts
 * included.
 */
export interface SpriteLayers {
	/** Edge length of a frame in pixels. */
	frame: number;
	/** The pixel of a frame that stands on the ground. */
	foot: [number, number];
	/** The pixel of a head layer that goes onto the body's `head` point, and of a weapon layer onto its `hand`. */
	headAnchor: [number, number];
	handAnchor: [number, number];
	/** Which view each of the four rows shows: `q` diagonal, `d` from the front, `u` from behind. */
	viewPerRow: string[];
	/** The order of the views in the columns of a head or weapon layer. */
	views: string[];
	colors: {
		/** The colours the layers are drawn in, to be swapped. */
		key: { team: string[]; team2: string[]; skin: string[] };
		team: Record<string, { team: string[]; team2: string[] }>;
		skin: Record<string, string[]>;
	};
	/** Where head and hand are, per body, row and step. */
	bodies: Record<string, { foot: { head: number[][][]; hand: number[][][] } }>;
	heads: Record<string, { skin: string | null }>;
	/** The body a class wears, and the mount it rides. */
	classes: Record<string, { body: string; mount: string | null }>;
	/** Bodies only one figure wears, per head and class. */
	uniques: Record<string, Record<string, string>>;
}

/** The body under a head in a class: the figure's own when it has one, else what everybody of the class wears. */
export function bodyOf({ classes, uniques }: Pick<SpriteLayers, "classes" | "uniques">, head: string, className: string): string | null {
	return uniques[head]?.[className] ?? classes[className]?.body ?? null;
}

/** Asset ids of the layers, the finished figures and the description of the layers. */
export const SpriteAssets = {
	layers: "sprite-layers",
	shadow: "sprite-shadow",
	body: (id: string) => `sprite-body-${id}`,
	head: (id: string) => `sprite-head-${id}`,
	weapon: (id: string) => `sprite-weapon-${id}`,
	figure: (id: string) => `sprite-figure-${id}`
} as const;

/** Steps in a row of a figure, and the rows: idle, walking down, walking left, walking up. */
export const SPRITE_STEPS = 4;
export const SPRITE_ROWS = 4;

/** A finished figure is a sheet of its own: smaller frames, the foot at another pixel. */
export const FIGURE_FRAME = 32;
export const FIGURE_FOOT: readonly [number, number] = [16, 29];

/**
 * Whether a unit's `sprite` names a finished figure rather than a head to put
 * on the body of its class: figures are listed as `<group>/<name>`.
 */
export function isFigure(sprite: string): boolean {
	return sprite.includes("/");
}

/** One layer to draw into a frame: the sheet, the tile of it, and where the tile goes. */
export interface SpritePart {
	sheet: string;
	tile: number;
	x: number;
	y: number;
}

/** What a unit wears: the body of its class, its own head, the weapon in its hand or null. */
export interface SpriteOutfit {
	body: string;
	head: string;
	weapon: string | null;
}

/** The layers of one frame in the order they are painted. From behind, the weapon is hidden by the body. */
export function spriteParts(layers: SpriteLayers, { body, head, weapon }: SpriteOutfit, row: number, step: number): SpritePart[] {
	const view = layers.views.indexOf(layers.viewPerRow[row]);
	const fromBehind = layers.viewPerRow[row] === "u";
	const anchors = layers.bodies[body].foot;
	const [headX, headY] = anchors.head[row][step];
	const [handX, handY] = anchors.hand[row][step];

	const figure: SpritePart[] = [
		{ sheet: SpriteAssets.body(body), tile: row * SPRITE_STEPS + step, x: 0, y: 0 },
		{ sheet: SpriteAssets.head(head), tile: view, x: headX - layers.headAnchor[0], y: headY - layers.headAnchor[1] }
	];

	if (weapon === null) {
		return fromBehind ? figure : [...figure, handOf(body, row, step)];
	}

	const held: SpritePart = { sheet: SpriteAssets.weapon(weapon), tile: view, x: handX - layers.handAnchor[0], y: handY - layers.handAnchor[1] };

	return fromBehind ? [held, ...figure] : [...figure, held, handOf(body, row, step)];
}

/** The hand, drawn over what it holds: the four rows below the body's own. */
function handOf(body: string, row: number, step: number): SpritePart {
	return { sheet: SpriteAssets.body(body), tile: (row + SPRITE_ROWS) * SPRITE_STEPS + step, x: 0, y: 0 };
}

const packed = (color: string): number => parseInt(color.slice(1), 16);

/** Which colour becomes which for a side and a skin tone, both as `0xrrggbb`. */
export function spriteColors({ colors }: SpriteLayers, team: string, skin: string): Map<number, number> {
	const swaps = new Map<number, number>();
	const swap = (from: string[], to: string[]) => from.forEach((color, shade) => swaps.set(packed(color), packed(to[shade])));

	swap(colors.key.team, colors.team[team].team);
	swap(colors.key.team2, colors.team[team].team2);
	swap(colors.key.skin, colors.skin[skin]);

	return swaps;
}

/** Swaps the colours of RGBA pixels in place. */
export function recolour(pixels: Uint8ClampedArray, swaps: ReadonlyMap<number, number>): void {
	for (let at = 0; at < pixels.length; at += 4) {
		const swap = pixels[at + 3] === 0 ? undefined : swaps.get((pixels[at] << 16) | (pixels[at + 1] << 8) | pixels[at + 2]);

		if (swap !== undefined) {
			pixels[at] = swap >> 16;
			pixels[at + 1] = (swap >> 8) & 0xff;
			pixels[at + 2] = swap & 0xff;
		}
	}
}

/** Takes the colour out of RGBA pixels and darkens them a little - a unit that has acted. */
export function drain(pixels: Uint8ClampedArray): void {
	for (let at = 0; at < pixels.length; at += 4) {
		const grey = (pixels[at] * 0.3 + pixels[at + 1] * 0.59 + pixels[at + 2] * 0.11) * 0.8;

		pixels[at] = grey;
		pixels[at + 1] = grey;
		pixels[at + 2] = grey;
	}
}
