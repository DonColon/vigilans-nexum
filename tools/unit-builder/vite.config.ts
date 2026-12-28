import { defineConfig } from "vite";

// A page for the desk only, never part of the game's build. It serves the game's
// own assets, so it always shows the layers the sprite generator wrote last.
export default defineConfig({
	root: import.meta.dirname,
	publicDir: "../../src/assets",
	server: { port: 5180, open: true }
});
