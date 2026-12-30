// The form for something that does not exist yet, and the list of what was asked for. The artboard uses it too.

const byId = (id) => document.getElementById(id);
const element = (tag, properties = {}, ...children) => {
	const node = Object.assign(document.createElement(tag), properties);
	node.append(...children);
	return node;
};

function read(key) {
	try {
		return JSON.parse(localStorage.getItem(key)) ?? [];
	} catch {
		return [];
	}
}

/**
 * Sets up the form of the page.
 * - `storage`: the key the list is kept under in this browser
 * - `pattern`, `hint`: what an id looks like, and what to say when it does not
 * - `exists`: whether there is something under an id already
 * - `categories`: the ones to suggest
 * - `changed`: called whenever the list changes
 */
export function createRequests({ storage, pattern, hint, exists, categories, changed }) {
	// What was made since it was asked for is no longer missing.
	let requests = read(storage).filter(({ id }) => !exists(id));

	function save() {
		try {
			localStorage.setItem(storage, JSON.stringify(requests));
		} catch {
			// Without storage the list lasts as long as the page.
		}
		changed();
	}

	function draw() {
		byId("requests").hidden = !requests.length;
		byId("requests")
			.querySelector("ul")
			.replaceChildren(
				...requests.map((request) => {
					const remove = element("button", { className: "remove", textContent: "Remove", ariaLabel: `Remove ${request.id}` });
					remove.onclick = () => {
						requests = requests.filter((other) => other !== request);
						draw();
						save();
					};
					return element("li", {}, element("b", { textContent: request.id }), element("p", { textContent: request.description }), element("div", { className: "row" }, remove));
				})
			);
	}

	function show(open) {
		byId("add").hidden = !open;
		byId("open").ariaExpanded = String(open);
		byId("problem").textContent = "";
		byId(open ? "new-id" : "open").focus();
	}

	/** What is wrong with a request, or nothing. */
	function problemWith(id, description) {
		if (!pattern.test(id)) return hint;
		if (exists(id)) return `${id} exists already, so there is no need to ask for it.`;
		if (requests.some((request) => request.id === id)) return `${id} is on the list already.`;
		return description ? "" : "Write a description.";
	}

	byId("add").onsubmit = (event) => {
		event.preventDefault();
		const id = byId("new-id").value.trim().toLowerCase();
		const description = byId("new-description").value.trim().replace(/\s+/g, " ");
		const problem = problemWith(id, description);
		byId("problem").textContent = problem;
		if (problem) return;

		requests.push({ id, description });
		byId("add").reset();
		byId("new-id").focus();
		draw();
		save();
	};
	byId("open").onclick = () => show(byId("add").hidden);
	byId("close").onclick = () => show(false);
	byId("categories").replaceChildren(...categories.map((category) => element("option", { value: `${category}/` })));
	draw();

	return {
		count: () => requests.length,
		lines: () => requests.map(({ id, description }) => `- ${id}: ${description}`)
	};
}
