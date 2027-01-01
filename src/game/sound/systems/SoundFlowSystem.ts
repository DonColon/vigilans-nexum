import { Entity } from "@/core/ecs/Entity";
import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { EventNames } from "@/core/events/GameEvents";
import { CombatConfirmedEvent, TileConfirmedEvent, UnitDiedEvent } from "@/game.events";
import { ChainComponent } from "@/game/chain/components/ChainComponent";
import { MovementComponent } from "@/game/movement/components/MovementComponent";
import { SoundId } from "@/game/sound/content/Sounds";
import { UnitComponent, UnitFaction } from "@/game/units/components/UnitComponent";
import { unitAt, unitById, unitsInWorld } from "@/game/units/rules/UnitLookup";

/** What always sounds the same, whatever the event says. */
const ALWAYS: readonly (readonly [SoundId, readonly EventNames[]])[] = [
	[
		SoundId.CONFIRM,
		[
			"ui:menuConfirmed",
			"ui:popupClosed",
			"unit:selected",
			"staff:confirmed",
			"talk:confirmed",
			"positional:confirmed",
			"map:threatToggled",
			"objective:acknowledged",
			"campaign:slotChosen",
			"status:requested",
			"prepare:deployed",
			"prepare:benched"
		]
	],
	[
		SoundId.CANCEL,
		[
			"ui:menuCancelled",
			"unit:deselected",
			"unit:returned",
			"combat:cancelled",
			"staff:cancelled",
			"talk:cancelled",
			"positional:cancelled",
			"trade:closed",
			"roster:closed",
			"options:closed",
			"status:closed",
			"objective:closed",
			"campaign:slotsClosed",
			"prepare:cancelled",
			"prepare:exchangeClosed"
		]
	],
	[SoundId.INVALID, ["ui:refused"]],
	[SoundId.CURSOR_MOVE, ["ui:dialogClosed"]],
	[SoundId.CHAIN, ["chain:requested"]],
	[SoundId.STAFF_CAST, ["staff:raised"]],
	[SoundId.HEAL, ["staff:resolved"]]
];

function factionOf(unit: Entity): UnitFaction {
	return unit.getComponent(UnitComponent).read().faction as UnitFaction;
}

/**
 * What the game's events sound like. Every sound goes out as `sound:requested`
 * and is played by [[SoundPlayerSystem]], which also settles what is heard when
 * one press sets off several events. The moments no event marks - a swing, a
 * step, a highlight moving on - are [[SoundCueSystem]]'s.
 */
export class SoundFlowSystem extends ReactiveSystem {
	public initialize(): this {
		for (const [sound, events] of ALWAYS) {
			for (const event of events) {
				this.subscribe(event, () => this.request(sound));
			}
		}

		// Below the preparations' hold (10): a phase that is held back is not heard.
		this.subscribe("turn:changed", (event) => this.announce(event.phase));
		// Ahead of the enemy range (20) and the move flow (10), which stop it.
		this.subscribe("map:tileConfirmed", (event) => this.onTile(event), 30);
		this.subscribe("combat:confirmed", (event) => this.onAttack(event));
		// Ahead of the combat feature (0), which takes the fallen off the map.
		this.subscribe("unit:died", (event) => this.onDeath(event), 10);
		this.subscribe("unit:usedItem", (event) => {
			if (event.healed > 0) {
				this.request(SoundId.HP_GAIN);
			}
		});

		return this;
	}

	private request(sound: SoundId): void {
		this.events.dispatch("sound:requested", { sound });
	}

	private announce(phase: UnitFaction): void {
		if (phase === UnitFaction.PLAYER) {
			this.request(SoundId.PLAYER_PHASE);
		} else if (phase === UnitFaction.ENEMY) {
			this.request(SoundId.ENEMY_PHASE);
		}
	}

	/** An enemy looked at. What else a confirm on the map does answers for itself: a unit picked up, a walk, a menu. */
	private onTile(event: TileConfirmedEvent): void {
		const picked = this.world.entityWith(MovementComponent)?.getComponent(MovementComponent).read().unitId ?? "";
		const unit = unitAt(unitsInWorld(this.world), event.column, event.row);

		if (picked === "" && unit !== null && factionOf(unit) === UnitFaction.ENEMY) {
			this.request(SoundId.CONFIRM);
		}
	}

	/** The player's own go-ahead. The enemy, and a chain's strikes, confirm their fights without a press. */
	private onAttack(event: CombatConfirmedEvent): void {
		const attacker = unitById(unitsInWorld(this.world), event.attackerId);
		const chain = this.world.entityWith(ChainComponent)?.getComponent(ChainComponent).read();

		if (attacker !== null && factionOf(attacker) === UnitFaction.PLAYER && (chain === undefined || !ChainComponent.isRunning(chain))) {
			this.request(SoundId.CONFIRM);
		}
	}

	private onDeath(event: UnitDiedEvent): void {
		const unit = unitById(unitsInWorld(this.world), event.unitId);

		this.request(unit !== null && factionOf(unit) === UnitFaction.PLAYER ? SoundId.DEATH_STING : SoundId.DEFEATED);
	}
}
