import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { Entity, EntityType } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { ChainComponent } from "@/game/chain/components/ChainComponent";
import { ConvoyComponent } from "@/game/convoy/components/ConvoyComponent";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { TileMapComponent } from "@/game/map/components/TileMapComponent";
import { activeMap } from "@/game/map/rules/ActiveMap";
import { LocksComponent } from "@/game/locks/components/LocksComponent";
import { ObjectiveComponent } from "@/game/objective/components/ObjectiveComponent";
import { TalkComponent, TalkData } from "@/game/talk/components/TalkComponent";
import { ThreatComponent } from "@/game/threat/components/ThreatComponent";
import { TurnComponent } from "@/game/turn/components/TurnComponent";
import { UnitComponent, UnitData } from "@/game/units/components/UnitComponent";
import { unitById, unitsInWorld } from "@/game/units/rules/UnitLookup";
import { VisitComponent } from "@/game/visit/components/VisitComponent";

/*
 * A suspended battle laid back over a freshly built one. The features have
 * set the battle up the way they always do, and keep hold of the entities they
 * made; so what was saved is written into those entities rather than put
 * beside them, and nobody but this file has to know about a resumed battle.
 */

/**
 * The records a battle keeps one of, by component `type`. A feature that adds
 * another one with something to remember has to be named here, or a resumed
 * battle forgets it.
 */
const BATTLE_RECORDS: readonly string[] = [
	TileMapComponent.type,
	GridComponent.type,
	TurnComponent.type,
	ObjectiveComponent.type,
	ConvoyComponent.type,
	LocksComponent.type,
	VisitComponent.type,
	TalkComponent.type,
	ChainComponent.type,
	ThreatComponent.type
];

/** The preparations' record. By name: that feature builds on this one, so it cannot be imported here. */
const PREPARE_RECORD = "prepare";

/** The turn the saved battle was on, or 0 when it holds none. */
export function suspendedTurn(entities: readonly EntityType[]): number {
	const turn = entities.find((entity) => TurnComponent.type in entity.components)?.components[TurnComponent.type] as { number?: number } | undefined;

	return turn?.number ?? 0;
}

/** Whether the saved battle was still being prepared, its first turn not yet opened. */
export function wasPreparing(entities: readonly EntityType[]): boolean {
	const prepare = entities.find((entity) => PREPARE_RECORD in entity.components)?.components[PREPARE_RECORD] as { mode?: string } | undefined;

	return prepare !== undefined && prepare.mode !== "done";
}

/**
 * Writes the saved battle over the one just set up: its records, its units and
 * the cursor. Of the conversations only the held ones are taken over: the lines
 * come from the sheet, or a save from before a conversation was written hides it.
 */
export function restoreBattle(world: World, saved: readonly EntityType[]): void {
	// Detached, so the battle that goes on does not write into the save.
	const entities = structuredClone(saved) as EntityType[];

	for (const type of BATTLE_RECORDS) {
		const data = entities.find((entity) => type in entity.components)?.components[type];

		if (data !== undefined) {
			const record = world.entityWith(type)?.getComponent(world.getComponent(type));

			record?.update(type === TalkComponent.type ? { ...record.read(), talked: (data as TalkData).talked } : data);
		}
	}

	restorePreparations(world, entities);
	restoreUnits(world, entities);

	const cursor = entities.find((entity) => CursorComponent.type in entity.components);
	const position = cursor?.components[GridPositionComponent.type];

	if (position !== undefined) {
		world
			.entityWith(CursorComponent)
			?.getComponent(GridPositionComponent)
			.update(position as { column: number; row: number });
	}
}

/** Preparations that were over stay over; ones still going on are opened afresh by their own feature. */
function restorePreparations(world: World, entities: readonly EntityType[]): void {
	const data = entities.find((entity) => PREPARE_RECORD in entity.components)?.components[PREPARE_RECORD];

	if (data !== undefined && !wasPreparing(entities) && world.hasComponent(PREPARE_RECORD)) {
		world.createEntity().addComponent(world.getComponent(PREPARE_RECORD), data as object);
	}
}

/** The saved units, and only those: a fallen one is taken off, one the player deployed is put on. */
function restoreUnits(world: World, entities: readonly EntityType[]): void {
	const saved = entities.filter((entity) => UnitComponent.type in entity.components);
	const ids = new Set(saved.map((entity) => (entity.components[UnitComponent.type] as UnitData).id));

	for (const unit of unitsInWorld(world)) {
		if (!ids.has(unit.getComponent(UnitComponent).read().id)) {
			world.unregisterEntity(unit);
		}
	}

	for (const entity of saved) {
		const data = entity.components[UnitComponent.type] as UnitData;
		const unit = unitById(unitsInWorld(world), data.id) ?? world.createEntity();

		restoreComponents(world, unit, { ...entity.components, [UnitComponent.type]: rearmed(data) });
	}
}

function restoreComponents(world: World, unit: Entity, components: EntityType["components"]): void {
	for (const [type, data] of Object.entries(components)) {
		// The map is a new entity in every battle, so a unit hangs below that one, not the saved one.
		const value = type === TransformComponent.type ? { ...(data as object), parent: activeMap(world)?.getID() ?? "" } : data;
		const component = world.getComponent(type);

		if (unit.hasComponent(type)) {
			unit.getComponent(component).update(value);
		} else {
			unit.addComponent(component, value as object);
		}
	}
}

/** The readied weapon pointed at the pack entry it mirrors again - the store hands the two back as separate copies. */
function rearmed(unit: UnitData): UnitData {
	return { ...unit, weapon: unit.inventory.find((entry) => entry.equipped)?.weapon ?? unit.weapon };
}
