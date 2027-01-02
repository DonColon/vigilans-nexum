import { expect, suite, test } from "vitest";
import { EntityType } from "@/core/ecs/Entity";
import { World } from "@/core/ecs/World";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { TalkComponent } from "@/game/talk/components/TalkComponent";
import { restoreBattle, suspendedTurn, wasPreparing } from "@/game/campaign/rules/Suspension";

suite("Suspension Test Suite", () => {
	const entity = (components: EntityType["components"]): EntityType => ({ id: "saved", enabled: true, states: [], components });

	test("The turn a battle was suspended in is read off its record, or 0 without one", () => {
		expect(suspendedTurn([entity({ cursor: {} }), entity({ turn: { number: 4 } })])).toBe(4);
		expect(suspendedTurn([entity({ cursor: {} })])).toBe(0);
	});

	test("A battle counts as being prepared until its preparations are done, and one without any never does", () => {
		expect(wasPreparing([entity({ prepare: { mode: "menu" } })])).toBe(true);
		expect(wasPreparing([entity({ prepare: { mode: "done" } })])).toBe(false);
		expect(wasPreparing([entity({ turn: { number: 1 } })])).toBe(false);
	});

	test("A conversation written after the save is there in the resumed battle, one already held stays held", () => {
		const world = ServiceRegistry.get<World>(World);
		const talk = world.createEntity();
		const conversation = (id: string) => ({ id, between: ["a", "b"], pages: [{ speaker: "a", text: { en: id } }] });

		if (!world.hasComponent(TalkComponent)) {
			world.registerComponent(TalkComponent);
		}

		talk.addComponent(TalkComponent, { conversations: [conversation("old"), conversation("new")], talked: [] });
		restoreBattle(world, [entity({ talk: { conversations: [conversation("old")], talked: ["old"] } })]);

		expect(TalkComponent.remaining(talk.getComponent(TalkComponent).read()).map(({ id }) => id)).toStrictEqual(["new"]);
		world.unregisterEntity(talk);
	});
});
