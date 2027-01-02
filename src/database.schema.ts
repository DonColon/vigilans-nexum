import { LocalDatabaseSchema } from "@/core/database/DatabaseSchema";
import type { Savegame } from "@/core/model/Savegame";
import type { CampaignData } from "@/game/campaign/components/CampaignComponent";
import type { InventoryEntry, UnitData } from "@/game/units/components/UnitComponent";

/**
 * The game's part of a save. The framework's `Savegame` carries the slot's
 * header and the world as it stood (see `src/core/model/Savegame.ts`); merged
 * into it here is what this game needs to take a run up again - the campaign
 * feature's run, and the random generator's state - so one record of the
 * `savegames` store, configured in `src/game.config.ts`, holds all of it. The
 * campaign feature writes it at the top of every chapter and lists every slot
 * on "Continue" / "New Game". See src/game/campaign.
 */
/**
 * A battle left in the middle - Fire Emblem's suspend save. The battle itself is
 * the save's `entities`; the rest of the record still holds the run as it stood
 * when the chapter began, which is what is left once this has been used up.
 */
export interface SuspendedBattle {
	/** The run as it stood in the battle, casualties and bench included. */
	run: CampaignData;
	/** State of the random number generator in the battle, so loading it again does not reroll a fight. */
	randomState: number;
}

declare module "@/core/model/Savegame" {
	interface Savegame {
		/** State of the gameplay random number generator, so a continued run rolls on where it left off. */
		randomState: number;
		/** Id of the chapter the run is on - the scenario the next battle is built from. */
		chapter: string;
		/** The player's army as it stood when the chapter began - see `CampaignData`. */
		roster: UnitData[];
		/** Ids of the player's units that have fallen for good. */
		fallen: string[];
		/** The convoy as it stood when the chapter began. */
		convoy: InventoryEntry[];
		/** The player's units that fell in the battle under way. */
		casualties: string[];
		/** The battle the run was suspended in, or left out. Taken out of the store the moment it is resumed: it is good for one time. */
		suspended?: SuspendedBattle;
		/** The run was saved at the end of `chapter`, which had none after it: continued, it goes on at the next one, once there is one. */
		completed?: boolean;
	}
}

export type { LocalDatabaseSchema, Savegame };
