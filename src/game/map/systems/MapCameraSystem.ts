import { Query } from "@/core/ecs/Query";
import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { World } from "@/core/ecs/World";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { EventBus } from "@/core/events/EventBus";
import { UnsubscribeFunction } from "@/core/events/GameEvents";
import { Display } from "@/core/graphics/Display";
import { GameCoreService } from "@/core/service/GameCoreService";
import { CursorComponent } from "@/game/map/components/CursorComponent";
import { GridComponent } from "@/game/map/components/GridComponent";
import { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
import { StageComponent } from "@/game/map/components/StageComponent";
import { CAMERA_GLIDE_MS, CAMERA_PAN_MS, cameraCentred, cameraGlide, cameraOffset, cameraOpening, cameraShake } from "@/game/map/rules/MapCamera";

/**
 * The battle map's camera. Everything on the map hangs below the map's
 * transform, so moving that one transform moves the tiles, the units and every
 * overlay together, and where anything is on screen is always read off it - no
 * renderer knows a camera exists.
 *
 * It follows the cursor, which is also how it follows everything else: the
 * enemy phase puts the cursor on whoever is acting, the forecast on its target.
 * A battle opens with the view already centred on the field it is fought on, or
 * on the commander when that field is larger than the screen, once the units
 * feature has confined the grid and dropped the cursor; from then on the view
 * glides. While the map is a stage ([[StageComponent]]) it is led to the tile
 * shown there instead, and follows the cursor again from wherever that left it.
 */
export class MapCameraSystem extends UpdateSystem {
	@GameCoreService(Display)
	private display!: Display;

	@GameCoreService(EventBus)
	private events!: EventBus;

	@GameCoreService(World)
	private world!: World;

	/** Where the view is going, as opposed to where it has got to. */
	private target: { map: string; x: number; y: number } | null = null;

	/** Pixels the trembling ground holds the view off its place by, this frame. */
	private jolt = 0;

	/** The battle has just been set up: the next frame centres rather than glides. */
	private opening = false;

	private unsubscribe: UnsubscribeFunction | null = null;

	public initialize(): this {
		this.queries = {
			maps: new Query({ allowlist: [GridComponent, TransformComponent] }),
			cursors: new Query({ allowlist: [CursorComponent, GridPositionComponent] })
		};

		// Below the units feature's own handler (0), so the cursor is on the commander.
		this.unsubscribe = this.events.subscribe(
			"map:ready",
			() => {
				this.opening = true;
			},
			-10
		);

		return this;
	}

	public dispose(): void {
		this.unsubscribe?.();
		this.unsubscribe = null;
		super.dispose();
	}

	public execute(elapsed: number): void {
		const map = this.queries.maps.getSingleResult();
		const cursor = this.queries.cursors.getSingleResult();

		if (map === null || cursor === null) {
			return;
		}

		const grid = map.getComponent(GridComponent).read();
		const stage = this.world.entityWith(StageComponent)?.getComponent(StageComponent);
		const tile = stage?.read() ?? cursor.getComponent(GridPositionComponent).read();
		const size = GridComponent.dimension(grid);
		const viewport = this.display.getViewportDimension();
		const transform = map.getComponent(TransformComponent);
		const shaken = transform.read();
		const local = { ...shaken, x: shaken.x - this.jolt };
		this.jolt = 0;

		const across = { cursor: tile.column * grid.cellSize, cellSize: grid.cellSize, mapSize: size.width, viewSize: viewport.width };
		const down = { cursor: tile.row * grid.cellSize, cellSize: grid.cellSize, mapSize: size.height, viewSize: viewport.height };

		if (stage?.read().cut === true) {
			this.opening = false;
			this.target = { map: map.getID(), x: cameraCentred(across), y: cameraCentred(down) };
			transform.update({ ...local, x: this.target.x, y: this.target.y });
			stage.update({ ...stage.read(), cut: false });
			return;
		}

		if (this.opening) {
			this.opening = false;
			const field = GridComponent.fieldBounds(grid);

			this.target = {
				map: map.getID(),
				x: cameraOpening({ ...across, fieldStart: field.column * grid.cellSize, fieldSize: field.columns * grid.cellSize }),
				y: cameraOpening({ ...down, fieldStart: field.row * grid.cellSize, fieldSize: field.rows * grid.cellSize })
			};
			transform.update({ ...local, x: this.target.x, y: this.target.y });
			return;
		}

		const from = this.target?.map === map.getID() ? this.target : { x: local.x, y: local.y };

		this.target =
			stage === undefined
				? { map: map.getID(), x: cameraOffset({ ...across, offset: from.x }), y: cameraOffset({ ...down, offset: from.y }) }
				: { map: map.getID(), x: cameraCentred(across), y: cameraCentred(down) };

		const glide = stage === undefined ? CAMERA_GLIDE_MS : CAMERA_PAN_MS;
		const x = cameraGlide(local.x, this.target.x, elapsed, glide);
		const y = cameraGlide(local.y, this.target.y, elapsed, glide);

		if (stage !== undefined && stage.read().shake > 0) {
			stage.update({ ...stage.read(), shake: Math.max(0, stage.read().shake - elapsed) });
			this.jolt = cameraShake(stage.read().shake);
		}

		if (x + this.jolt !== shaken.x || y !== shaken.y) {
			transform.update({ ...local, x: x + this.jolt, y });
		}
	}
}
