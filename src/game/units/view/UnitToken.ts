import { AssetStorage } from "@/core/assets/AssetStorage";
import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Circle } from "@/core/math/geometry/Circle";
import { Line } from "@/core/math/geometry/Line";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { Vector2D } from "@/core/math/geometry/Vector2D";
import { UnitFaction } from "@/game/units/components/UnitComponent";
import { WeaponType } from "@/game/units/content/UnitCatalog";
import { Appearance, bustBackdrop, drawBust, spritePortrait, unitSprite } from "@/game/units/view/UnitSprite";
import { UnitTheme } from "@/game/units/view/UnitTheme";

/**
 * The unit token itself - the faction-coloured disc, its dark-then-light ring
 * and the schematic weapon glyph on it - drawn at any size. The map draws one
 * at tile size for a unit that has no figure (UnitRenderSystem), and the status
 * screen and the hover card fall back to the same disc. The shadow, the HP bar and the hit flash stay with the map renderer:
 * they belong to a token standing on a tile.
 */
export function drawUnitToken(graphics: Graphics, faction: UnitFaction, weapon: WeaponType | null, centre: Vector2D, radius: number): void {
	drawDisc(graphics, faction, centre, radius);
	drawRing(graphics, faction, centre, radius);

	if (weapon !== null) {
		drawWeaponGlyph(graphics, weapon, centre, radius, UnitTheme.faction[faction].glyph);
	}
}

/**
 * The unit in the corner of a window: head and shoulders of its figure on a
 * disc in the colour of its side, or the plain token when it has no figure.
 */
export function drawUnitPortrait(graphics: Graphics, assets: AssetStorage, unit: Appearance, centre: Vector2D, radius: number): void {
	const sprite = unitSprite(assets, unit);

	if (sprite === null) {
		drawUnitToken(graphics, unit.faction, unit.weapon?.type ?? null, centre, radius);
		return;
	}

	drawDisc(graphics, unit.faction, centre, radius);
	graphics.imageSmoothing();
	graphics.drawImage(spritePortrait(sprite, radius), Math.round(centre.x - radius), Math.round(centre.y - radius));
	drawRing(graphics, unit.faction, centre, radius);
}

/** The unit in a textbox: head, shoulders and chest before a quiet backdrop, or the plain token when it has no figure. */
export function drawUnitBust(graphics: Graphics, assets: AssetStorage, unit: Appearance, bounds: Rectangle): void {
	const sprite = unitSprite(assets, unit);

	const { x, y } = bounds.getPosition();

	graphics.drawImage(bustBackdrop(bounds.getWidth(), bounds.getHeight()), x, y);

	if (sprite === null) {
		const centre = new Vector2D(x + bounds.getWidth() / 2, y + bounds.getHeight() / 2);
		drawUnitToken(graphics, unit.faction, unit.weapon?.type ?? null, centre, bounds.getWidth() / 3);
		return;
	}

	drawBust(graphics, sprite, bounds);
}

function drawDisc(graphics: Graphics, faction: UnitFaction, centre: Vector2D, radius: number): void {
	graphics.fillColor(UnitTheme.faction[faction].body).fillCircle(new Circle(centre.x, centre.y, radius));
}

/** A dark pass under a light one, so the ring reads on any ground. */
function drawRing(graphics: Graphics, faction: UnitFaction, centre: Vector2D, radius: number): void {
	graphics
		.strokeColor(UnitTheme.tokenOutline)
		.lineStyle({ width: UnitTheme.ringWidth + 2 })
		.strokeCircle(new Circle(centre.x, centre.y, radius));
	graphics
		.strokeColor(UnitTheme.faction[faction].ring)
		.lineStyle({ width: UnitTheme.ringWidth })
		.strokeCircle(new Circle(centre.x, centre.y, radius));
}

/** A schematic sword, axe or staff, drawn from a couple of strokes so no font is needed - a dark pass under a light one. */
export function drawWeaponGlyph(graphics: Graphics, weapon: WeaponType, centre: Vector2D, radius: number, color: Color): void {
	graphics.strokeColor(UnitTheme.tokenOutline).lineStyle({ width: UnitTheme.glyphWidth + 2 });
	glyphStrokes(graphics, weapon, centre, radius);

	graphics.strokeColor(color).lineStyle({ width: UnitTheme.glyphWidth });
	glyphStrokes(graphics, weapon, centre, radius);
}

function glyphStrokes(graphics: Graphics, weapon: WeaponType, centre: Vector2D, radius: number): void {
	const { x, y } = centre;

	if (weapon === WeaponType.AXE) {
		// A near-upright haft with a bit-shaped wedge hanging off its top right,
		// so it reads as an axe rather than a slash across the disc.
		const haft = x - radius * 0.18;
		graphics.drawLine(new Line(haft, y - radius * 0.5, haft, y + radius * 0.55));
		graphics.drawLine(new Line(haft, y - radius * 0.44, x + radius * 0.5, y - radius * 0.24));
		graphics.drawLine(new Line(x + radius * 0.5, y - radius * 0.24, x + radius * 0.32, y + radius * 0.14));
		graphics.drawLine(new Line(x + radius * 0.32, y + radius * 0.14, haft, y - radius * 0.02));
		return;
	}

	if (weapon === WeaponType.STAFF) {
		// Staff: a shaft down the middle with a small orb capping it, so a healer
		// reads at a glance as neither sword nor axe.
		graphics.drawLine(new Line(x, y - radius * 0.3, x, y + radius * 0.55));
		graphics.strokeCircle(new Circle(x, y - radius * 0.42, radius * 0.16));
		return;
	}

	// Sword: blade down the middle, a short crossguard near the hilt.
	graphics.drawLine(new Line(x, y - radius * 0.55, x, y + radius * 0.5));
	graphics.drawLine(new Line(x - radius * 0.32, y + radius * 0.22, x + radius * 0.32, y + radius * 0.22));
}
