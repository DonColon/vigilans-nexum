/// <reference types="vite/client" />
// The songs of a built page, which has no server to ask. Loaded only there: on the desk
// Vite would reload the page after every save.
import type { Song } from "./song";

const files = import.meta.glob<Song>("./songs/*.song.json", { eager: true, import: "default" });

export const songs = Object.fromEntries(Object.entries(files).map(([path, song]) => [path.slice("./songs/".length, -".song.json".length), { version: "", song }]));
