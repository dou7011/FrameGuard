import { create } from "./dom.js";
import { FrameCheck, FramePlayer, LoadOutcome } from "./player.js";

export class FrameCapturer {
	#video = create("video", {
		className: "capture-source",
		muted: true,
		preload: "auto",
		tabIndex: -1,
		"aria-hidden": "true",
	});
	#player = new FramePlayer(this.#video);
	#ready;
	#turn = 0;

	constructor(url, timeline) {
		document.body.append(this.#video);
		this.#ready = this.#player.load(url).then((outcome) => {
			const isPlayable = outcome === LoadOutcome.PLAYABLE;
			if (isPlayable) {
				this.#player.setTimeline(timeline);
			}
			return isPlayable;
		});
	}

	async capture(frames, onCaptured) {
		this.#turn += 1;
		const turn = this.#turn;
		const isPlayable = await this.#ready;
		for (const frame of frames) {
			if (turn !== this.#turn) {
				return;
			}
			if (!isPlayable) {
				onCaptured(frame, null);
				continue;
			}
			this.#player.goToFrame(frame);
			const check = await this.#waitForFrame();
			if (turn === this.#turn) {
				onCaptured(frame, { canvas: this.#draw(), check });
			}
		}
	}

	close() {
		this.#turn += 1;
		this.#player.unload();
		this.#video.remove();
	}

	#waitForFrame() {
		return new Promise((resolve) => {
			const settled = new AbortController();
			this.#player.addEventListener(
				"change",
				() => {
					const { check } = this.#player.state;
					if (check !== FrameCheck.PENDING) {
						settled.abort();
						resolve(check);
					}
				},
				{ signal: settled.signal },
			);
		});
	}

	#draw() {
		const { videoWidth, videoHeight } = this.#video;
		const canvas = document.createElement("canvas");
		canvas.width = videoWidth;
		canvas.height = videoHeight;
		canvas.getContext("2d").drawImage(this.#video, 0, 0);
		return canvas;
	}
}
