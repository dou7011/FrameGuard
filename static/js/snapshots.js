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
	#capturing = new AbortController();

	constructor(url, timeline, originS) {
		document.body.append(this.#video);
		this.#ready = this.#player.load(url, originS).then((outcome) => {
			const isPlayable = outcome === LoadOutcome.PLAYABLE;
			if (isPlayable) {
				this.#player.setTimeline(timeline);
			}
			return isPlayable;
		});
	}

	async capture(frame, onCaptured) {
		this.stop();
		const capturing = new AbortController();
		this.#capturing = capturing;
		const isPlayable = await this.#ready;
		if (capturing.signal.aborted) {
			return;
		}
		if (!isPlayable) {
			onCaptured(null);
			return;
		}
		const reporting = this.#reportChecks(capturing, onCaptured);
		this.#player.goToFrame(frame);
		await reporting;
	}

	stop() {
		this.#capturing.abort();
	}

	close() {
		this.stop();
		this.#player.unload();
		this.#video.remove();
	}

	#reportChecks(capturing, onCaptured) {
		const { signal } = capturing;
		return new Promise((resolve, reject) => {
			let reported = FrameCheck.PENDING;
			signal.addEventListener("abort", () => resolve());
			const report = () => {
				const { check } = this.#player.state;
				if (check === FrameCheck.PENDING || check === reported) {
					return;
				}
				const isLate = reported !== FrameCheck.PENDING;
				reported = check;
				const isFinal = this.#player.hasFailed || check === FrameCheck.EXACT;
				try {
					onCaptured(
						this.#player.hasFailed ? null : { canvas: this.#draw(), check },
					);
					resolve();
				} catch (error) {
					if (isLate) {
						console.error(error);
					}
					reject(error);
				}
				if (isFinal) {
					capturing.abort();
				}
			};
			this.#player.addEventListener("change", report, { signal });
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
