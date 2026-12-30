import { defineConfig } from "vite";

// A page for the desk, never part of the game's build. It serves the game's own
// assets, so it always shows the art the generators wrote last. The relative base
// lets the built page be hosted in any folder.
export default defineConfig({
	root: import.meta.dirname,
	base: "./",
	publicDir: "../../src/assets",
	server: { port: 5182, open: true },
	// The page reads tiles, animations and light with the game's own code.
	resolve: { tsconfigPaths: true }
});
