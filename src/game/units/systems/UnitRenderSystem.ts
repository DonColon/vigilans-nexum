import { AssetStorage } from "@/core/assets/AssetStorage";
import { GameCoreService } from "@/core/service/GameCoreService";
import { Entity } from "@/core/ecs/Entity";
import { Query } from "@/core/ecs/Query";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { Circle } from "@/core/math/geometry/Circle";
import { clamp01 } from "@/core/math/utils/Clamp";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { Vector2D } from "@/core/math/geometry/Vector2D";
import { TextAlign } from "@/core/graphics/styles/text/TextAlign";
import { WalkComponent } from "@/game/movement/components/WalkComponent";
import { walkPoint } from "@/game/movement/view/PathWalk";
import { ChargeKind, CombatAnimationComponent, CombatAnimationData } from "@/game/combat/components/CombatAnimationComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { drawLit, mapLight, MapLightView } from "@/game/lighting/view/MapLight";
import { isStaged } from "@/game/map/rules/ActiveMap";
import { MapRenderSystem } from "@/game/map/systems/MapRenderSystem";
import { drawText } from "@/game/ui/view/UIPanel";
import { UITheme } from "@/game/ui/view/UITheme";
import { UnitComponent, UnitData } from "@/game/units/components/UnitComponent";
import { PopKind } from "@/game/units/components/UnitPopComponent";
import { UnitPopComponent } from "@/game/units/components/UnitPopComponent";
import { Facing } from "@/game/units/content/Facing";
import { facingPose, fightingPose, standingPose, UnitPose, walkingPose } from "@/game/units/view/UnitPose";
import { drawPose, UnitSprite, unitSprite } from "@/game/units/view/UnitSprite";
import { UnitTheme } from "@/game/units/view/UnitTheme";
import { drawUnitToken } from "@/game/units/view/UnitToken";

/** No fight animation running on this token - the neutral values. */
const RESTING: CombatAnimationData = {
	facing: Facing.DOWN,
	offsetColumn: 0,
	offsetRow: 0,
	flash: 0,
	critFlash: 0,
	charge: 0,
	chargeKind: ChargeKind.CRITICAL,
	hp: 0,
	alpha: 1,
	popText: "",
	popKind: PopKind.DAMAGE,
	popAge: 0
};

/** Dark-outline offsets for the floating combat text, so it reads on any terrain. */
const POP_OUTLINE: readonly [number, number][] = [
	[-1, 0],
	[1, 0],
	[0, -1],
	[0, 1]
];

/** A label to draw over a token this frame, wherever it came from. */
interface FloatingPop {
	text: string;
	kind: PopKind;
	/** 0-1 through its lifetime - the renderer rises and fades it by this. */
	age: number;
	/** Top-left screen pixel of the tile it belongs to. */
	x: number;
	y: number;
}

/**
 * Draws the units: each one's figure standing on its tile and rising above it,
 * breathing, walking or fighting, and a faction-coloured HP bar across the foot
 * of the tile. A unit without a figure is a disc with a schematic weapon on it.
 * They are drawn from the back of the map to the front, so a figure stands
 * before the one behind it; the bars follow once all of them are down. On the "background" layer above the tileset art and the move overlay, so it
 * never clears anything (GridRenderSystem wipes the layer every frame). The
 * cursor is drawn over the top from its own layer.
 *
 * A unit stands in the light of the map; its HP bar, the flashes of a fight
 * and the floating labels are there to be read and do not.
 */
export class UnitRenderSystem extends MapRenderSystem {
	@GameCoreService(AssetStorage)
	private assets!: AssetStorage;

	/** Milliseconds the units have been drawn for - the clock they all breathe by. */
	private time = 0;

	public initialize(): this {
		this.time = 0;
		this.queries = {
			units: new Query({ allowlist: [UnitComponent, GridPositionComponent] }),
			grids: new Query({ allowlist: [GridComponent, TransformComponent] })
		};

		return this;
	}

