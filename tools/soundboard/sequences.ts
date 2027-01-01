/** A sound at a second: [second, sound id]. */
export type Cue = [number, string];

/** Repeats a sound, for steps and bars. */
const repeat = (start: number, id: string, count: number, gap: number) => Array.from({ length: count }, (_, i): Cue => [start + i * gap, id]);

/** Plays sounds one after the other. */
const inTurn = (gap: number, folder: string, names: string[]) => names.map((name, i): Cue => [i * gap, `${folder}/${name}`]);

const ELEMENTS = ["pyro", "hydro", "cryo", "electro", "aero", "geo", "dendro", "lux", "umbra"];

/** Seconds from one file of a set to the next: steps and ticks as fast as in the game, the others with room to hear them. Any other set plays end to end. */
export const PACES: Record<string, number> = { "step/grass": 0.11, "step/armor": 0.11, "step/hooves": 0.34, "step/wings": 0.5, "weapon/sword": 0.8, "hit/normal": 0.8, "exp/tick": 0.06 };

/** The sounds the way they follow each other in the game, as cues. */
export const SEQUENCES: Record<string, Cue[]> = {
	"Full turn": [
		[0, "phase/player"],
		...repeat(2.4, "ui/cursor-move", 4, 0.14),
		[3, "ui/confirm"],
		...repeat(3.7, "step/grass", 6, 0.2),
		[5.1, "ui/menu-open"],
		[5.6, "ui/cursor-move"],
		[5.8, "ui/confirm"],
		[6.8, "weapon/sword"],
		[6.9, "hit/normal"],
		[8, "weapon/bow-draw"],
		[8.65, "weapon/bow"],
		[8.95, "hit/miss"],
		[9.9, "combat/critical-cue"],
		[10.8, "weapon/sword"],
		[10.93, "hit/critical"],
		[12.2, "unit/defeated"],
		...repeat(14, "exp/tick", 16, 0.055),
		[15.1, "exp/level-up"],
		[18.4, "phase/enemy"]
	],
	Attack: [
		[0, "weapon/sword"],
		[0.1, "hit/normal"],
		[1, "weapon/sword"],
		[1.1, "hit/normal"],
		[2, "weapon/sword"],
		[2.1, "hit/no-damage"],
		[3, "weapon/bow-draw"],
		[3.65, "weapon/bow"],
		[3.92, "hit/normal"],
		[4.8, "weapon/sword"],
		[4.9, "hit/normal"],
		[5.15, "hp/drain"]
	],
	"Boss fight": [
		[0, "weapon/sword"],
		[0.1, "hit/normal"],
		[0.14, "combat/shield-crack"],
		[1.1, "weapon/sword"],
		[1.2, "hit/normal"],
		[1.24, "combat/shield-crack"],
		[2.3, "magic/pyro-hit"],
		[2.6, "reaction/vaporize"],
		[3, "combat/shield-break"],
		[4.2, "combat/chain-cue"],
		[5.6, "weapon/sword"],
		[5.7, "hit/normal"],
		[6.2, "weapon/bow"],
		[6.47, "hit/normal"],
		[7, "combat/critical-cue"],
		[7.9, "weapon/sword"],
		[8.03, "hit/critical"]
	],
	Healing: [
		[0, "ui/confirm"],
		[0.6, "staff/cast"],
		[1.7, "staff/heal"],
		[1.95, "hp/gain"]
	],
	"Turn start": [
		[0, "phase/player"],
		[2.6, "status/poison-damage"],
		[2.75, "hp/drain"]
	],
	Movement: [...repeat(0, "step/grass", 8, 0.22), ...repeat(2.2, "step/armor", 6, 0.4), ...repeat(5, "step/hooves", 6, 0.34), ...repeat(7.4, "step/wings", 5, 0.5)],
	Teleport: [
		[0, "staff/cast"],
		[1.2, "position/teleport-out"],
		[2.9, "position/teleport-in"]
	],
	Nexus: [
		[0, "nexus/exchange"],
		[3.2, "nexus/lifeline"],
		[6, "nexus/heartpulse"],
		[11, "nexus/earthbound"],
		[17.2, "nexus/soulcairn"],
		[20.4, "nexus/wavelength"],
		[24.2, "nexus/bloodoath"],
		[28, "nexus/dawnbreak"]
	],
	Elements: ELEMENTS.flatMap((element, i): Cue[] => [
		[i * 2.8, `magic/${element}-cast`],
		[i * 2.8 + 1.05, `magic/${element}-hit`]
	]),
	"Reaction in battle": [
		[0, "magic/hydro-cast"],
		[1.05, "magic/hydro-hit"],
		[2.6, "magic/electro-cast"],
		[3.65, "magic/electro-hit"],
		[3.75, "reaction/shock-charge"]
	],
	"Classic reactions": inTurn(1.9, "reaction", ["vaporize", "melt", "burn", "shock-charge", "freeze", "shock-frost", "overgrow", "swirl", "crystallize"]),
	"Tactical reactions": inTurn(1.8, "reaction", ["snow-shove", "mud", "sandstorm", "chain-frost", "vine-net"]),
	"Light reactions": inTurn(2.4, "reaction", ["sunfire", "rainbow", "light-crystal", "ray-shock", "blinding-vortex", "light-pillar", "holy-bloom"]),
	"Shadow reactions": inTurn(2.8, "reaction", ["shadow-burn", "dark-flood", "grave-frost", "shadow-charge", "nightmare-storm", "shadow-monolith", "soul-eater", "dissolution"]),
	"Triple reactions": inTurn(3.2, "reaction", ["conflagration", "ice-storm", "volcanic-eruption", "biocontamination", "holy-ice-field", "dark-firestorm", "whirl-of-life", "death-frost"]),
	Fields: inTurn(2.2, "field", ["burning-start", "flooded-start", "frozen-start", "electrified-start", "stone-rise", "light-start", "shadow-start"]),
	"Status effects": inTurn(2.2, "status", ["poison", "poison-damage", "freeze", "paralyze", "blind", "fear", "root", "sleep"])
};
