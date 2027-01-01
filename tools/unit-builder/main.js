import { bodyFor, classesFor, compose } from "./compose.ts";

const LAYERS = "/sprites/modular";
const TIERS = [
	["Citizen and base", ["citizen", "base"]],
	["Intermediate and advanced", ["intermediate", "advanced"]],
	["Master classes", ["master"]]
];
const TITLED = ["dardan", "hasan"];

const byId = (id) => document.getElementById(id);
const label = (id) =>
	id
		.split(/[-_]/)
		.map((word) => word[0].toUpperCase() + word.slice(1))
		.join(" ");
const fill = (select, options) => select.replaceChildren(...options.map(([value, text]) => new Option(text, value)));
const context = (canvas) => canvas.getContext("2d", { willReadFrequently: true });

const loadImage = (url) =>
	new Promise((resolve, reject) => {
		const image = new Image();
		image.onload = () => resolve(image);
		image.onerror = () => reject(new Error(`Could not load ${url}`));
		image.src = url;
	});

async function loadGroup(group, ids) {
	const images = await Promise.all(ids.map((id) => loadImage(`${LAYERS}/${group}/${id}.png`)));
	return Object.fromEntries(ids.map((id, i) => [id, images[i]]));
}

const data = await (await fetch(`${LAYERS}/modular.json`)).json();
const [bodies, heads, weapons, mounts, ...shadows] = await Promise.all([
	loadGroup("bodies", Object.keys(data.bodies)),
	loadGroup("heads", Object.keys(data.heads)),
	loadGroup("weapons", data.weapons),
	loadGroup("mounts", Object.keys(data.mounts)),
	loadImage(`${LAYERS}/shadow-small.png`),
	loadImage(`${LAYERS}/shadow-large.png`)
]);
const images = { bodies, heads, weapons, mounts, shadows };

const figures = Object.keys(data.heads);
const state = { figure: "dardan", class: "sword-saint", weapon: "sword", mount: "", team: "blue" };
const stage = [...document.querySelectorAll("#stage canvas")].map(context);
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
let step = 0;

function unit(figure, className) {
	const chosen = className === state.class;
	const defaults = data.classes[className];
	return {
		head: figure,
		body: bodyFor(data, figure, className),
		weapon: chosen ? state.weapon : defaults.weapon,
		mount: chosen ? state.mount : defaults.mount,
		team: state.team
	};
}

function drawStage() {
	stage.forEach((ctx, row) => compose(ctx, data, images, unit(state.figure, state.class), row, step % 4));
}

function tile(figure, className, text, pressed, change) {
	const item = document.createElement("li");
	const button = document.createElement("button");
	const canvas = document.createElement("canvas");
	canvas.width = canvas.height = data.frame;
	button.type = "button";
	button.setAttribute("aria-pressed", pressed);
	button.append(canvas, text);
	button.onclick = () => update(change);
	item.append(button);
	compose(context(canvas), data, images, unit(figure, className), 0, 0);
	return item;
}

function hint(figure, className) {
	if (data.uniques[figure]?.[className]) return `Only ${label(figure)} wears this body.`;
	if (data.paths[figure])
		return `${label(figure)} follows a fixed class path, with a body of their own in the master class.`;
	if (TITLED.includes(figure))
		return `${label(figure)} wears the regular class body here, and a variant of their own in every master class.`;
	return "The body comes from the class, the head from the figure.";
}

function render() {
	const classes = classesFor(data, state.figure);
	const title = TITLED.includes(state.figure) && data.classes[state.class].title;

	byId("class").replaceChildren(
		...TIERS.map(([name, tiers]) => [name, classes.filter((id) => tiers.includes(data.classes[id].tier))])
			.filter(([, ids]) => ids.length)
			.map(([name, ids]) => {
				const group = document.createElement("optgroup");
				group.label = name;
				group.append(...ids.map((id) => new Option(label(id), id)));
				return group;
			})
	);
	for (const key in state) byId(key).value = state[key];

	byId("title").textContent =
		`${label(state.figure)}, ${label(state.class)}` +
		(title ? ` (“${title}”)` : "") +
		(state.mount ? `, riding a ${label(state.mount)}` : "");
	byId("hint").textContent = hint(state.figure, state.class);
	byId("figures").replaceChildren(
		...figures
			.filter((figure) => classesFor(data, figure).includes(state.class))
			.map((figure) => tile(figure, state.class, label(figure), figure === state.figure, { figure }))
	);
	byId("classes-heading").textContent = data.paths[state.figure]
		? `The class path of ${label(state.figure)}`
		: `${label(state.figure)} in every class`;
	byId("classes").replaceChildren(
		...classes.map((id) => tile(state.figure, id, label(id), id === state.class, { class: id }))
	);
	drawStage();
}

function update(change) {
	const next = { ...change };
	Object.assign(state, next);
	const classes = classesFor(data, state.figure);
	if (!classes.includes(state.class)) next.class = state.class = classes[0];
	if ("class" in next) {
		state.weapon = data.classes[state.class].weapon;
		state.mount = data.classes[state.class].mount || "";
	}
	render();
}

fill(byId("figure"), figures.map((id) => [id, label(id)]));
fill(byId("weapon"), [["", "None"], ...data.weapons.map((id) => [id, label(id)])]);
fill(byId("mount"), [["", "On foot"], ...Object.keys(data.mounts).map((id) => [id, label(id)])]);
fill(byId("team"), Object.keys(data.colors.team).map((id) => [id, label(id)]));
for (const key in state) byId(key).addEventListener("change", (event) => update({ [key]: event.target.value }));

render();
document.body.dataset.ready = "true";
setInterval(() => {
	if (reducedMotion.matches) return;
	step++;
	drawStage();
}, 190);
