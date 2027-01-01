import { expect, suite, test } from "vitest";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { basename, join } from "node:path";

/**
 * The game points at the design document it implements: `@see wiki/...` on a
 * feature class, a `wiki` field in a content document. A page that is renamed
 * or removed has to take its references along.
 */
suite("Wiki References Test Suite", () => {
	const filesIn = (directory: string, extension: string) =>
		readdirSync(directory, { recursive: true, encoding: "utf8" })
			.filter((path) => path.endsWith(extension))
			.map((path) => join(directory, path).replaceAll("\\", "/"));

	// existsSync ignores upper and lower case on Windows, CI on Linux does not.
	const pages = new Set(filesIn("wiki", ".md"));

	test("every page the code names exists", () => {
		const references = filesIn("src", ".ts").flatMap((file) => [...readFileSync(file, "utf8").matchAll(/\bwiki\/[\w./-]+\.md\b/g)].map(([page]) => ({ file, page })));

		expect(references).not.toHaveLength(0);
		expect(references.filter(({ page }) => !pages.has(page))).toEqual([]);
	});

	test("every page a content document names exists", () => {
		const references = filesIn("src/assets/data", ".json")
			.map((file) => ({ file, page: JSON.parse(readFileSync(file, "utf8")).wiki }))
			.filter(({ page }) => page !== undefined);

		expect(references).not.toHaveLength(0);
		expect(references.filter(({ page }) => !pages.has(`wiki/${page}`))).toEqual([]);
	});

	test("the sheet of every playable character names their page", () => {
		const missing = [...pages]
			.filter((page) => page.startsWith("wiki/story/characters/playable/"))
			.map((page) => ({ page, sheet: `src/assets/data/units/${basename(page, ".md").toLowerCase()}.unit.json` }))
			.filter(({ sheet }) => existsSync(sheet))
			.filter(({ page, sheet }) => `wiki/${JSON.parse(readFileSync(sheet, "utf8")).wiki}` !== page);

		expect(missing).toEqual([]);
	});
});
