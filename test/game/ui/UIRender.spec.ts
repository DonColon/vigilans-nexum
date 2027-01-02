import { afterEach, beforeEach, expect, suite, test, vi } from "vitest";
import { TransformComponent } from "@/core/ecs/components/TransformComponent";
import { World } from "@/core/ecs/World";
import { EventBus } from "@/core/events/EventBus";
import { Display } from "@/core/graphics/Display";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { DialogComponent, DialogPortrait, NO_PORTRAIT } from "@/game/ui/components/DialogComponent";
import { UIRenderSystem } from "@/game/ui/systems/UIRenderSystem";
import * as panel from "@/game/ui/view/UIPanel";
import { DIALOG_BODY_LINES, DIALOG_PORTRAIT, DIALOG_PORTRAIT_GAP, dialogBox } from "@/game/ui/view/UILayout";
import { UITheme } from "@/game/ui/view/UITheme";
import * as token from "@/game/units/view/UnitToken";

/** The textbox on the screen: whose face stands in it, and where the words go beside it. */
suite("UI Render Test Suite", () => {
	const world = ServiceRegistry.get<World>(World);
	const events = ServiceRegistry.get<EventBus>(EventBus);
	const display = new Display("ui-render-test", { dimension: { width: 1280, height: 720 }, layers: { 1: "ui" } });
	const box = dialogBox(display.getViewportDimension());
	const dardan: DialogPortrait = { sprite: "dardan", className: "citizen", faction: "player" };

	world.registerComponent(TransformComponent);
	world.registerComponent(DialogComponent);

	beforeEach(() => {
		vi.spyOn(panel, "uiAssetsReady").mockReturnValue(true);
		vi.spyOn(panel, "drawPanel").mockImplementation(() => undefined);
		vi.spyOn(panel, "drawPanelFrame").mockImplementation(() => undefined);
		vi.spyOn(display.getLayer("ui"), "fillRectangle").mockReturnThis();
	});

	afterEach(() => {
		vi.restoreAllMocks();
		world.getEntities().forEach((entity) => world.unregisterEntity(entity));
		events.processQueue();
	});

	/** Draws one page and says where its words began and whose face was drawn. */
	const render = (portrait: DialogPortrait, speaker = "Dardan") => {
		const entity = world.createEntity();
		entity.addComponent(TransformComponent, new TransformComponent({ x: box.getPosition().x, y: box.getPosition().y }).toObject());
		entity.addComponent(DialogComponent, {
			id: "dialog",
			speaker,
			speakers: [],
			portraits: [portrait],
			sides: [],
			pages: ["Hallo"],
			pageIndex: 0,
			pageElapsed: 0,
			revealAll: true,
			closed: false
		});
		events.processQueue();

		const words = vi.spyOn(panel, "drawText").mockImplementation(() => undefined);
		const face = vi.spyOn(token, "drawUnitBust").mockImplementation(() => undefined);
		const system = new UIRenderSystem(50).initialize();
		system.execute(16);
		system.dispose();

		const drawn = (text: string) => words.mock.calls.find(([, value]) => value === text);

		return {
			left: (drawn("Hallo")?.[2] as number) - box.getPosition().x,
			name: drawn("Dardan"),
			words: drawn("Hallo"),
			face: face.mock.calls[0]
		};
	};

	test("The speaker's picture fills the height of the box at its left, the words stand beside and the name over them", () => {
		const { left, name, words, face } = render(dardan);
		const { x, y } = box.getPosition();
		const { width, height, inset } = DIALOG_PORTRAIT;

		expect(face[2]).toStrictEqual({ ...dardan, weapon: null });
		expect(face[3].getPosition()).toMatchObject({ x: x + inset, y: y + inset });
		expect([face[3].getWidth(), face[3].getHeight()]).toStrictEqual([width, height]);
		expect(height + 2 * inset).toBe(box.getHeight());
		expect(left).toBe(inset + width + DIALOG_PORTRAIT_GAP);

		expect(name?.[2]).toBe(x + left);
		expect(name?.[3]).toBe((words?.[3] as number) - UITheme.lineHeight);

		// Under the name there is still room for a full page.
		expect((name?.[3] as number) - y).toBe(y + box.getHeight() - ((words?.[3] as number) + (DIALOG_BODY_LINES - 1) * UITheme.lineHeight));
	});

	test("A voice without a figure has its name, and the whole box for its words", () => {
		const { left, name, face } = render(NO_PORTRAIT);

		expect(face).toBeUndefined();
		expect(name).toBeDefined();
		expect(left).toBe(UITheme.padding);
	});

	test("Narration has the whole box for its words", () => {
		const { left, face } = render(NO_PORTRAIT, "");

		expect(face).toBeUndefined();
		expect(left).toBe(UITheme.padding);
	});
});
