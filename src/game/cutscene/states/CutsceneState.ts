import { AssetStorage } from "@/core/assets/AssetStorage";
import { TransformComponent, TransformData } from "@/core/ecs/components/TransformComponent";
import { Entity } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameState } from "@/core/GameState";
import { GameCoreService } from "@/core/service/GameCoreService";
import { cutsceneCommands } from "@/game/cutscene/commands/CutsceneCommands";
import { CurtainComponent } from "@/game/cutscene/components/CurtainComponent";
import { CutsceneComponent, CutsceneData } from "@/game/cutscene/components/CutsceneComponent";
import { CutsceneStep, Tile } from "@/game/cutscene/content/Cutscenes";
import { CURTAIN_HOLD_MS, CURTAIN_MS, opensDark } from "@/game/cutscene/rules/Staging";
import { GridComponent, GridData } from "@/game/map/components/GridComponent";
import { StageComponent } from "@/game/map/components/StageComponent";
import { TileMapComponent, TileMapData } from "@/game/map/components/TileMapComponent";
import { mapAsset } from "@/game/map/content/Scenario";
import { parseTileMapDocument, TileMapDocument } from "@/game/map/content/TileMapFormat";
import { activeMap } from "@/game/map/rules/ActiveMap";

export interface CutsceneRequest {
	data: CutsceneData;
	camera: Tile;
	steps: CutsceneStep[];
}

/**
 * A scene is played on the map. Pushed over it, it takes the map out of the
 * player's hands; the scene's textbox goes on top of this state while
 * somebody speaks. Set with `request()` just before the state is pushed.
 */
export class CutsceneState extends GameState {
	public static readonly type = "cutscene";

	protected commands = [...cutsceneCommands];

	@GameCoreService(World)
	private readonly world!: World;

	@GameCoreService(AssetStorage)
	private readonly assets!: AssetStorage;

	@GameCoreService(EventBus)
	private readonly events!: EventBus;

	private pending: CutsceneRequest | null = null;
	private steps: CutsceneStep[] = [];
	private camera: Tile = [0, 0];
	private scene: Entity | null = null;

	/** The battle's own map, kept while the scene plays in another place. */
	private battleMap: { grid: GridData; tilemap: TileMapData; transform: TransformData } | null = null;

	public request(request: CutsceneRequest): void {
		this.pending = request;
	}

	public onEnter(): void {
		const request = this.pending;
		this.pending = null;

		if (request !== null) {
			const ownCurtain = opensDark(request.steps);
			const dark = ownCurtain && !request.data.entering ? 1 : this.takeCurtain();

			this.steps = request.steps;
			this.camera = request.camera;
			this.scene = this.world.createEntity();
			this.scene.addComponent(CutsceneComponent, {
				...request.data,
				dark,
				darkTarget: request.data.entering || ownCurtain ? 1 : 0,
				darkSpeed: 1 / CURTAIN_MS,
				pause: dark > 0 && !ownCurtain ? CURTAIN_MS : 0
			});

			if (!request.data.entering) {
				this.takeStage();
			}
		}

		this.resetCommands();
	}

	public onExit(): void {
		this.showMap("");

		if (this.scene !== null) {
			const { dark } = this.scene.getComponent(CutsceneComponent).read();

			if (dark > 0) {
				this.world.createEntity().addComponent(CurtainComponent, { dark, hold: CURTAIN_HOLD_MS });
			}

			this.world.unregisterEntity(this.scene);
			this.scene = null;
		}
	}

	/** The battle goes out of sight and the scene stands in its place. */
	public takeStage(): void {
		const [column, row] = this.camera;

		this.scene?.addComponent(StageComponent, { column, row, cut: true, shake: 0 });
	}

	/** Takes over the curtain the scene before this one left down, and how far down it is. */
	private takeCurtain(): number {
		const curtain = this.world.entityWith(CurtainComponent);

		if (curtain === null) {
			return 0;
		}

		const { dark } = curtain.getComponent(CurtainComponent).read();
		this.world.unregisterEntity(curtain);

		return dark;
	}

	public onPause(): void {}

	/** The textbox closed. Skip may be held through it, so nothing is forgotten here. */
	public onResume(): void {}

	/**
	 * Shows another place on the map's entity, or the battle's own map again
	 * when "". The battle's map is kept as it is and put back as it was, at
	 * the latest when the scene is taken down, skipped or not.
	 */
	public showMap(map: string): void {
		const entity = activeMap(this.world);

		if (entity === null || (map === "" && this.battleMap === null)) {
			return;
		}

		const grid = entity.getComponent(GridComponent);
		const tilemap = entity.getComponent(TileMapComponent);
		const transform = entity.getComponent(TransformComponent);

		if (map === "" && this.battleMap !== null) {
			grid.update(this.battleMap.grid);
			tilemap.update(this.battleMap.tilemap);
			transform.update(this.battleMap.transform);
			this.battleMap = null;
		} else if (this.assets.hasJson(mapAsset(map))) {
			const place = parseTileMapDocument(this.assets.getJson<TileMapDocument>(mapAsset(map)));

			this.battleMap ??= { grid: grid.read(), tilemap: tilemap.read(), transform: transform.read() } as NonNullable<typeof this.battleMap>;
			grid.update(GridComponent.fromTileMap(place, grid.read().cellSize));
			tilemap.update(TileMapComponent.fromDocument(place));
		} else {
			console.error(`The scene plays on "${map}", and there is no such map`);
			return;
		}

		this.events.dispatch("map:changed", {});
	}

	public getScene(): Entity | null {
		return this.scene;
	}

	public getSteps(): readonly CutsceneStep[] {
		return this.steps;
	}
}
