import { ComponentConstructor } from "@/core/ecs/Component";
import { JsonSchema } from "@/core/ecs/JsonSchema";
import { World } from "@/core/ecs/World";
import { GameState, GameStateConstructor } from "@/core/GameState";
import { SaveSlotComponent } from "@/game/campaign/components/SaveSlotComponent";
import { SaveSlotState } from "@/game/campaign/states/SaveSlotState";
import { ForecastComponent } from "@/game/combat/components/ForecastComponent";
import { ForecastState } from "@/game/combat/states/ForecastState";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { MapState } from "@/game/map/states/MapState";
import { OptionsComponent } from "@/game/options/components/OptionsComponent";
import { gameSettings } from "@/game/options/GameSettings";
import { OptionsState } from "@/game/options/states/OptionsState";
import { PositionalChoiceComponent } from "@/game/positional/components/PositionalChoiceComponent";
import { PositionalState } from "@/game/positional/states/PositionalState";
import { ExchangeComponent } from "@/game/prepare/components/ExchangeComponent";
import { PrepareComponent } from "@/game/prepare/components/PrepareComponent";
import { PrepareExchangeState } from "@/game/prepare/states/PrepareExchangeState";
import { PrepareState } from "@/game/prepare/states/PrepareState";
import { RosterComponent } from "@/game/roster/components/RosterComponent";
import { RosterState } from "@/game/roster/states/RosterState";
import { SoundId } from "@/game/sound/content/Sounds";
import { StaffChoiceComponent } from "@/game/staff/components/StaffChoiceComponent";
import { StaffState } from "@/game/staff/states/StaffState";
import { StatusComponent } from "@/game/status/components/StatusComponent";
import { StatusState } from "@/game/status/states/StatusState";
import { TalkChoiceComponent } from "@/game/talk/components/TalkChoiceComponent";
import { TalkState } from "@/game/talk/states/TalkState";
import { NOTHING_HELD, TradeComponent } from "@/game/trade/components/TradeComponent";
import { TradeState } from "@/game/trade/states/TradeState";
import { DialogComponent } from "@/game/ui/components/DialogComponent";
import { MenuComponent } from "@/game/ui/components/MenuComponent";
import { DialogState } from "@/game/ui/states/DialogState";
import { MenuState } from "@/game/ui/states/MenuState";

/**
 * Where the player's attention sits on the screen that is up. The screens move
 * their own highlights and report nothing until something is chosen, so what is
 * heard in between is read off two of these, a frame apart.
 */
export interface ScreenFocus {
	/** The screen, and the panel of it - a highlight only moves within one. */
	screen: string;
	/** What the highlight is on, as text to compare. */
	on: string;
	/** How deep into the screen's own steps the player is - choosing a target, then looking at the forecast. */
	step: number;
	/** Panels open on the screen, a submenu being the second. None on the map itself. */
	panels: number;
	/** The player holds something, a pack entry or a unit, that is to be put down. */
	holding: boolean;
}

function dataOf<Data extends JsonSchema>(world: World, component: ComponentConstructor<Data>): Data | null {
	return (world.entityWith(component)?.getComponent(component).read() as Data | undefined) ?? null;
}

function cursorTile(world: World): string {
	const tile = world.entityWith(CursorComponent)?.getComponent(GridPositionComponent).read();

	return tile === undefined ? "" : `${tile.column},${tile.row}`;
}

function typeOf(state: GameState): string {
	return (state.constructor as GameStateConstructor).type;
}

/** Everything a screen says about itself; the rest is the plain case. */
type Reading = Pick<ScreenFocus, "on"> & Partial<ScreenFocus>;

function readScreen(state: GameState, world: World): Reading | null {
	if (typeOf(state) === MapState.type) {
		return { on: cursorTile(world) };
	}

	if (state instanceof PrepareState) {
		return { on: cursorTile(world), holding: (dataOf(world, PrepareComponent)?.picked ?? "") !== "" };
	}

	if (state instanceof MenuState) {
		const menu = state.getActiveMenu();

		return menu === null ? null : { on: `${menu.getComponent(MenuComponent).read().selectedIndex}`, screen: menu.getID(), panels: state.hasSubmenu() ? 2 : 1 };
	}

	if (state instanceof ForecastState) {
		const forecast = dataOf(world, ForecastComponent);

		return forecast && { on: `${forecast.defenderIndex},${forecast.weaponIndex}`, step: forecast.phase === "forecast" ? 1 : 0 };
	}

	if (state instanceof TradeState) {
		const trade = dataOf(world, TradeComponent);

		return (
			trade && {
				on: `${trade.partnerIndex},${trade.side},${trade.unitSlot},${trade.partnerSlot}`,
				step: trade.phase === "trade" ? 1 : 0,
				holding: trade.heldSide !== NOTHING_HELD
			}
		);
	}

	if (state instanceof PrepareExchangeState) {
		const exchange = dataOf(world, ExchangeComponent);

		return exchange && { on: `${exchange.side},${exchange.packSlot},${exchange.otherSlot}`, holding: ExchangeComponent.isHolding(exchange) };
	}

	return readList(state, world);
}

/** The screens that are one list, or one choice among units, and nothing else. */
function readList(state: GameState, world: World): Reading | null {
	if (state instanceof DialogState) {
		const dialog = dataOf(world, DialogComponent);

		return dialog && { on: `${dialog.pageIndex}` };
	}

	if (state instanceof OptionsState) {
		const options = dataOf(world, OptionsComponent);

		// The values too: left and right change one without moving the highlight.
		return options && { on: [options.selectedIndex, ...options.optionIds.map((id) => gameSettings().get(id))].join(), panels: 1 };
	}

	if (state instanceof StatusState) {
		const status = dataOf(world, StatusComponent);

		return status && { on: `${status.index}`, panels: 1 };
	}

	if (state instanceof RosterState) {
		return selected(dataOf(world, RosterComponent));
	}

	if (state instanceof SaveSlotState) {
		return selected(dataOf(world, SaveSlotComponent));
	}

	if (state instanceof StaffState) {
		return pointedAt(dataOf(world, StaffChoiceComponent));
	}

	if (state instanceof TalkState) {
		return pointedAt(dataOf(world, TalkChoiceComponent));
	}

	if (state instanceof PositionalState) {
		return pointedAt(dataOf(world, PositionalChoiceComponent));
	}

	return null;
}

function selected(list: { selectedIndex: number } | null): Reading | null {
	return list && { on: `${list.selectedIndex}`, panels: 1 };
}

function pointedAt(choice: { partnerIndex: number } | null): Reading | null {
	return choice && { on: `${choice.partnerIndex}` };
}

/** The focus of the state on top, or null for one the player has nothing to move on - a banner, a fight, the enemy phase. */
export function screenFocus(state: GameState | null, world: World): ScreenFocus | null {
	const reading = state === null ? null : readScreen(state, world);

	return reading && { screen: typeOf(state!), step: 0, panels: 0, holding: false, ...reading };
}

/** What the step from one frame's focus to the next sounds like, or null for silence. */
export function focusSound(before: ScreenFocus | null, after: ScreenFocus | null): SoundId | null {
	if ((after?.panels ?? 0) > (before?.panels ?? 0)) {
		return SoundId.MENU_OPEN;
	}

	if (before === null || after === null || before.screen !== after.screen) {
		return null;
	}

	if (before.step !== after.step) {
		return after.step > before.step ? SoundId.CONFIRM : SoundId.CANCEL;
	}

	if (before.holding !== after.holding) {
		return SoundId.CONFIRM;
	}

	return before.on === after.on ? null : SoundId.CURSOR_MOVE;
}
