// What the artboard shows: one card per unit and per family of tiles. Nothing here touches the page.

/** Tiles in a row of a card. */
const CARD_COLUMNS = 8;

/** Families whose names do not simply end in a number. */
const FAMILIES = [
	/^inner_wall_[a-z]+/,
	/^bridge_[a-z]+_[hv]/,
	/^stairs/,
	/^ui/,
	/^thread/,
	/^shadows/,
	/^railing/,
	/^prow/,
	/^hull_side/,
	/^jetty_threshold/,
	/^plank_[hv]/,
	/^ship_tip/,
	/^thysia_trim/
];

/** An area that brings out edges, corners and insides of an autotile. */
const PATCH = ["##.#####", "########", ".###.###", "####.##.", "#######.", "..#..###"];

/** The same for lines, whose tiles only know their four neighbours. */
const LINES = ["####.#..", "#..#.###", "######.#", "#..#....", "####.##."];

/** Pieces of a house, laid out the way they are put together. */
const HOUSE = ["roof_tl roof_tm roof_tr", "roof_ml roof_mm roof_mr", "roof_bl roof_bm roof_br", "wall_upper_l wall_upper_m wall_upper_r", "wall_lower_l wall_lower_m wall_lower_r"].map((row) =>
	row.split(" ")
);

const words = (text) => text.replace(/[-_]/g, " ");
const title = (text) => text[0].toUpperCase() + words(text.slice(1));

/** Packs pieces into rows from left to right, below `top`. */
function pack(names, index, top = 0, left = 0) {
	let x = left;
	let y = top;
	let height = 0;

	return names.map((name) => {
		const { width } = index[name];
		if (x > left && x + width > CARD_COLUMNS) {
			x = left;
			y += height;
			height = 0;
		}
		const piece = { name, x, y };
		x += width;
		height = Math.max(height, index[name].height);
		return piece;
	});
}

const DIRECTIONS = { n: [0, -1], ne: [1, -1], e: [1, 0], se: [1, 1], s: [0, 1], sw: [-1, 1], w: [-1, 0], nw: [-1, -1] };

/** Neighbours of an autotile as bits; a corner counts only between two filled sides. */
function blobMask(filled) {
	const { n, ne, e, se, s, sw, w, nw } = filled;
	return [n, n && ne && e, e, s && se && e, s, s && sw && w, w, n && nw && w].reduce((mask, set, bit) => mask | (set ? 1 << bit : 0), 0);
}

const lineMask = ({ n, e, s, w }) => [n, e, s, w].reduce((mask, set, bit) => mask | (set ? 1 << bit : 0), 0);

/** Lays a shape out in the tiles that join each other, and the tiles it does not need below it. */
function joined(names, index, shape, maskOf) {
	const family = names[0].replace(/_\d+$/, "");
	const pieces = shape.flatMap((row, y) =>
		[...row].flatMap((cell, x) => {
			if (cell !== "#") return [];
			const filled = Object.fromEntries(Object.entries(DIRECTIONS).map(([side, [dx, dy]]) => [side, shape[y + dy]?.[x + dx] === "#"]));
			return [{ name: `${family}_${maskOf(filled)}`, x, y }];
		})
	);
	const shown = new Set(pieces.map(({ name }) => name));
	return [
		...pieces,
		...pack(
			names.filter((name) => !shown.has(name)),
			index,
			shape.length + 1
		)
	];
}

function house(names, index) {
	const style = names[0].replace(/_roof_tl$/, "");
	const built = HOUSE.flatMap((row, y) => row.map((part, x) => ({ name: `${style}_${part}`, x, y })));
	const shown = new Set(built.map(({ name }) => name));
	return [
		...built,
		...pack(
			names.filter((name) => !shown.has(name)),
			index,
			0,
			HOUSE[0].length + 1
		)
	];
}

/** The card a tile belongs to: its section, its family and how the family is laid out. */
function familyOf(name, group) {
	const [, kind, rest] = group.match(/^(auto|line|house)_(.+)$/) ?? [];
	if (kind === "auto") return { section: "Autotiles", family: rest, lay: (names, index) => joined(names, index, PATCH, blobMask) };
	if (kind === "line") return { section: "Fences and walls", family: rest, lay: (names, index) => joined(names, index, LINES, lineMask) };
	if (kind === "house") return { section: "Houses", family: `house_${rest}`, lay: house };

	const pattern = FAMILIES.find((candidate) => candidate.test(name));
	return { section: title(group), family: pattern ? name.match(pattern)[0] : name.replace(/_?\d+$/, ""), lay: pack };
}

/** One card per family of tiles; `index` is vigilans-24.index.json. Positions are in tiles. */
export function tileCards(index) {
	const families = new Map();

	for (const [name, { group }] of Object.entries(index)) {
		const { section, family, lay } = familyOf(name, group);
		const id = `tile/${family}`;
		if (!families.has(id)) families.set(id, { id, section, lay, names: [] });
		families.get(id).names.push(name);
	}

	return [...families.values()].map(({ id, section, lay, names }) => {
		const pieces = lay(names, index);
		return {
			id,
			kind: "tile",
			section,
			pieces,
			columns: Math.max(...pieces.map(({ name, x }) => x + index[name].width)),
			rows: Math.max(...pieces.map(({ name, y }) => y + index[name].height)),
			description: `${names.length} ${names.length === 1 ? "tile" : "tiles"}, ${[...new Set(names.map((name) => index[name].terrain ?? "no terrain"))].join(", ")}`,
			search: names.join(" ")
		};
	});
}

/** One card per finished sprite, and per class, head, weapon, mount and own body of the layers. */
export function unitCards({ sprites }, modular) {
	const { classes, heads, mounts, uniques, weapons } = modular;
	const wearing = (test) => Object.keys(classes).find((id) => test(classes[id]));
	const worn = (head, className, changes) => ({ head, body: classes[className].body, weapon: classes[className].weapon, mount: classes[className].mount, ...changes });
	const card = (id, section, description, unit) => ({ id, kind: "unit", section, description, unit, search: "" });

	return [
		...sprites.map(({ id, frame }) => ({ id, kind: "unit", section: title(id.split("/")[0]), description: `Finished sprite, ${frame} × ${frame}`, frame, search: "" })),
		...Object.keys(classes).map((id) => card(`class/${id}`, "Classes", `${title(classes[id].tier)} class, with its weapon${classes[id].mount ? " and mount" : ""}`, worn("generic-man", id))),
		...Object.keys(heads).map((id) => card(`head/${id}`, "Heads", "On the body of a citizen", worn(id, "citizen", { weapon: null }))),
		...weapons.map((id) => {
			const className = wearing(({ weapon, mount }) => weapon === id && !mount) ?? "citizen";
			return card(`weapon/${id}`, "Weapons", `In the hand of a ${words(className)}`, worn("generic-man", className, { weapon: id }));
		}),
		...Object.keys(mounts).map((id) => {
			const className = wearing(({ mount }) => mount === id) ?? "citizen";
			return card(`mount/${id}`, "Mounts", `Ridden by a ${words(className)}`, worn("generic-man", className, { mount: id }));
		}),
		...Object.entries(uniques).flatMap(([figure, bodies]) =>
			Object.entries(bodies).map(([className, body]) => card(`own-body/${figure}/${className}`, `Own bodies of ${title(figure)}`, `As ${words(className)}`, worn(figure, className, { body })))
		)
	];
}
