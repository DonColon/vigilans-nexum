import { defineConfig } from "vite";
import { levelStore } from "./store.ts";

// A page for the desk, never part of the game's build. It shows the game's own
// documents and art, and its server writes changed documents back to src/assets.
export default defineConfig({
	root: import.meta.dirname,
	publicDir: "../../src/assets",
	server: { port: 5183, open: true },
	// The page reads maps, deployments and light with the game's own code.
	resolve: { tsconfigPaths: true },
	plugins: [levelStore({ data: "src/assets/data", sketches: "tools/level-editor/sketches", manifest: "src/asset.manifest.ts" })]
});
