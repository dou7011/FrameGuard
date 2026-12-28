const FRAME_REPORT_LIMIT_MS = 500;
const FIRST_FRAME_LIMIT_MS = 3000;

export const FrameCheck = Object.freeze({
	PENDING: "pending",
	EXACT: "exact",
	INEXACT: "inexact",
});

export const LoadOutcome = Object.freeze({
	PLAYABLE: "playable",
	UNPLAYABLE: "unplayable",
	SUPERSEDED: "superseded",
});

export class FramePlayer extends EventTarget {
	#video;
	#loading = null;
	#isLoaded = false;
	#hasFailed = false;
	#timeline = null;
	#originS = null;
	#isAtStart = false;
	#shownFrame = null;
	#targetFrame = null;
	#replayEndFrame = null;
	#check = FrameCheck.PENDING;
	#checkTimer = null;
	#frameRequest = null;

	constructor(video) {
		super();
		this.#video = video;
		video.addEventListener("play", () => this.#notify());
		video.addEventListener("pause", () => this.#settle());
		video.addEventListener("seeked", () => this.#verify());
		video.addEventListener("error", () => this.#fail());
		video.addEventListener("timeupdate", () => {
			this.#stopAtReplayEnd();
			this.#notify();
		});
	}

	get originS() {
		return this.#originS;
	}

	get hasFailed() {
		return this.#hasFailed;
	}

	get #playbackFrame() {
		return this.#timeline.frameAt(
			this.#video.currentTime - (this.#originS ?? 0),
		);
	}

	get #currentFrame() {
		if (this.#timeline === null) {
			return null;
		}
		return this.#targetFrame ?? this.#recentFrame ?? this.#playbackFrame;
	}

	get #recentFrame() {
		if (this.#shownFrame === null) {
			return null;
		}
		const shownS =
			(this.#originS ?? 0) + this.#timeline.startOf(this.#shownFrame);
		const elapsedS = Math.abs(this.#video.currentTime - shownS);
		return elapsedS * 1000 > FRAME_REPORT_LIMIT_MS ? null : this.#shownFrame;
	}

	get state() {
		const frame = this.#currentFrame;
		const hasFrame = frame !== null;
		return {
			frame,
			timeS: hasFrame ? this.#timeline.startOf(frame) : this.#video.currentTime,
			isPlaying: !this.#video.paused,
			isReplaying: this.#replayEndFrame !== null,
			canStepBack: hasFrame && frame > 0,
			canStepForward: hasFrame && frame < this.#timeline.lastFrame,
			check: this.#check,
		};
	}

	load(url, originS = null) {
		this.unload();
		this.#originS = originS;
		const loading = new AbortController();
		const { signal } = loading;
		this.#loading = loading;
		this.#isAtStart = true;
		return new Promise((resolve) => {
			const options = { once: true, signal };
			signal.addEventListener("abort", () => resolve(LoadOutcome.SUPERSEDED));
			this.#video.addEventListener(
				"loadeddata",
				() => {
					if (this.#video.videoWidth === 0) {
						resolve(LoadOutcome.UNPLAYABLE);
						return;
					}
					this.#isLoaded = true;
					this.#waitForFirstFrame(signal).then(() =>
						resolve(LoadOutcome.PLAYABLE),
					);
				},
				options,
			);
			this.#video.addEventListener(
				"error",
				() => resolve(LoadOutcome.UNPLAYABLE),
				options,
			);
			this.#video.src = url;
			this.#watchFrames(signal);
		});
	}

	unload() {
		this.#loading?.abort();
		this.#loading = null;
		this.#isLoaded = false;
		this.#hasFailed = false;
		if (this.#frameRequest !== null) {
			this.#video.cancelVideoFrameCallback(this.#frameRequest);
			this.#frameRequest = null;
		}
		this.#clearCheckTimer();
		this.#timeline = null;
		this.#originS = null;
		this.#shownFrame = null;
		this.#targetFrame = null;
		this.#replayEndFrame = null;
		this.#check = FrameCheck.PENDING;
		this.#video.pause();
		this.#video.removeAttribute("src");
		this.#video.load();
	}

	setTimeline(timeline) {
		this.#timeline = timeline;
		this.goToFrame(this.#playbackFrame);
	}

	setRate(rate) {
		this.#video.defaultPlaybackRate = rate;
		this.#video.playbackRate = rate;
	}

	goToTime(timeS) {
		this.#isAtStart = false;
		this.#video.currentTime = timeS;
		this.#notify();
	}

	goToFrame(frame) {
		this.#replayEndFrame = null;
		this.#seekToFrame(frame);
	}

	#seekToFrame(frame) {
		this.#isAtStart = false;
		if (!this.#video.seeking && this.#playbackFrame !== this.#shownFrame) {
			this.#shownFrame = null;
		}
		this.#targetFrame = this.#timeline.clampFrame(frame);
		this.#check = this.#hasFailed ? FrameCheck.INEXACT : FrameCheck.PENDING;
		this.#clearCheckTimer();
		this.#video.pause();
		this.#video.currentTime =
			(this.#originS ?? 0) + this.#timeline.seekTime(this.#targetFrame);
		this.#notify();
	}

	step(offset) {
		const { frame } = this.state;
		if (frame !== null) {
			this.goToFrame(frame + offset);
		}
	}

	replay(event) {
		const { startFrame, endFrame } = this.#timeline.replayRange(event);
		this.goToFrame(startFrame);
		this.#replayEndFrame = endFrame;
		return this.#play();
	}

	togglePlay() {
		if (!this.#video.paused) {
			this.#video.pause();
			return Promise.resolve();
		}
		if (this.#timeline && this.#targetFrame === this.#timeline.lastFrame) {
			this.goToFrame(0);
		}
		return this.#play();
	}

	async #play() {
		this.#isAtStart = false;
		this.#targetFrame = null;
		this.#clearCheckTimer();
		try {
			await this.#video.play();
		} catch (error) {
			if (error.name !== "AbortError") {
				throw error;
			}
		}
	}

	#watchFrames(signal) {
		if (!this.#video.requestVideoFrameCallback) {
			return;
		}
		this.#frameRequest = this.#video.requestVideoFrameCallback(
			(_, { mediaTime }) => {
				if (signal.aborted) {
					return;
				}
				this.#watchFrames(signal);
				this.#recordFrame(mediaTime);
			},
		);
	}

	#waitForFirstFrame(signal) {
		if (!this.#video.requestVideoFrameCallback || this.#originS !== null) {
			return Promise.resolve();
		}
		return new Promise((resolve) => {
			const timer = setTimeout(resolve, FIRST_FRAME_LIMIT_MS);
			const finish = () => {
				clearTimeout(timer);
				resolve();
			};
			this.addEventListener("calibrated", finish, { once: true, signal });
			signal.addEventListener("abort", finish);
		});
	}

	#recordFrame(mediaTime) {
		if (this.#originS === null && this.#isAtStart) {
			this.#originS = mediaTime;
			this.dispatchEvent(new Event("calibrated"));
		}
		if (!this.#timeline || this.#originS === null || this.#isStarting) {
			return;
		}
		this.#shownFrame = this.#timeline.nearestFrame(mediaTime - this.#originS);
		this.#verify();
		this.#stopAtReplayEnd();
		this.#notify();
	}

	get #isStarting() {
		return this.#targetFrame === null && this.#video.seeking;
	}

	#verify() {
		if (this.#targetFrame === null || this.#video.seeking) {
			return;
		}
		if (this.#shownFrame === this.#targetFrame) {
			this.#clearCheckTimer();
			this.#check = FrameCheck.EXACT;
			this.#notify();
			return;
		}
		this.#checkTimer ??= setTimeout(() => {
			this.#check = FrameCheck.INEXACT;
			this.#notify();
		}, FRAME_REPORT_LIMIT_MS);
	}

	#fail() {
		if (!this.#isLoaded) {
			return;
		}
		this.#hasFailed = true;
		this.#clearCheckTimer();
		this.#replayEndFrame = null;
		this.#check = FrameCheck.INEXACT;
		this.#notify();
		this.dispatchEvent(new Event("failed"));
	}

	#stopAtReplayEnd() {
		if (this.#replayEndFrame === null || this.#video.seeking) {
			return;
		}
		if (this.#playbackFrame >= this.#replayEndFrame) {
			this.goToFrame(this.#replayEndFrame);
		}
	}

	#settle() {
		if (!this.#video.paused) {
			return;
		}
		if (this.#video.ended) {
			this.#replayEndFrame = null;
		}
		if (this.#timeline && this.#targetFrame === null) {
			this.#seekToFrame(this.#playbackFrame);
		}
		this.#notify();
	}

	#clearCheckTimer() {
		clearTimeout(this.#checkTimer);
		this.#checkTimer = null;
	}

	#notify() {
		this.dispatchEvent(new Event("change"));
	}
}
