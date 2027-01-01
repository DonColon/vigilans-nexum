import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { GameState } from "@/core/GameState";
import { GameCoreService } from "@/core/service/GameCoreService";
import { StaffCastComponent, StaffCastData } from "@/game/staff/components/StaffCastComponent";

/**
 * On the stack while a staff is raised, so the map and every command freeze.
 * It owns nothing but the cast; `StaffCastSystem` runs the clock and pops the
 * state when the staff takes effect.
 */
export class StaffCastState extends GameState {
	public static readonly type = "staff-cast";

	@GameCoreService(World)
	private world!: World;

	private pending: StaffCastData | null = null;
	private cast: Entity | null = null;

	public request(data: StaffCastData): void {
		this.pending = data;
	}

	public onEnter(): void {
		if (this.pending === null) {
			return;
		}

		this.cast = this.world.createEntity();
		this.cast.addComponent(StaffCastComponent, this.pending);
		this.pending = null;

		this.resetCommands();
	}

	public onExit(): void {
		if (this.cast && this.world.hasEntity(this.cast.getID())) {
			this.world.unregisterEntity(this.cast);
		}

		this.cast = null;
	}

	public onPause(): void {}

	public onResume(): void {
		this.resetCommands();
	}

	public getCast(): Entity | null {
		return this.cast;
	}
}
