/** The maps drawn with the tileset, by file name in src/assets/data/maps. */
export const SCENES = [
	"market-square",
	"bellum-orphanage-war",
	"bellum-burning-streets",
	"bellum-bunker",
	"bellum-ruins",
	"bellum-marketplace",
	"adolla-landscape",
	"athea-colosseum",
	"emira-imperial-palace",
	"eravan-fortress",
	"island-of-the-dajjal",
	"kala-harbor",
	"nexus-dimension",
	"sea-battle",
	"solmare-oasis",
	"temple-light-guardians",
	"velinor-mist-forest"
];

/** The tile that can lie under units and see-through tiles, by the name shown. */
export const GROUNDS: Record<string, string> = { Grass: "grass0", Sand: "sand0", Snow: "snow0", Cobble: "cobble0", "Dark floor": "darkfloor0", "Wood floor": "woodfloor0" };

/** Finished sprites that stand on the maps, in the order they are placed. */
export const CAST = [
	"playable/dardan",
	"playable/hasan",
	"playable/leona",
	"playable/maksimo",
	"playable/tifa",
	"playable/lina",
	"playable/ivan",
	"playable/claude",
	"playable/marven",
	"playable/elena"
];

/** How many units of the cast walk; the others stand. */
export const WALKERS = 4;
