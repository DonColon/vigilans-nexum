import { ReactiveSystem } from "@/core/ecs/ReactiveSystem";
import { RosterConfirmedEvent, StatusClosedEvent } from "@/game.events";
import { RosterComponent } from "@/game/roster/components/RosterComponent";
import { RosterState } from "@/game/roster/states/RosterState";
import { UnitComponent, UnitFaction } from "@/game/units/components/UnitComponent";
import { unitsInWorld, unitsOfFaction } from "@/game/units/rules/UnitLookup";

/**
 * Opens the army list: `roster:requested` (the "Units" row of the global
 * menu) pushes a [[RosterState]] on every player unit, back on the row it was
 * last left on.
 *
 * Confirming a unit on it asks for that unit's sheet (`status:requested`). The
 * list stays up underneath, and once the sheet is closed its highlight is on
 * the unit last looked at. Lists other features open - the preparations'
 * deploy list - are theirs to answer.
 */
export class RosterFlowSystem extends ReactiveSystem {
	/** Row the list was last left on, so re-opening it comes back to the same unit. */
	private lastIndex = 0;

	/** Whether the list that is up is the army list opened here. */
	private listing = false;

	public initialize(): this {
		this.subscribe("roster:requested", () => this.open());
		this.subscribe("roster:closed", (event) => {
			this.listing = false;
			this.lastIndex = Math.max(0, event.selectedIndex);
		});
		this.subscribe("roster:confirmed", (event) => this.onConfirmed(event));
		this.subscribe("status:closed", (event) => this.onSheetClosed(event));
		this.subscribe("map:closed", () => {
			this.listing = false;
			this.lastIndex = 0;
		});

		return this;
	}

	/** Opens the list on every player unit currently on the map. */
	private open(): void {
		const unitIds = unitsOfFaction(unitsInWorld(this.world), UnitFaction.PLAYER).map((unit) => unit.getComponent(UnitComponent).read().id);

		this.stateManager.getState(RosterState).request({ unitIds, selectedIndex: this.lastIndex, selectable: unitIds.length > 0 });
		this.stateManager.push(RosterState);
		this.listing = true;
	}

	/** A unit chosen: its sheet, paging through the units of the list. */
	private onConfirmed(event: RosterConfirmedEvent): void {
		const list = this.list();

		if (list !== null) {
			this.events.dispatch("status:requested", { unitIds: [...list.read().unitIds], unitId: event.unitId });
		}
	}

	/** Back on the list: the highlight goes to the unit whose sheet was up last. */
	private onSheetClosed(event: StatusClosedEvent): void {
		const list = this.list();
		const selectedIndex = list?.read().unitIds.indexOf(event.unitId) ?? -1;

		if (list !== null && selectedIndex >= 0) {
			list.update({ ...list.read(), selectedIndex });
		}
	}

	/** The open army list, or null while none is up or the one that is belongs to another feature. */
	private list(): RosterComponent | null {
		return this.listing ? (this.stateManager.getState(RosterState).getRoster()?.getComponent(RosterComponent) ?? null) : null;
	}
}
