export { MapFeature } from "@/game/map/MapFeature";
export { activeMap, activeGrid, activeCursor, tileToScreen } from "@/game/map/rules/ActiveMap";

export { CursorComponent } from "@/game/map/components/CursorComponent";
export { GridComponent } from "@/game/map/components/GridComponent";
export type { GridData } from "@/game/map/components/GridComponent";
export { GridPositionComponent } from "@/game/map/components/GridPositionComponent";
export type { GridPositionData } from "@/game/map/components/GridPositionComponent";
export { TileMapComponent } from "@/game/map/components/TileMapComponent";
export type { TileMapData } from "@/game/map/components/TileMapComponent";

export { MapState } from "@/game/map/states/MapState";
export type { MapRequest } from "@/game/map/states/MapState";
export { DEFAULT_SCENARIO, DEFAULT_MAP_ASSET, scenarioAsset, mapAsset } from "@/game/map/content/Scenario";

export { MapRenderSystem } from "@/game/map/systems/MapRenderSystem";
export type { MapView } from "@/game/map/systems/MapRenderSystem";
export { CursorSystem } from "@/game/map/systems/CursorSystem";
export { CursorRenderSystem } from "@/game/map/systems/CursorRenderSystem";
export { TileInfoRenderSystem } from "@/game/map/systems/TileInfoRenderSystem";
export { TileInfoHud, terrainName, tileInfoRows, movementCostText, TILE_INFO_HEIGHT, TILE_INFO_BOTTOM, TILE_INFO_ROWS, IMPASSABLE_COST } from "@/game/map/view/TileInfoHud";
export type { TileInfoRow } from "@/game/map/view/TileInfoHud";
export { GridRenderSystem } from "@/game/map/systems/GridRenderSystem";
export { TileMapRenderSystem } from "@/game/map/systems/TileMapRenderSystem";

export { moveCursorCommands } from "@/game/map/commands/MoveCursorCommand";
export { confirmCommands } from "@/game/map/commands/ConfirmCommand";
export { cancelCommands } from "@/game/map/commands/CancelCommand";
export { threatCommands } from "@/game/map/commands/ThreatCommand";
export { infoCommands } from "@/game/map/commands/InfoCommand";
export { MapCommand } from "@/game/map/commands/MapCommand";
export type { MapCommandContext } from "@/game/map/commands/MapCommand";

export { Terrain, terrainProperties, getTerrainProperties, isPassable, IMPASSABLE } from "@/game/map/content/Terrain";
export type { TerrainType, TerrainProperties } from "@/game/map/content/Terrain";
export { parseMapLighting } from "@/game/map/content/MapLighting";
export type { MapLight, MapLighting } from "@/game/map/content/MapLighting";
export { MapTheme } from "@/game/map/view/MapTheme";
