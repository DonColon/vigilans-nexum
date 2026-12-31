// Assembles one unit from its layers (paper doll).
import type { SpriteLayers } from "../../src/game/units/content/SpriteLayers";

type Points = number[][];

/** src/assets/sprites/modular/modular.json: what the game reads of it, and what only riders and the pages need. */
export interface ModularArt extends SpriteLayers {
	/** The pixel of a mounted body that sits on the mount's `seat`. */
	seat: number[];
	bodies: Record<string, { foot: { head: number[][][]; hand: number[][][] }; rider: { head: Points; hand: Points } }>;
	mounts: Record<string, { seat: number[][][] }>;
	weapons: string[];
	classes: Record<string, { tier: string; body: string; mount: string | null; weapon: string; title?: string }>;
	/** The classes of the figures that cannot take all of them. */
	paths: Record<string, string[]>;
}

type Layers = Record<string, HTMLImageElement>;

/** The loaded layers by id, and the shadows: small, large. */
export interface LayerImages {
	bodies: Layers;
	heads: Layers;
	weapons: Layers;
	mounts: Layers;
	shadows: HTMLImageElement[];
}

export interface UnitLook {
	head: string;
	body: string;
	weapon?: string | null;
	mount?: string | null;
	team?: string;
	skin?: string;
}

/** The body for a class. Dardan, Hasan, Tifa and Aylin have variants of their own in the master classes. */
export function bodyFor(data: ModularArt, figure: string, className: string): string | null {
	return data.uniques[figure]?.[className] ?? data.classes[className]?.body ?? null;
}

/** The classes a figure can take. Tifa and Aylin follow a fixed path. */
export function classesFor(data: ModularArt, figure: string): string[] {
	return data.paths[figure] ?? Object.keys(data.classes);
}

const channels = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

/** Swaps the key colours for the team colour and the skin tone. */
function recolor(ctx: CanvasRenderingContext2D, data: ModularArt, team: string, skin: string): void {
	const { key, team: teams, skin: skins } = data.colors;
	const swaps = new Map<number, number[]>();
	const add = (from: string[], to: string[]) =>
		from.forEach((color, i) => {
			const [r, g, b] = channels(color);
			swaps.set((r << 16) | (g << 8) | b, channels(to[i]));
		});

	add(key.team, teams[team].team);
	add(key.team2, teams[team].team2);
	add(key.skin, skins[skin]);

	const image = ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height);
	const pixels = image.data;

	for (let i = 0; i < pixels.length; i += 4) {
		const swap = pixels[i + 3] ? swaps.get((pixels[i] << 16) | (pixels[i + 1] << 8) | pixels[i + 2]) : undefined;
		if (swap) [pixels[i], pixels[i + 1], pixels[i + 2]] = swap;
	}
	ctx.putImageData(image, 0, 0);
}

/**
 * Draws one frame onto an empty 48x48 canvas. `row` 0-3 is the view, `frame` 0-3 the step.
 */
export function compose(ctx: CanvasRenderingContext2D, data: ModularArt, images: LayerImages, unit: UnitLook, row: number, frame: number): void {
	const size = data.frame;
	const direction = data.viewPerRow[row];
	const view = data.views.indexOf(direction);
	const mount = unit.mount ? data.mounts[unit.mount] : null;
	const mountImage = unit.mount ? images.mounts[unit.mount] : undefined;
	const anchors = data.bodies[unit.body];
	const body = images.bodies[unit.body];
	const draw = (img: HTMLImageElement | undefined, column: number, line: number, x = 0, y = 0) => img && ctx.drawImage(img, column * size, line * size, size, size, x, y, size, size);

	let head: number[];
	let hand: number[];
	let dx = 0;
	let dy = 0;
	let bodyRow = row;
	let bodyColumn = frame;
	let handRow = row + 4;

	if (mount) {
		const [seatX, seatY] = mount.seat[row][frame];
		const riderHead = anchors.rider.head[view];
		const riderHand = anchors.rider.hand[view];
		head = [seatX + riderHead[0], seatY + riderHead[1]];
		hand = [seatX + riderHand[0], seatY + riderHand[1]];
		dx = seatX - data.seat[0];
		dy = seatY - data.seat[1];
		bodyRow = 8;
		bodyColumn = view;
		handRow = 9;
	} else {
		head = anchors.foot.head[row][frame];
		hand = anchors.foot.hand[row][frame];
	}

	const drawWeapon = () => unit.weapon && draw(images.weapons[unit.weapon], mount && direction === "q" ? 3 : view, 0, hand[0] - data.handAnchor[0], hand[1] - data.handAnchor[1]);

	ctx.clearRect(0, 0, size, size);
	draw(mountImage, frame, row);
	if (direction === "u") drawWeapon();
	draw(body, bodyColumn, bodyRow, dx, dy);
	draw(images.heads[unit.head], view, 0, head[0] - data.headAnchor[0], head[1] - data.headAnchor[1]);
	draw(mountImage, frame, row + 4);
	if (direction !== "u") {
		drawWeapon();
		draw(body, bodyColumn, handRow, dx, dy);
	}

	recolor(ctx, data, unit.team || "blue", unit.skin || data.heads[unit.head].skin || "skin");
	ctx.globalCompositeOperation = "destination-over";
	draw(images.shadows[mount ? 1 : 0], 0, 0);
	ctx.globalCompositeOperation = "source-over";
}
