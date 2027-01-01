import { AssetLoader } from "@/core/assets/AssetLoader";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { GameCoreService } from "@/core/service/GameCoreService";
import { LoadingComponent } from "@/game/campaign/components/LoadingComponent";
import { bundleAfter, TITLE_BUNDLE } from "@/game/campaign/content/Bundles";

/**
 * Fetches the game behind its first screens, one bundle after the other so
 * that the title has the line to itself:
 *
 *  - `start:opened` begins with the title's bundle; each one that has arrived
 *    (`bundleLoaded`) is followed by the next, and after the last
 *    `loading:finished` is reported.
 *  - How far it is stands in the [[LoadingComponent]], which the screens read
 *    and which is gone once everything is there.
 *  - A bundle that cannot be fetched is marked there (`loading:failed`) and
 *    fetched again when the player asks for it (`loading:retried`).
 */
export class LoadingFlowSystem extends ReactiveSystem {
	@GameCoreService(AssetLoader)
	private loader!: AssetLoader;

	public initialize(): this {
		this.subscribe("start:opened", () => this.load(TITLE_BUNDLE));
		this.subscribe("bundleProgress", (event) => this.advance(event.bundle, event.progress));
		this.subscribe("bundleLoaded", (event) => this.onLoaded(event.bundle));
		this.subscribe("loading:failed", (event) => this.onFailed(event.bundle));
		this.subscribe("loading:retried", () => this.retry());

		return this;
	}

	private load(bundle: string): void {
		const begun = LoadingComponent.begin(bundle);
		const entity = this.world.entityWith(LoadingComponent);

		if (entity === null) {
			this.world.createEntity().addComponent(LoadingComponent, begun);
		} else {
			entity.getComponent(LoadingComponent).update(begun);
		}

		// Reported as an event like everything that answers later, so nothing changes mid-frame.
		this.loader.load(bundle).catch((error: unknown) => {
			console.error(`The bundle "${bundle}" could not be loaded:`, error);
			this.events.dispatch("loading:failed", { bundle });
		});
	}

	private advance(bundle: string, progress: number): void {
		const component = this.loading(bundle);

		component?.update({ ...component.read(), progress });
	}

	private onLoaded(bundle: string): void {
		const entity = this.world.entityWith(LoadingComponent);

		if (entity === null || this.loading(bundle) === null) {
			return;
		}

		const next = bundleAfter(bundle);

		if (next !== null) {
			this.load(next);
			return;
		}

		this.world.unregisterEntity(entity);
		this.events.dispatch("loading:finished", {});
	}

	private onFailed(bundle: string): void {
		const component = this.loading(bundle);

		component?.update({ ...component.read(), failed: true });
	}

	private retry(): void {
		const data = this.world.entityWith(LoadingComponent)?.getComponent(LoadingComponent).read();

		if (data?.failed === true) {
			this.load(data.bundle);
		}
	}

	/** What is kept about this bundle, or null when it is not the one on its way. */
	private loading(bundle: string): LoadingComponent | null {
		const component = this.world.entityWith(LoadingComponent)?.getComponent(LoadingComponent) ?? null;

		return component !== null && component.read().bundle === bundle ? component : null;
	}
}
