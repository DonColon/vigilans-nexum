import { expect, suite, test } from "vitest";
import { ServiceRegistry } from "@/core/service/ServiceRegistry";
import { Display } from "@/core/graphics/Display";
import { InputBuffer } from "@/core/input/InputBuffer";
import { ofAngle, SwipeInput } from "@/core/input/touchpad/SwipeInput";
import { TouchpadDevice } from "@/core/input/touchpad/TouchpadDevice";

/** Which way a finger goes. A frame must not fail over it, whatever the finger does. */
suite("Swipe Input Test Suite", () => {
	test.each([
		[0, SwipeInput.RIGHT],
		[90, SwipeInput.UP],
		[180, SwipeInput.LEFT],
		[-180, SwipeInput.LEFT],
		[-90, SwipeInput.DOWN],
		[-45, SwipeInput.RIGHT_DOWN],
		[-135, SwipeInput.LEFT_DOWN],
		[360, SwipeInput.RIGHT]
	])("A heading of %i degrees has a direction", (heading, direction) => {
		expect(ofAngle(heading)).toBe(direction);
	});

	test("A tap below the last one does not fail the frame", () => {
		new Display("swipe-test", { dimension: { width: 100, height: 100 }, layers: { 1: "ui" } });
		const display = ServiceRegistry.get<Display>(Display);
		const heard: Record<string, (event: TouchEvent) => void> = {};
		display.addTouchStartListener = (listener) => void (heard.start = listener as never);

		const device = new TouchpadDevice(new InputBuffer());
		const touch = (clientX: number, clientY: number) => {
			const fingers = [{ clientX, clientY, identifier: 1 }];
			return { timeStamp: 1, touches: fingers, changedTouches: fingers, cancelable: true, preventDefault: () => undefined, stopImmediatePropagation: () => undefined } as never;
		};

		// From the corner, where no finger has been yet: down and to the right.
		heard.start(touch(50, 50));
		expect(() => device.update()).not.toThrow();
		expect(device.getInput(SwipeInput.RIGHT_DOWN).current).toBe(true);
	});
});
