// The parts the panels are made of.
import { element, messageOf } from "../soundboard/page";

interface FieldBase {
	label: string;
	/** Over both columns. */
	wide?: boolean;
}
interface NumberField extends FieldBase {
	type: "number";
	value: number | undefined;
	min?: number;
	max?: number;
	step?: number;
	/** A number that was cleared is undefined. */
	set: (value: number | undefined) => void;
}
interface CheckField extends FieldBase {
	type: "checkbox";
	value: boolean;
	set: (value: boolean) => void;
}
interface TextField extends FieldBase {
	type: "text" | "color";
	value: string;
	/** Id of a list of suggestions on the page. */
	list?: string;
	set: (value: string) => void;
}
interface ChoiceField extends FieldBase {
	type: "choice";
	value: string;
	options: string[];
	set: (value: string) => void;
}
export type Field = NumberField | CheckField | TextField | ChoiceField;

type WithoutSet<F> = F extends unknown ? Omit<F, "set"> : never;
/** A field before it is said what it sets. */
export type FieldShape = WithoutSet<Field>;

export const button = (label: string, onclick: () => void): HTMLButtonElement => element("button", { type: "button", textContent: label, onclick });

function inputOf(field: Field): HTMLInputElement | HTMLSelectElement {
	if (field.type === "choice") {
		const select = element("select", {}, ...field.options.map((option) => new Option(option || "as usual", option)));
		select.value = field.value;
		select.onchange = () => field.set(select.value);
		return select;
	}

	const input = element("input", { type: field.type, autocomplete: "off", spellcheck: false });
	if (field.type === "checkbox") {
		input.checked = field.value;
		input.onchange = () => field.set(input.checked);
	} else if (field.type === "number") {
		const { min, max, step = 1 } = field;
		Object.assign(input, { min: min ?? "", max: max ?? "", step, value: field.value ?? "" });
		input.onchange = () => field.set(input.value === "" ? undefined : Number(input.value));
	} else {
		if (field.list) input.setAttribute("list", field.list);
		input.value = field.value;
		input.onchange = () => field.set(input.value.trim());
	}
	return input;
}

/** Labelled inputs in two columns. */
export function fields(list: Field[]): HTMLElement {
	const labels = list.map((field) => {
		const input = inputOf(field);
		const isCheck = field.type === "checkbox";
		return element("label", { className: [isCheck && "check", field.wide && "wide"].filter(Boolean).join(" ") }, ...(isCheck ? [input, field.label] : [field.label, input]));
	});
	return element("div", { className: "fields" }, ...labels);
}

const CLOSED = "vigilans-level-editor-closed";
const closed = new Set<string>(readClosed());

function readClosed(): string[] {
	try {
		return JSON.parse(localStorage.getItem(CLOSED) ?? "[]");
	} catch {
		return [];
	}
}

/** Lets a section fold away with a click on its heading. Which ones are closed is kept in this browser. */
export function foldable(section: HTMLElement): void {
	const heading = section.querySelector("h2");
	const id = section.dataset.section ?? "";
	if (!heading) return;

	const toggle = element("button", { type: "button" }, ...heading.childNodes);
	const show = () => {
		section.classList.toggle("closed", closed.has(id));
		toggle.ariaExpanded = String(!closed.has(id));
	};
	toggle.onclick = () => {
		if (!closed.delete(id)) closed.add(id);
		show();
		try {
			localStorage.setItem(CLOSED, JSON.stringify([...closed]));
		} catch {
			// Without storage the sections stay as they are for as long as the page.
		}
	};
	heading.replaceChildren(toggle);
	show();
}

/** A part of a panel under a heading. `id` tells it from the others when the title changes. */
export function section(id: string, title: string, ...children: (Node | string)[]): HTMLElement {
	const made = element("section", { className: "section" }, element("h2", { textContent: title }), element("div", { className: "body" }, ...children));
	made.dataset.section = id;
	foldable(made);
	return made;
}

/** An entry as text, to change what has no field of its own. */
export function jsonField(entry: unknown, set: (value: unknown) => void, complain: (problem: string) => void): HTMLElement[] {
	const area = element("textarea", { value: JSON.stringify(entry, null, "\t"), spellcheck: false, ariaLabel: "Everything as JSON" });
	const apply = () => {
		let value: unknown;
		try {
			value = JSON.parse(area.value);
		} catch (error) {
			return complain(`This is not valid JSON: ${messageOf(error)}`);
		}
		if (typeof value !== "object" || value === null) return complain("An entry is written in braces: { … }");
		set(value);
	};
	return [area, button("Apply JSON", apply)];
}
