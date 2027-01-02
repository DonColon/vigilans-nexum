import { Color } from "@/core/graphics/color/Color";
import { UnitFaction } from "@/game/units/components/UnitComponent";

interface FactionColors {
	body: Color;
	ring: Color;
	glyph: Color;
}

/**
 * The look of a unit on the map. Its figure brings its own colours (see
 * `UnitSprite`); the token is for a unit without one, in the same flat, high-contrast key as `MapTheme`:
 * a saturated disc per unit with a dark outline pass so it reads on every
 * terrain colour. The move overlay has its own palette in `MovementTheme`.
 */
export const UnitTheme = {
	faction: {
		[UnitFaction.PLAYER]: {
			body: Color.hex("#4f79c4"),
			ring: Color.hex("#dbe6ff"),
			glyph: Color.hex("#f5f9ff")
		},
		[UnitFaction.ENEMY]: {
			body: Color.hex("#c4514f"),
			ring: Color.hex("#ffe0de"),
			glyph: Color.hex("#fff4f3")
		},
		[UnitFaction.NEUTRAL]: {
			body: Color.hex("#8a8f9c"),
			ring: Color.hex("#e4e6ea"),
			glyph: Color.hex("#f4f5f7")
		}
	} as Record<UnitFaction, FactionColors>,

	/** Behind a figure in a textbox: a soft light at its head that falls off in steps towards the blue of the box. */
	backdrop: ["#5a6688", "#4e5979", "#424c6a", "#37405b", "#2d354e"],
	/** How far from the head the last of those steps begins, as a fraction of the picture's height. */
	backdropReach: 0.55,
	/** Where the head is, as a fraction of the picture's height. */
	backdropHead: 0.4,

	/** Dark pass drawn under the ring, like the cursor's outline. */
	tokenOutline: Color.hex("#141a26"),
	/** Diameter of the token as a fraction of the cell. */
	tokenSize: 0.74,
	ringWidth: 2,
	glyphWidth: 2,
	/** Soft drop shadow under the token. */
	shadow: Color.hex("#0d121b55"),

	/** Where on its tile a figure stands, from the tile's top: right above the HP bar. */
	footLine: 21 / 24,
	/** Pixels of a tile the figures are drawn for - they scale with the map's own art. */
	spriteTile: 24,
	/** Pixels a figure rises above its tile, which whatever is put over its head has to clear. */
	figureRise: 18,
	/** Height of the middle of a figure over its foot, as a fraction of the cell - where a critical's ring opens. */
	figureMiddle: 0.5,

	/** A token that has already acted this turn is drawn washed out; a figure is drained of colour instead. */
	movedAlpha: 0.55,

	/** White wash over a token the instant a hit lands, during a battle animation. */
	hitFlash: Color.hex("#ffffff"),
	/** Expanding ring on a critical hit. */
	critRing: Color.hex("#ffe27a"),
	/** The ring that closes in on a unit gathering itself. Keyed by [[ChargeKind]]. */
	chargeRing: {
		critical: Color.hex("#ffe27a"),
		heal: Color.hex("#7fe3a0")
	},

	/**
	 * The floating numbers that pop over a token - a damage number or "Miss"
	 * during a fight, restored HP after a vulnerary - drawn with a dark outline
	 * pass so they read on any terrain. Keyed by [[PopKind]].
	 */
	combatPop: {
		damage: Color.hex("#fff4d6"),
		miss: Color.hex("#d4dae4"),
		/** HP a healing item put back, in the green every game reads as "you gained this". */
		heal: Color.hex("#7fe3a0"),
		outline: Color.hex("#141a26"),
		/** Pixels the label drifts upward across its lifetime. */
		rise: 15
	},

	/**
	 * The HP bar slung under each token: it runs the full width of the tile,
	 * pinned to the bottom edge. `track` is the empty channel; the fill is the
	 * unit's own faction colour, drawn at full opacity even for a spent unit so
	 * wounds stay legible.
	 */
	health: {
		track: Color.hex("#2b3345")
	},
	/** Bar thickness in pixels, before the dark border pass. */
	healthBarHeight: 4,
	/** Gap between the bar and the bottom edge of the tile. */
	healthBarInset: 1,
	/** Empty margin left and right of the bar, inside the tile. */
	healthBarPadding: 2
} as const;
