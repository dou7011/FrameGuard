import { byId, create } from "./dom.js";
import { FRAME_CHECK_TEXT, formatSeconds } from "./labels.js";
import { REPLAY_MARGIN_S } from "./timeline.js";

const PREVIEW_STEP_S = 0.01;
const KEY_CONTROLS = "button, a, select, textarea, summary, input";
const ARROW_CONTROLS = "select, textarea, input";

function describeTime(timeS, durationS) {
	return `${formatSeconds(timeS)}／${formatSeconds(durationS)}`;
}

export class PlayerControls {
	#player;
	#video;
	#onError;
	#isKeyboardActive;
	#timeline = null;
	#seek = byId("seek");
	#toggle = byId("toggle-play");
	#stepBack = byId("step-back");
	#stepForward = byId("step-forward");
	#rate = byId("rate");
	#position = byId("position");
	#check = byId("frame-check");

	constructor({ player, video, onError, isKeyboardActive }) {
		this.#player = player;
		this.#video = video;
		this.#onError = onError;
		this.#isKeyboardActive = isKeyboardActive;
		player.addEventListener("change", () => this.#render());
		this.#toggle.addEventListener("click", () => this.togglePlay());
		this.#stepBack.addEventListener("click", () => player.step(-1));
		this.#stepForward.addEventListener("click", () => player.step(1));
		this.#rate.addEventListener("change", () =>
			player.setRate(Number(this.#rate.value)),
		);
		this.#seek.addEventListener("input", () => this.#seekToSlider());
		document.addEventListener("keydown", (event) => this.#handleKey(event));
	}

	open() {
		this.#timeline = null;
		this.#seek.step = PREVIEW_STEP_S;
		this.#seek.max = this.#video.duration;
		this.#player.setRate(Number(this.#rate.value));
		this.#render();
	}

	close() {
		this.#timeline = null;
	}

	setTimeline(timeline) {
		this.#timeline = timeline;
		this.#seek.step = 1;
		this.#seek.max = timeline.lastFrame;
		this.#player.setTimeline(timeline);
	}

	togglePlay() {
		this.#player.togglePlay().catch(this.#onError);
	}

	#seekToSlider() {
		const value = Number(this.#seek.value);
		if (this.#timeline) {
			this.#player.goToFrame(value);
		} else {
			this.#player.goToTime(value);
		}
	}

	#handleKey(event) {
		const hasModifier =
			event.ctrlKey || event.altKey || event.metaKey || event.shiftKey;
		if (
			!this.#isKeyboardActive() ||
			!this.#video.src ||
			hasModifier ||
			event.defaultPrevented
		) {
			return;
		}
		const isSlider = event.target === this.#seek;
		if (event.key === " ") {
			if (!event.target.closest(KEY_CONTROLS) || isSlider) {
				event.preventDefault();
				if (!event.repeat) {
					this.togglePlay();
				}
			}
			return;
		}
		const offset = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
		if (offset && this.#timeline && !event.target.closest(ARROW_CONTROLS)) {
			event.preventDefault();
			this.#player.step(offset);
		}
	}

	#render() {
		const state = this.#player.state;
		this.#toggle.dataset.state = state.isPlaying ? "playing" : "paused";
		this.#toggle.setAttribute("aria-label", state.isPlaying ? "暫停" : "播放");
		this.#stepBack.disabled = !state.canStepBack;
		this.#stepForward.disabled = !state.canStepForward;
		const { frame, time } = this.#describePosition(state);
		this.#position.replaceChildren(create("strong", {}, frame), time);
		this.#seek.value = this.#timeline ? (state.frame ?? 0) : state.timeS;
		this.#seek.setAttribute("aria-valuetext", `${frame}${time}`);
		const check = this.#describeCheck(state);
		if (this.#check.textContent !== check) {
			this.#check.textContent = check;
		}
	}

	#describePosition({ frame, timeS }) {
		if (!this.#timeline) {
			const durationS = this.#video.duration || 0;
			return { frame: "", time: describeTime(timeS, durationS) };
		}
		return {
			frame: `第 ${frame} 幀`,
			time: `／末幀 ${this.#timeline.lastFrame}　${describeTime(timeS, this.#timeline.durationS)}`,
		};
	}

	#describeCheck({ isPlaying, isReplaying, check }) {
		if (!this.#timeline) {
			return "分析完成後可逐幀檢視。";
		}
		if (isPlaying) {
			return isReplaying ? `重播事件前後 ${REPLAY_MARGIN_S} 秒中` : "播放中";
		}
		return FRAME_CHECK_TEXT[check];
	}
}
