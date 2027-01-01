import { GameEvent } from "@/core/events/GameEvent";

interface BundleEvent extends GameEvent {
	bundle: string;
}

export interface BundleLoadedEvent extends BundleEvent {
	loaded: number;
	failed: number;
}

export interface BundleUnloadedEvent extends BundleEvent {
	removed: number;
}

/** One more step of a bundle is done. Every asset takes two: it is fetched, then it is set up. */
export interface BundleProgressEvent extends BundleEvent {
	current: number;
	total: number;
	progress: number;
}
