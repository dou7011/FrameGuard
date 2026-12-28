import { byId, create } from "./dom.js";
import { FRAME_CHECK_TEXT, formatSeconds } from "./labels.js";

export class ComparisonView {
	#onShowFrame;
	#toggle = byId("compare");
	#figure = byId("comparison");
	#shot = byId("comparison-shot");
	#caption = byId("comparison-caption");
	#check = byId("comparison-check");
	#videoCaption = byId("video-caption");
	#shots = byId("shots");
	#buttons = new Map();
	#isOpen = false;

	constructor({ onShowFrame }) {
		this.#onShowFrame = onShowFrame;
		this.#toggle.addEventListener("click", () => this.#setOpen(!this.#isOpen));
	}

	show({ shotPlans, timeline, capturer }) {
		this.#toggle.disabled = false;
		this.#renderButtons(shotPlans);
		return this.#renderStill(shotPlans[0], timeline, capturer);
	}

	markFrame(frame) {
		for (const [shotFrame, button] of this.#buttons) {
			button.setAttribute("aria-pressed", String(shotFrame === frame));
		}
	}

	clear() {
		this.#setOpen(false);
		this.#toggle.disabled = true;
		this.#buttons.clear();
		for (const element of [
			this.#shots,
			this.#shot,
			this.#caption,
			this.#check,
		]) {
			element.replaceChildren();
		}
	}

	#setOpen(isOpen) {
		this.#isOpen = isOpen;
		this.#figure.hidden = !isOpen;
		this.#videoCaption.hidden = !isOpen;
		this.#toggle.setAttribute("aria-pressed", String(isOpen));
	}

	#renderButtons(shotPlans) {
		this.#buttons.clear();
		const buttons = shotPlans.map(({ label, frame, missingReason }) => {
			const button = create(
				"button",
				{
					type: "button",
					className: "chip",
					disabled: frame === null,
					title: missingReason ?? "",
					"aria-pressed": "false",
					onclick: () => this.#onShowFrame(frame),
				},
				label,
			);
			if (frame !== null) {
				this.#buttons.set(frame, button);
			}
			return button;
		});
		this.#shots.replaceChildren(...buttons);
	}

	#renderStill({ label, frame, missingReason }, timeline, capturer) {
		const caption =
			frame === null
				? `${label}（定格）`
				: `${label}（定格）　第 ${frame} 幀，${formatSeconds(timeline.startOf(frame))}`;
		this.#caption.textContent = caption;
		this.#check.textContent = "";
		if (frame === null) {
			this.#shot.textContent = missingReason;
			capturer.stop();
			return Promise.resolve();
		}
		this.#shot.textContent = "擷取中";
		return capturer.capture(frame, (captured) => {
			if (!captured) {
				this.#shot.textContent =
					"瀏覽器無法擷取這一幀，請改按下方的對照按鈕，在影片中檢視。";
				return;
			}
			const { canvas, check } = captured;
			canvas.setAttribute("role", "img");
			canvas.setAttribute("aria-label", caption);
			this.#shot.replaceChildren(canvas);
			this.#check.textContent = FRAME_CHECK_TEXT[check];
		});
	}
}
