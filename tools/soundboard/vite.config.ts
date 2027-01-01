import { defineConfig } from "vite";
import { songStore } from "./store.ts";

// A page for the desk only, never part of the game's build. It serves the game's
// own assets, so it always plays the sounds the sound generator wrote last.
// The relative base lets the built page be hosted in any folder.
export default defineConfig({
	root: import.meta.dirname,
	base: "./",
	publicDir: "../../src/assets",
	server: { port: 5181, open: true },
	// On the desk the page also writes songs; a hosted page only reads them.
	plugins: [songStore("tools/soundboard/songs")]
});
