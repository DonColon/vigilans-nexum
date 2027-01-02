import { Game } from "@/core/Game";
import { gameConfiguration } from "@/game.config";
import { AIFeature } from "@/game/ai";
import { CampaignFeature } from "@/game/campaign";
import { ChainFeature } from "@/game/chain";
import { CombatFeature } from "@/game/combat";
import { CutsceneFeature } from "@/game/cutscene";
import { ExperienceFeature } from "@/game/experience";
import { ConvoyFeature } from "@/game/convoy";
import { SoundFeature } from "@/game/sound";
import { StaffFeature } from "@/game/staff";
import { LocksFeature } from "@/game/locks";
import { LightingFeature } from "@/game/lighting";
import { MapFeature } from "@/game/map";
import { MovementFeature } from "@/game/movement";
import { ObjectiveFeature } from "@/game/objective";
import { OptionsFeature } from "@/game/options";
import { PositionalFeature } from "@/game/positional";
import { PrepareFeature } from "@/game/prepare";
import { RosterFeature } from "@/game/roster";
import { StatusFeature } from "@/game/status";
import { TalkFeature } from "@/game/talk";
import { ThreatFeature } from "@/game/threat";
import { TradeFeature } from "@/game/trade";
import { TurnFeature } from "@/game/turn";
import { UIFeature } from "@/game/ui";
import { UnitsFeature } from "@/game/units";
import { VisitFeature } from "@/game/visit";
import { EventBus } from "@/core/events/EventBus";
import { Display } from "@/core/graphics/Display";
import { InputDevice } from "@/core/input/InputDevice";
import { VirtualPadOverlay } from "@/core/input/virtualpad/VirtualPadOverlay";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { jumpToScene } from "@/dev/SceneJump";
import { setUpMobileScreen } from "@/game/input/MobileScreen";
import { touchControls } from "@/game/input/TouchControls";

const game = new Game(gameConfiguration);

// On a phone: the touch pad over the game - pressing the same gamepad buttons
// every command already listens to - a note to turn the device sideways, and
// fullscreen on the first touch.
const touchPad = new VirtualPadOverlay(ServiceRegistry.get(InputDevice).getVirtualPad(), touchControls());
setUpMobileScreen(ServiceRegistry.get(Display));

const ui = new UIFeature({ demo: false });
const units = new UnitsFeature();
const turn = new TurnFeature({ dependencies: [units] });
const combat = new CombatFeature({ dependencies: [units] });
const movement = new MovementFeature({ dependencies: [units, ui] });
const ai = new AIFeature({ dependencies: [units, turn, combat, movement] });

