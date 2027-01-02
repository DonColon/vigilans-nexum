import { AssetStorage } from "@/core/assets/AssetStorage";
import { Query, QueryList } from "@/core/ecs/Query";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { GameCoreService } from "@/core/service/GameCoreService";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { animatedFrame, parseTileAnimations, TileAnimations, tileAnimationsAsset, TileAnimationsDocument } from "@/game/map/content/TileAnimations";
import { isStaged } from "@/game/map/rules/ActiveMap";
import { MapRenderSystem } from "@/game/map/systems/MapRenderSystem";
import { MapTheme } from "@/game/map/view/MapTheme";

/**
 * Draws the tile cursor: the four corner brackets of the tileset, moving the
 * way the tileset animates them. Reads the position off the transform, so the
 * cursor follows the map wherever the map is placed. Draws nothing until the
 * tileset and its animations have loaded.
 */
export class CursorRenderSystem extends MapRenderSystem {
	protected queries!: QueryList;

	@GameCoreService(AssetStorage)
	private assetStorage!: AssetStorage;

	/** Milliseconds the cursor has been drawn for - the clock of its animation. */
	private time = 0;

	private animations: TileAnimations | null = null;

	public initialize(): this {
		this.queries = {
			cursors: new Query({ allowlist: [CursorComponent, TransformComponent] }),
			grids: new Query({ allowlist: [GridComponent] })
		};

		this.time = 0;

		return this;
	}

	public execute(elapsed: number): void {
		const graphics = this.display.getLayer("gameplay");
		graphics.clearCanvas();

		const map = this.queries.grids.getSingleResult();
		const { sheet, frame, tileSize } = MapTheme.cursor;
		const animations = this.loadedAnimations(sheet);

		if (map === null || isStaged(this.world) || animations === null || !this.assetStorage.hasSpritesheet(sheet)) {
			return;
		}

		this.time += elapsed;

		const { cellSize } = map.getComponent(GridComponent).read();
		const transforms = this.transforms();
		const shown = animatedFrame(animations, frame, 0, 0, this.time);

		graphics.imageSmoothing();

		for (const entity of this.queries.cursors.getResult()) {
			const position = transforms.getWorldPosition(entity);

			if (position !== null) {
				graphics.drawTile(sheet, shown, position.x, position.y, cellSize / tileSize);
			}
		}
	}

	/** How the tiles of the cursor's sheet move, or null while that is still loading. */
	private loadedAnimations(sheet: string): TileAnimations | null {
		const asset = tileAnimationsAsset(sheet);

		if (this.animations === null && this.assetStorage.hasJson(asset)) {
			this.animations = parseTileAnimations(this.assetStorage.getJson<TileAnimationsDocument>(asset));
		}

		return this.animations;
	}
}
