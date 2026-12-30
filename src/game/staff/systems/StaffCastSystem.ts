import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { GameCoreService } from "@/core/service/GameCoreService";
import { ChargeKind, CombatAnimationComponent } from "@/game/combat/components/CombatAnimationComponent";
import { StaffCastComponent } from "@/game/staff/components/StaffCastComponent";
import { StaffCastState } from "@/game/staff/states/StaffCastState";
import { staffCastFrame } from "@/game/staff/view/StaffCast";
import { UnitComponent } from "@/game/units/components/UnitComponent";
import { facingTowards } from "@/game/units/content/Facing";
import { PopKind } from "@/game/units/components/UnitPopComponent";
import { tileOf, unitById, unitsInWorld } from "@/game/units/rules/UnitLookup";

/**
 * Runs the cast of a staff: advances the clock on the [[StaffCastComponent]]
 * and writes the healer's [[CombatAnimationComponent]], which the renderer
 * reads. At its end it clears the healer, pops the [[StaffCastState]] and
 * reports `staff:landed`, on which the staff takes effect.
 */
export class StaffCastSystem extends UpdateSystem {
	@GameCoreService(GameStateManager)
	private stateManager!: GameStateManager;

	@GameCoreService(EventBus)
	private eventBus!: EventBus;

	@GameCoreService(World)
	private world!: World;

	public initialize(): this {
		return this;
	}

	public execute(elapsed: number): void {
		const state = this.stateManager.peek();
		const cast = state instanceof StaffCastState ? state.getCast() : null;

		if (cast === null) {
			return;
		}

		const component = cast.getComponent(StaffCastComponent);
		const data = { ...component.read(), elapsed: component.read().elapsed + elapsed };
		const { unitId, targetId, staffId } = data;
		const units = unitsInWorld(this.world);
		const healer = unitById(units, unitId);
		const target = unitById(units, targetId);
		const { offsetRow, charge, done } = staffCastFrame(data.elapsed);

		component.update(data);

		if (done) {
			if (healer?.hasComponent(CombatAnimationComponent)) {
				healer.removeComponent(CombatAnimationComponent);
			}

			this.stateManager.pop();
			this.eventBus.dispatch("staff:landed", { unitId, targetId, staffId });
			return;
		}

		if (healer === null || target === null) {
			return;
		}

		const pose = {
			facing: facingTowards(tileOf(healer), tileOf(target)),
			offsetColumn: 0,
			offsetRow,
			flash: 0,
			critFlash: 0,
			charge,
			chargeKind: ChargeKind.HEAL,
			hp: healer.getComponent(UnitComponent).read().currentHP,
			alpha: 1,
			popText: "",
			popKind: PopKind.HEAL,
			popAge: 0
		};

		if (healer.hasComponent(CombatAnimationComponent)) {
			healer.getComponent(CombatAnimationComponent).update(pose);
		} else {
			healer.addComponent(CombatAnimationComponent, pose);
		}
	}
}