	public execute(elapsed: number): void {
		this.time += elapsed;

		const view = this.mapView(this.queries.grids.getSingleResult());

		if (view === null || isStaged(this.world)) {
			return;
		}

		const graphics = this.display.getLayer("background");
		const { origin, cellSize } = view;
		const light = mapLight(view);

		const units = this.queries.units
			.getResult()
			.map((entity) => {
				const anim = entity.hasComponent(CombatAnimationComponent) ? entity.getComponent(CombatAnimationComponent).read() : RESTING;
				const tile = this.tileOf(entity);

				return {
					entity,
					unit: entity.getComponent(UnitComponent).read(),
					anim,
					x: origin.x + (tile.column + anim.offsetColumn) * cellSize,
					y: origin.y + (tile.row + anim.offsetRow) * cellSize
				};
			})
			.sort((one, other) => one.y - other.y);

		for (const { entity, unit, anim, x, y } of units) {
			const sprite = unitSprite(this.assets, unit);

			if (sprite === null) {
				this.renderToken(graphics, light, unit, anim, x, y, cellSize);
			} else {
				this.renderFigure(graphics, light, entity, sprite, anim, x, y, cellSize);
			}
		}

		// Labels go over the bars, and both over every figure.
		const pops: FloatingPop[] = [];

		for (const { entity, unit, anim, x, y } of units) {
			if (anim.alpha > 0) {
				this.renderHealthBar(graphics, unit, anim === RESTING ? unit.currentHP : anim.hp, x, y, cellSize, UnitTheme.faction[unit.faction].body);
			}

			if (anim.popText !== "") {
				pops.push({ text: anim.popText, kind: anim.popKind, age: anim.popAge, x, y });
			}

			// The standalone label a heal (or anything outside a fight) leaves.
			if (entity.hasComponent(UnitPopComponent)) {
				const pop = entity.getComponent(UnitPopComponent).read();
				pops.push({ text: pop.text, kind: pop.kind, age: pop.duration > 0 ? pop.elapsed / pop.duration : 1, x, y });
			}
		}

		for (const pop of pops) {
			this.renderPop(graphics, pop, cellSize);
		}
	}

	/**
	 * A floating label over a token: it drifts up and fades over its life, in the
	 * colour its kind calls for - damage, a "Miss", or the green of restored HP.
	 * Drawn with a dark outline pass first so it stays legible over bright
	 * terrain.
	 */
	private renderPop(graphics: Graphics, pop: FloatingPop, cellSize: number): void {
		const t = clamp01(pop.age);
		const rise = UnitTheme.combatPop.rise * (1 - Math.pow(1 - t, 3));
		const fade = t < 0.6 ? 1 : Math.max(0, 1 - (t - 0.6) / 0.4);

		const centreX = pop.x + cellSize / 2;
		const centreY = pop.y - UnitTheme.figureRise / 2 - rise;
		const color = UnitTheme.combatPop[pop.kind];

		graphics.alpha(fade);

		for (const [ox, oy] of POP_OUTLINE) {
			drawText(graphics, pop.text, centreX + ox, centreY + oy, { font: UITheme.badge, color: UnitTheme.combatPop.outline, align: TextAlign.CENTER });
		}

		drawText(graphics, pop.text, centreX, centreY, { font: UITheme.badge, color, align: TextAlign.CENTER });

		graphics.alpha(1);
	}

	/**
	 * Where to draw the token: its tile, or - while it is walking a move - the
	 * point it has reached along the path.
	 */
	private tileOf(entity: Entity): { column: number; row: number } {
		if (entity.hasComponent(WalkComponent)) {
			const walk = entity.getComponent(WalkComponent).read();
			return walkPoint(walk.path, walk.duration > 0 ? walk.elapsed / walk.duration : 1);
		}

		return entity.getComponent(GridPositionComponent).read();
	}

	/** What a unit is doing right now, and whether its turn is behind it: colour goes once it stands still. */
	private poseOf(entity: Entity, anim: CombatAnimationData): { pose: UnitPose; spent: boolean } {
		if (anim !== RESTING) {
			return { pose: fightingPose(anim.facing), spent: false };
		}

		if (entity.hasComponent(WalkComponent)) {
			const { path, elapsed, duration } = entity.getComponent(WalkComponent).read();

			return { pose: walkingPose(path, duration > 0 ? elapsed / duration : 1), spent: false };
		}

		const { hasMoved: spent, facing } = entity.getComponent(UnitComponent).read();

		return { pose: facing && !spent ? facingPose(facing, this.time) : standingPose(this.time, spent), spent };
	}

