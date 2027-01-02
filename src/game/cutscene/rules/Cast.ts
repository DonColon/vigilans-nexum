import { AssetStorage } from "@/core/assets/AssetStorage";
import { localizedText } from "@/core/i18n/LocalizedText";
import { ActorData } from "@/game/cutscene/components/CutsceneComponent";
import { CastMember } from "@/game/cutscene/content/Cutscenes";
import { UnitFaction } from "@/game/units/components/UnitComponent";
import { SpriteAssets, SpriteLayers } from "@/game/units/content/SpriteLayers";
import { UnitDocument } from "@/game/units/content/UnitSheets";

/** What everybody starts as. Whoever has clothes of their own as one wears them in every scene. */
const CITIZEN = "citizen";

/** The figures of a scene at their places, named and dressed after their unit sheets where they have one. */
export function castOf(assets: AssetStorage, cast: readonly CastMember[], locale: string, fallbackLocale: string): ActorData[] {
	return cast.map((member) => {
		const sheet = member.unit === undefined ? null : assets.getJson<UnitDocument>(`unit-${member.unit}`);
		const sprite = member.sprite ?? sheet?.sprite ?? "";

		return {
			id: member.id,
			name: member.name === undefined ? (sheet?.name ?? "") : localizedText(member.name, locale, fallbackLocale),
			calledBy: member.name === undefined ? (sheet?.firstName ?? sheet?.name ?? "") : localizedText(member.name, locale, fallbackLocale),
			sprite,
			className: sheet === null || hasOwnClothes(assets, sprite) ? CITIZEN : sheet.class,
			faction: member.side ?? UnitFaction.PLAYER,
			weapon: member.weapon ?? "",
			column: member.at[0],
			row: member.at[1],
			facing: member.facing,
			hidden: member.hidden ?? false,
			lying: false,
			path: [],
			walked: 0,
			pace: 0,
			gaze: "",
			hopping: 0,
			trembling: 0,
			exchange: [],
			exchanged: 0,
			exchangeFacing: member.facing
		};
	});
}

function hasOwnClothes(assets: AssetStorage, sprite: string): boolean {
	return assets.hasJson(SpriteAssets.layers) && assets.getJson<SpriteLayers>(SpriteAssets.layers).uniques[sprite]?.[CITIZEN] !== undefined;
}
