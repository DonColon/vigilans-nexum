import { AssetStorage } from "@/core/assets/AssetStorage";
import { Color } from "@/core/graphics/color/Color";
import { Graphics } from "@/core/graphics/rendering/Graphics";
import { i18n } from "@/core/i18n/I18n";
import { Rectangle } from "@/core/math/geometry/Rectangle";
import { GameCoreService } from "@/core/service/GameCoreService";
import { CurtainComponent } from "@/game/cutscene/components/CurtainComponent";
import { ActorData, CutsceneComponent } from "@/game/cutscene/components/CutsceneComponent";
import { actorPose, actorTile, CUTSCENE_SKIP_KEY, CutsceneTheme, drawSkipHint, hopRise, trembleShift } from "@/game/cutscene/view/CutsceneView";
import { EXCHANGE_MS } from "@/game/cutscene/rules/Staging";
import { drawExchange, drawGlow, exchangeLook } from "@/game/cutscene/view/ExchangeEffect";
import { drawLit, mapLight, MapLightView } from "@/game/lighting/view/MapLight";
import { activeMap, isStaged } from "@/game/map/rules/ActiveMap";
import { MapRenderSystem, MapView } from "@/game/map/systems/MapRenderSystem";
import { drawLying, drawPose, unitSprite } from "@/game/units/view/UnitSprite";
import { UnitTheme } from "@/game/units/view/UnitTheme";

/**
 * Draws the scene that is up: its figures on the map, from the back to the
 * front and in the map's light; the colour over both; the curtain over the map, under the textbox;
 * and how to skip, over everything. The battle's own units, cursor and
 * readouts keep away while the map is a stage ([[StageComponent]]), which is
 * why one system can draw on all three layers after they are done.
 */
export class CutsceneRenderSystem extends MapRenderSystem {
	@GameCoreService(AssetStorage)
	private readonly assets!: AssetStorage;

	/** Milliseconds the scenes have been drawn for - the clock the figures breathe by. */
	private time = 0;

	public initialize(): this {
		this.time = 0;

		return this;
	}

	public execute(elapsed: number): void {
		this.time += elapsed;

		const scene = this.world.entityWith(CutsceneComponent)?.getComponent(CutsceneComponent).read();
		const view = this.mapView(activeMap(this.world));

		if (view === null) {
			return;
		}

		if (scene === undefined || !isStaged(this.world)) {
			this.renderCurtain(scene?.dark ?? this.world.entityWith(CurtainComponent)?.getComponent(CurtainComponent).read().dark ?? 0);
			return;
		}

		const ground = this.display.getLayer("background");
		const light = mapLight(view);
		const figures = scene.actors.filter(({ hidden }) => !hidden).map((actor) => ({ actor, tile: actorTile(actor) }));

		for (const { actor, tile } of figures.sort((one, other) => one.tile.row - other.tile.row)) {
			this.renderActor(ground, light, view, actor, tile);
		}

		for (const { actor } of figures.filter(({ actor }) => actor.exchange.length > 0)) {
			drawExchange(ground, actor.exchange, actor.exchanged / EXCHANGE_MS, view.origin, view.cellSize);
		}

		const viewport = this.display.getViewportDimension();

		if (scene.tinted > 0) {
			ground
				.compositeOperation("multiply")
				.alpha(scene.tinted)
				.fillColor(Color.hex(scene.tint))
				.fillRectangle(new Rectangle(0, 0, viewport.width, viewport.height))
				.alpha(1)
				.compositeOperation("source-over");
		}

		this.renderCurtain(scene.dark);

		if (!scene.over && !scene.leaving) {
			drawSkipHint(this.display.getLayer("ui"), i18n(CUTSCENE_SKIP_KEY), viewport, scene.skipHeld);
		}
	}

	private renderCurtain(dark: number): void {
		if (dark <= 0) {
			return;
		}

		const viewport = this.display.getViewportDimension();

		this.display
			.getLayer("gameplay")
			.alpha(dark)
			.fillColor(CutsceneTheme.curtain)
			.fillRectangle(new Rectangle(0, 0, viewport.width, viewport.height))
			.alpha(1);
	}

	private renderActor(graphics: Graphics, light: MapLightView | null, { origin, cellSize }: MapView, actor: ActorData, tile: { column: number; row: number }): void {
		const { sprite: head, className, faction, weapon } = actor;
		const sprite = unitSprite(this.assets, { sprite: head, className, faction, weapon: weapon === "" ? null : { type: weapon } });

		if (sprite === null) {
			return;
		}

		const scale = cellSize / UnitTheme.spriteTile;

		if (actor.lying) {
			const length = sprite.frame * scale;
			const middle = { x: origin.x + (tile.column + 0.5) * cellSize, y: origin.y + (tile.row + 0.5) * cellSize };
			const area = new Rectangle(Math.round(middle.x - length / 2), Math.round(middle.y - length / 2), length, length);

			drawLit(graphics, light, area, (target) => drawLying(target, sprite, area.getPosition().x, area.getPosition().y, scale));
			return;
		}

		const left = Math.round(origin.x + (tile.column + 0.5) * cellSize - sprite.foot[0] * scale) + trembleShift(actor.trembling);
		const top = Math.round(origin.y + (tile.row + UnitTheme.footLine) * cellSize - sprite.foot[1] * scale) - hopRise(actor.hopping);
		const size = sprite.frame * scale;

		if (actor.exchange.length > 0) {
			const look = exchangeLook(actor.exchanged / EXCHANGE_MS);

			if (look.solid) {
				drawPose(graphics, sprite, sprite.figure, actorPose(actor, this.time), left, top, scale);
			}

			drawGlow(graphics, sprite, actorPose(actor, this.time), { left, top, scale }, look);
			return;
		}

		drawLit(graphics, light, new Rectangle(left, top, size, size), (target) => drawPose(target, sprite, sprite.figure, actorPose(actor, this.time), left, top, scale));
	}
}
