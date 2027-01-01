// Small helpers for the pages under tools/.

/** The element of an id, which has to be on the page. Name its type when more than an `HTMLElement` is needed. */
export function byId<T extends HTMLElement = HTMLElement>(id: string): T {
	const found = document.getElementById(id);
	if (!found) throw new Error(`The page has no element "${id}"`);
	return found as T;
}

export function element<K extends keyof HTMLElementTagNameMap>(tag: K, properties: Partial<HTMLElementTagNameMap[K]> = {}, ...children: (Node | string)[]): HTMLElementTagNameMap[K] {
	const node = Object.assign(document.createElement(tag), properties);
	node.append(...children);
	return node;
}

export function contextOf(canvas: HTMLCanvasElement, settings?: CanvasRenderingContext2DSettings): CanvasRenderingContext2D {
	const context = canvas.getContext("2d", settings);
	if (!context) throw new Error("This browser cannot draw on a canvas");
	return context;
}

/** What went wrong, as text: anything can be thrown. */
export const messageOf = (error: unknown): string => (error instanceof Error ? error.message : String(error));