	private renderFigure(graphics: Graphics, light: MapLightView | null, entity: Entity, sprite: UnitSprite, anim: CombatAnimationData, x: number, y: number, cellSize: number): void {
		const { pose, spent } = this.poseOf(entity, anim);
		const scale = cellSize / UnitTheme.spriteTile;
		const footX = x + cellSize / 2;
		const footY = y + cellSize * UnitTheme.footLine;
		// Whole pixels, or a walking figure would shimmer.
		const left = Math.round(footX - sprite.foot[0] * scale);
		const top = Math.round(footY - sprite.foot[1] * scale);
		const size = sprite.frame * scale;

		drawLit(graphics, light, new Rectangle(left, top, size, size), (target) => {
			target.alpha(anim.alpha);
			drawPose(target, sprite, spent ? sprite.spent : sprite.figure, pose, left, top, scale);
			target.alpha(1);
		});

		if (anim.flash > 0) {
			graphics.alpha(anim.alpha * anim.flash * 0.8);
			drawPose(graphics, sprite, sprite.flash, pose, left, top, scale);
			graphics.alpha(1);
		}

		this.renderRings(graphics, anim, new Vector2D(footX, footY - cellSize * UnitTheme.figureMiddle), (cellSize * UnitTheme.tokenSize) / 2);
	}

	/** The ring that closes in on a unit gathering itself, and the one that opens over a unit struck by a critical. */
	private renderRings(graphics: Graphics, anim: CombatAnimationData, centre: Vector2D, radius: number): void {
		if (anim.charge > 0) {
			this.renderRing(graphics, UnitTheme.chargeRing[anim.chargeKind], anim.alpha * anim.charge, centre, radius * (0.4 + (1 - anim.charge) * 1.6));
		}

		if (anim.critFlash > 0) {
			this.renderRing(graphics, UnitTheme.critRing, anim.alpha * anim.critFlash, centre, radius * (1 + (1 - anim.critFlash) * 1.4));
		}
	}

	private renderRing(graphics: Graphics, color: Color, alpha: number, centre: Vector2D, radius: number): void {
		graphics.alpha(alpha);
		graphics
			.strokeColor(color)
			.lineStyle({ width: 2 })
			.strokeCircle(new Circle(centre.x, centre.y, radius));
		graphics.alpha(1);
	}

	private renderToken(graphics: Graphics, light: MapLightView | null, unit: UnitData, anim: CombatAnimationData, x: number, y: number, cellSize: number): void {
		const centre = new Vector2D(x + cellSize / 2, y + cellSize / 2);
		const radius = (cellSize * UnitTheme.tokenSize) / 2;

		const tokenAlpha = anim.alpha * (unit.hasMoved ? UnitTheme.movedAlpha : 1);

		// Half a tile of room around the token, for its shadow.
		const area = new Rectangle(x - cellSize / 2, y - cellSize / 2, cellSize * 2, cellSize * 2);

		drawLit(graphics, light, area, (target) => {
			target.alpha(anim.alpha);
			target.fillColor(UnitTheme.shadow).fillCircle(new Circle(centre.x, centre.y + radius * 0.28, radius));

			target.alpha(tokenAlpha);
			drawUnitToken(target, unit.faction, unit.weapon?.type ?? null, centre, radius);
		});

		if (anim.flash > 0) {
			graphics.alpha(anim.alpha * anim.flash * 0.8);
			graphics.fillColor(UnitTheme.hitFlash).fillCircle(new Circle(centre.x, centre.y, radius));
		}

		graphics.alpha(1);
		this.renderRings(graphics, anim, centre, radius);
	}

	/**
	 * The HP bar under the unit: a dark border, the empty track, then a fill in
	 * the unit's faction colour as wide as its remaining HP fraction. Runs the
	 * full width of the tile, pinned just inside the bottom edge. Full opacity
	 * regardless of `hasMoved` - a hurt unit needs to read as hurt even once it
	 * has acted.
	 */
	private renderHealthBar(graphics: Graphics, unit: UnitData, currentHP: number, x: number, y: number, cellSize: number, fillColor: Color): void {
		const maxHP = unit.stats.hp;

		if (maxHP <= 0) {
			return;
		}

		const ratio = clamp01(currentHP / maxHP);
		const height = UnitTheme.healthBarHeight;
		const width = cellSize - UnitTheme.healthBarPadding * 2;
		const left = x + UnitTheme.healthBarPadding;
		const top = y + cellSize - height - UnitTheme.healthBarInset;

		graphics.fillColor(UnitTheme.tokenOutline).fillRectangle(new Rectangle(left, top - 1, width, height + 2));
		graphics.fillColor(UnitTheme.health.track).fillRectangle(new Rectangle(left, top, width, height));

		const fill = Math.round(width * ratio);

		if (fill > 0) {
			graphics.fillColor(fillColor).fillRectangle(new Rectangle(left, top, fill, height));
		}
	}
}
