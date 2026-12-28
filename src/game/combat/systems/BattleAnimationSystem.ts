import { Entity } from "@/core/ecs/Entity";
import { Query } from "@/core/ecs/Query";
import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { GameCoreService } from "@/core/service/GameCoreService";
import { UnitComponent } from "@/game/units/components/UnitComponent";
import { Facing, facingTowards } from "@/game/units/content/Facing";
import { unitById } from "@/game/units/rules/UnitLookup";
import { BattleAnimationComponent } from "@/game/combat/components/BattleAnimationComponent";
import { CombatAnimationComponent } from "@/game/combat/components/CombatAnimationComponent";
import { battleAnimationFrame, BattleAnimationFrame } from "@/game/combat/view/BattleAnimation";
import { BattleAnimationState } from "@/game/combat/states/BattleAnimationState";

/**
 * Runs the fight animation: advances the clock on the [[BattleAnimationComponent]],
 * writes the per-token [[CombatAnimationComponent]] the renderer reads, and when
 * every swing has played, clears the tokens, reports the deaths (`unit:died`),
 * pops the [[BattleAnimationState]] and fires `combat:resolved`.
 *
 * The HP and weapon-use changes were already applied by CombatFeature - this
 * only delays the *visual* and takes fallen units off the map afterwards.
 */
export class BattleAnimationSystem extends UpdateSystem {
	@GameCoreService(GameStateManager)
	private stateManager!: GameStateManager;

	@GameCoreService(EventBus)
	private eventBus!: EventBus;

	public initialize(): this {
		this.queries = {
			units: new Query({ allowlist: [UnitComponent] })
		};

		return this;
	}

	public execute(elapsed: number): void {
		const state = this.stateManager.peek();

		if (!(state instanceof BattleAnimationState)) {
			return;
		}

		const entity = state.getAnimation();

		if (entity === null) {
			return;
		}

		const component = entity.getComponent(BattleAnimationComponent);
		const data = component.read();

		const units = this.queries.units.getResult();
		const attacker = unitById(units, data.attackerId);
		const defender = unitById(units, data.defenderId);

		const now = data.elapsed + elapsed;
		component.update({ ...data, elapsed: now });

		const attackerTile = { column: data.attackerColumn, row: data.attackerRow };
		const defenderTile = { column: data.defenderColumn, row: data.defenderRow };
		const frame = battleAnimationFrame(data.steps, data.startAttackerHp, data.startDefenderHp, attackerTile, defenderTile, now);

		this.applyTokenState(attacker, frame.attacker, facingTowards(attackerTile, defenderTile));
		this.applyTokenState(defender, frame.defender, facingTowards(defenderTile, attackerTile));

		if (frame.done) {
			this.finish(data.attackerId, data.defenderId, data.attackerDefeated, data.defenderDefeated, [attacker, defender]);
		}
	}

	private applyTokenState(entity: Entity | null, token: BattleAnimationFrame["attacker"], facing: Facing): void {
		if (entity === null) {
			return;
		}

		if (entity.hasComponent(CombatAnimationComponent)) {
			entity.getComponent(CombatAnimationComponent).update({ ...token, facing });
		} else {
			entity.addComponent(CombatAnimationComponent, { ...token, facing });
		}
	}

	private finish(attackerId: string, defenderId: string, attackerDefeated: boolean, defenderDefeated: boolean, combatants: (Entity | null)[]): void {
		for (const entity of combatants) {
			if (entity !== null && entity.hasComponent(CombatAnimationComponent)) {
				entity.removeComponent(CombatAnimationComponent);
			}
		}

		if (defenderDefeated) {
			this.eventBus.dispatch("unit:died", { unitId: defenderId });
		}

		if (attackerDefeated) {
			this.eventBus.dispatch("unit:died", { unitId: attackerId });
		}

		this.stateManager.pop();

		this.eventBus.dispatch("combat:resolved", { attackerId, defenderId, attackerDefeated, defenderDefeated });
	}
}
