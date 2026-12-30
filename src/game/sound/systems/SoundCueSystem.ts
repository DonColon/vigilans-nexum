import { UpdateSystem } from "@/core/ecs/UpdateSystem";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { GameStateManager } from "@/core/GameStateManager";
import { GameCoreService } from "@/core/service/GameCoreService";
import { ChainComponent } from "@/game/chain/components/ChainComponent";
import { BattleAnimationComponent, BattleAnimationData } from "@/game/combat/components/BattleAnimationComponent";
import { battleAnimationDuration, strikeTimes } from "@/game/combat/view/BattleAnimation";
import { ExperienceComponent, ExperiencePhase } from "@/game/experience/components/ExperienceComponent";
import { EXPERIENCE_POINT_DURATION, experienceFillDuration } from "@/game/experience/view/ExperienceBar";
import { WalkComponent } from "@/game/movement/components/WalkComponent";
import { WALK_STEP_MS } from "@/game/movement/view/PathWalk";
import { SoundId } from "@/game/sound/content/Sounds";
import { Cue, experienceCues, shieldCue, soundsBetween, stepCues, strikeCues } from "@/game/sound/rules/Cues";
import { focusSound, screenFocus, ScreenFocus } from "@/game/sound/rules/ScreenFocus";
import { UnitComponent } from "@/game/units/components/UnitComponent";

/** An animation being listened along to: its cues, and how far they have been played. */
interface Track {
	cues: Cue[];
	heard: number;
}

/**
 * The sounds of moments no event marks. Once the clocks and the screens have
 * run, it compares them with the frame before and requests what fell in
 * between: the swings and hits of a fight, the shield giving way, the steps of
 * a walk, the notes of the experience bar, a highlight moving on.
 *
 * An animation that is switched off starts at its own end, so its cues lie
 * behind it from the first frame and stay silent.
 */
export class SoundCueSystem extends UpdateSystem {
	@GameCoreService(GameStateManager)
	private stateManager!: GameStateManager;

	@GameCoreService(EventBus)
	private events!: EventBus;

	@GameCoreService(World)
	private world!: World;

	/** By the entity the animation runs on. */
	private tracks = new Map<string, Track>();
	private focus: ScreenFocus | null = null;
	/** The shield as it last stood, and whose it is - a new battle's is not a broken one. */
	private shield: { targetId: string; points: number } | null = null;
	private levelShown = "";

	public initialize(): this {
		return this;
	}

	public execute(): void {
		// Read off the world, not a query: an animation is to be heard from its first frame.
		const running = new Set<string>();

		this.followFights(running);
		this.followWalks(running);
		this.followExperience(running);

		for (const id of this.tracks.keys()) {
			if (!running.has(id)) {
				this.tracks.delete(id);
			}
		}

		const focus = screenFocus(this.stateManager.peek(), this.world);
		this.request(focusSound(this.focus, focus));
		this.focus = focus;
	}

	private request(sound: SoundId | null): void {
		if (sound !== null) {
			this.events.dispatch("sound:requested", { sound });
		}
	}

	/** Requests what an animation passed since the last frame, laying its cues out when it is new. */
	private follow(id: string, elapsed: number, skipped: boolean, cues: () => Cue[]): Track {
		let track = this.tracks.get(id);

		if (track === undefined) {
			// From just before the start, so that a cue at 0 is heard.
			track = { cues: cues(), heard: skipped ? elapsed : -1 };
			this.tracks.set(id, track);
		}

		for (const sound of soundsBetween(track.cues, track.heard, elapsed)) {
			this.request(sound);
		}

		track.heard = elapsed;

		return track;
	}

	private followFights(running: Set<string>): void {
		const entity = this.world.entityWith(BattleAnimationComponent);
		const fight = entity?.getComponent(BattleAnimationComponent).read() ?? null;
		let track: Track | null = null;

		if (entity !== null && fight !== null) {
			running.add(entity.getID());
			track = this.follow(entity.getID(), fight.elapsed, fight.elapsed >= battleAnimationDuration(fight.steps), () => strikeCues(fight.steps, strikeTimes(fight.steps)));
		}

		this.followShield(fight, track);
	}

	/** The shield is worn down as the fight is decided, a frame into its animation; the sound waits for the blow that did it. */
	private followShield(fight: BattleAnimationData | null, track: Track | null): void {
		const chain = this.world.entityWith(ChainComponent)?.getComponent(ChainComponent).read();
		const before = this.shield;
		this.shield = chain === undefined ? null : { targetId: chain.targetId, points: chain.shield };

		if (before === null || this.shield === null || before.targetId !== this.shield.targetId || this.shield.points >= before.points) {
			return;
		}

		const broken = this.shield.points === 0;

		if (fight === null || track === null) {
			this.request(broken ? SoundId.SHIELD_BREAK : SoundId.SHIELD_CRACK);
			return;
		}

		const cue = shieldCue(fight.steps, strikeTimes(fight.steps), fight.attackerId === this.shield.targetId ? "attacker" : "defender", broken);

		if (cue.at > track.heard) {
			track.cues.push(cue);
		} else {
			this.request(cue.sound);
		}
	}

	private followWalks(running: Set<string>): void {
		for (const unit of this.world.entitiesWith(WalkComponent)) {
			const walk = unit.getComponent(WalkComponent).read();

			running.add(unit.getID());
			this.follow(unit.getID(), walk.elapsed, false, () => stepCues(walk.path.length, WALK_STEP_MS, unit.getComponent(UnitComponent).read().className));
		}
	}

	private followExperience(running: Set<string>): void {
		const entity = this.world.entityWith(ExperienceComponent);

		if (entity === null) {
			this.levelShown = "";
			return;
		}

		const bar = entity.getComponent(ExperienceComponent).read();

		if (bar.phase === ExperiencePhase.LEVEL_UP) {
			if (this.levelShown !== entity.getID()) {
				this.levelShown = entity.getID();
				this.request(SoundId.LEVEL_UP);
			}

			return;
		}

		running.add(entity.getID());
		this.follow(entity.getID(), bar.elapsed, bar.elapsed >= experienceFillDuration(bar), () => experienceCues(bar.gained, EXPERIENCE_POINT_DURATION));
	}
}
