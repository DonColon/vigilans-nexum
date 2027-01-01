import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameState } from "@/core/GameState";
import { GameCoreService } from "@/core/service/GameCoreService";
import { startCommands } from "@/game/campaign/commands/StartCommands";
import { StartComponent } from "@/game/campaign/components/StartComponent";

/**
 * The start screen - the first thing the game shows, before the title. It is
 * up while the title is fetched, and then asks for one press: a browser plays
 * no sound before the player has touched the page, and with that touch the
 * title comes up together with its song. It is never returned to.
 *
 * Entering it announces `start:opened`, which sets the fetching off
 * ([[LoadingFlowSystem]]). The state owns the screen entity; `CampaignSystem`
 * runs its command and switches to the title.
 */
export class StartState extends GameState {
	public static readonly type = "start";

	protected commands = [...startCommands];

	@GameCoreService(World)
	private world!: World;

	@GameCoreService(EventBus)
	private events!: EventBus;

	private screen: Entity | null = null;

	public onEnter(): void {
		this.screen = this.world.createEntity();
		this.screen.addComponent(StartComponent, StartComponent.open());

		this.resetCommands();
		this.events.dispatch("start:opened", {});
	}

	public onExit(): void {
		if (this.screen && this.world.hasEntity(this.screen.getID())) {
			this.world.unregisterEntity(this.screen);
		}

		this.screen = null;
	}

	public onPause(): void {}

	public onResume(): void {
		this.resetCommands();
	}

	public getScreen(): Entity | null {
		return this.screen;
	}
}