game.install(new MapFeature());
// The light over the map, computed from its tile map; the units feature draws
// its tokens in it. It only needs the map.
game.install(new LightingFeature());
game.install(ui);
game.install(units);
game.install(turn);
// The army list the global menu's "Units" row opens - and the preparations'
// deploy list; needs the units on the map.
const roster = new RosterFeature({ dependencies: [units] });
game.install(roster);
// The settings screen its "Options" row opens, and the title menu's. It owns no map state of its own -
// the settings live on the OptionsService, which everything else reads.
const options = new OptionsFeature();
game.install(options);
// The battle forecast the "Attack" command opens; needs the units on the map.
game.install(combat);
// The staff list and target choice the "Staff" command opens; needs the units
// on the map and the UI feature for the list.
game.install(new StaffFeature({ dependencies: [units, ui] }));
// The experience a fight or a heal is worth, and the level it may reach: needs
// the units to hand the points to and the UI feature for the level-up notice.
// Installed after the combat and staff features it scores.
game.install(new ExperienceFeature({ dependencies: [units, ui] }));
// The conversations the "Talk" command plays; needs the units on the map and
// the UI feature for the textbox they are shown in.
game.install(new TalkFeature({ dependencies: [units, ui] }));
// The trade screen the "Trade" command opens; needs the units on the map.
game.install(new TradeFeature({ dependencies: [units] }));
// The army convoy, which takes anything a unit is handed and has no room for.
// Installed before the visit feature, which is the only thing handing gifts out
// so far and waits on its answer.
const convoy = new ConvoyFeature({ dependencies: [units, ui] });
game.install(convoy);
// The houses the "Visit" command knocks at: it opens their doors on the map at
// the top of the battle, needs the units to hand anything over to and the
// convoy to catch what will not fit.
game.install(new VisitFeature({ dependencies: [units, convoy] }));
// The locked doors and chests the "Door" and "Chest" commands open: needs the
// units carrying the keys and the convoy to catch a find that will not fit.
game.install(new LocksFeature({ dependencies: [units, convoy] }));
// Moving a unit needs the units on the map and the UI feature for its command
// menus - the install order and the dependencies both say so.
game.install(movement);
// The positional abilities - Shove, Swap, Reposition, Knockback, Draw Back,
// Mystic Pull - the command menu offers a row for. They slide the pieces with
// the movement feature's walk, so they are installed after it; the move flow
// asks their rules which rows to offer, the way it asks the talk rules.
game.install(new PositionalFeature({ dependencies: [units, movement] }));
// The shield of a Special enemy and the chain attack against it: the strikes go
// through the combat feature and the row sits on the movement feature's menu.
game.install(new ChainFeature({ dependencies: [units, ui, combat, movement] }));
// The enemy-range overlay - one enemy on confirm, the whole army on the R
// button. It sits above the move flow on map:tileConfirmed, so it is installed
// after it; it only needs the units on the map.
game.install(new ThreatFeature({ dependencies: [units] }));
// Looking at a unit: the hover card beside whichever one the cursor rests on,
// and the unit sheet the info button (I / Q, Y / LB) opens over it. It only
// needs the units on the map.
game.install(new StatusFeature({ dependencies: [units] }));
// The enemy phase: what the other side does once the turn is handed to it. It
// walks and fights through the movement and combat features, so it is installed
// after both, and after the turn feature whose phases it acts in.
game.install(ai);
// What the battle is for: the objective off the deployment sheet, decided
// after every death and on "Seize", and the victory / defeat banner that
// starts the battle over. It stops the turns and holds the enemy phase, so it
// is installed after both.
const objective = new ObjectiveFeature({ dependencies: [units, turn, ai] });
game.install(objective);
// The game around the battles: the title screen, the chapter cards, and the
// save that carries the army from one chapter to the next. It puts the title
// menu up through the UI feature, opens the settings from it, lays the saved roster over the units and
// the convoy once a battle is set up, and takes a won battle off the
// objective feature's hands, so it is installed after all of them.
const campaign = new CampaignFeature({ dependencies: [ui, units, options, convoy, objective] });
game.install(campaign);
// Battle preparations: the screen over the map before the first turn, where
// the run's army is picked, placed and equipped. It reads the run off the
// campaign feature, moves the cursor with the map's commands, opens its lists
// through the UI feature and holds the turn feature's opening banner back, so
// it is installed after all of them.
const prepare = new PrepareFeature({ dependencies: [ui, units, convoy, turn, campaign, roster] });
game.install(prepare);
// The scenes before and after the battles. They hold the opening turn back and
// take a decided battle ahead of the campaign, speak through the UI feature's
// textbox, and come after the preparations.
game.install(new CutsceneFeature({ dependencies: [ui, units, turn, ai, objective, campaign, prepare] }));
// What all of it sounds like. It listens to every feature above and watches
// their screens and animations, so it is installed last.
game.install(new SoundFeature({ dependencies: [ui, units, turn, combat, movement, campaign] }));
// A bundle that fails to load or a database that will not open stops the game
// before the first frame - say why rather than leave a blank canvas.
game.start().catch((error: unknown) => console.error("The game could not be started:", error));

// Dev-only handles so the loop can be driven by hand when rAF is throttled
// (browser automation, a backgrounded tab) and the touch pad shown or hidden
// at will. Stripped from production builds.
if (import.meta.env.DEV) {
	Object.assign(window, { game, touchPad });
	jumpToScene(window.location.search);
}

// Offline play: the service worker (written by tools/offline.ts at build time)
// stores the whole game on the first visit and serves it from then on. Only once
// the game has fetched everything itself: on a first visit the worker asks for
// every file too, and would take the line from the title screen. Builds only -
// the dev server has no sw.js and must not have its files cached.
if (import.meta.env.PROD && "serviceWorker" in navigator) {
	ServiceRegistry.get<EventBus>(EventBus).subscribeOnce("loading:finished", () => {
		navigator.serviceWorker.register("/sw.js").catch((error: unknown) => console.warn("Offline play is unavailable:", error));
	});
}
