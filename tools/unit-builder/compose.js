// Assembles one unit from its layers (paper doll).
// `data` is src/assets/sprites/modular/modular.json, `images` the loaded layers:
// { bodies: {id: img}, heads: {id: img}, weapons: {id: img}, mounts: {id: img}, shadows: [small, large] }

/** The body for a class. Dardan, Hasan, Tifa and Aylin have variants of their own in the master classes. */
export function bodyFor(data, figure, className) {
	return data.uniques[figure]?.[className] ?? data.classes[className]?.body ?? null;
}

/** The classes a figure can take. Tifa and Aylin follow a fixed path. */
export function classesFor(data, figure) {
	return data.paths[figure] ?? Object.keys(data.classes);
}

const channels = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

/** Swaps the key colours for the team colour and the skin tone. */
function recolor(ctx, data, team, skin) {
	const { key, team: teams, skin: skins } = data.colors;
	const swaps = new Map();
	const add = (from, to) =>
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
		const swap = pixels[i + 3] && swaps.get((pixels[i] << 16) | (pixels[i + 1] << 8) | pixels[i + 2]);
		if (swap) [pixels[i], pixels[i + 1], pixels[i + 2]] = swap;
	}
	ctx.putImageData(image, 0, 0);
}

/**
 * Draws one frame onto an empty 48x48 canvas. `row` 0-3 is the view, `frame` 0-3 the step.
 * `unit` is { head, body, weapon, mount, team, skin }; weapon, mount, team and skin may be missing.
 */
export function compose(ctx, data, images, unit, row, frame) {
	const size = data.frame;
	const direction = data.viewPerRow[row];
	const view = data.views.indexOf(direction);
	const mount = unit.mount && data.mounts[unit.mount];
	const anchors = data.bodies[unit.body];
	const body = images.bodies[unit.body];
	const draw = (img, column, line, x = 0, y = 0) =>
		img && ctx.drawImage(img, column * size, line * size, size, size, x, y, size, size);

	let head, hand;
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

	const drawWeapon = () =>
		unit.weapon &&
		draw(
			images.weapons[unit.weapon],
			mount && direction === "q" ? 3 : view,
			0,
			hand[0] - data.handAnchor[0],
			hand[1] - data.handAnchor[1]
		);

	ctx.clearRect(0, 0, size, size);
	if (mount) draw(images.mounts[unit.mount], frame, row);
	if (direction === "u") drawWeapon();
	draw(body, bodyColumn, bodyRow, dx, dy);
	draw(images.heads[unit.head], view, 0, head[0] - data.headAnchor[0], head[1] - data.headAnchor[1]);
	if (mount) draw(images.mounts[unit.mount], frame, row + 4);
	if (direction !== "u") {
		drawWeapon();
		draw(body, bodyColumn, handRow, dx, dy);
	}

	recolor(ctx, data, unit.team || "blue", unit.skin || data.heads[unit.head].skin || "skin");
	ctx.globalCompositeOperation = "destination-over";
	draw(images.shadows[mount ? 1 : 0], 0, 0);
	ctx.globalCompositeOperation = "source-over";
}
