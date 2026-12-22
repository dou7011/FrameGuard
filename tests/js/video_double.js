import { ElementDouble } from "./dom_double.js";

export class VideoDouble extends ElementDouble {
	constructor({ durationS = 10, originS = 0, rate = 30 } = {}) {
		super("video");
		this.duration = durationS;
		this.originS = originS;
		this.rate = rate;
		this.videoWidth = 1920;
		this.videoHeight = 1080;
		this.paused = true;
		this.seeking = false;
		this.playbackRate = 1;
		this.defaultPlaybackRate = 1;
		this.src = "";
		this.seeks = [];
		this.position = 0;
		this.callbacks = new Map();
		this.nextHandle = 1;
	}

	get currentTime() {
		return this.position;
	}

	set currentTime(value) {
		this.position = value;
		this.seeking = true;
		this.seeks.push(value);
	}

	requestVideoFrameCallback(callback) {
		this.callbacks.set(this.nextHandle, callback);
		this.nextHandle += 1;
		return this.nextHandle - 1;
	}

	cancelVideoFrameCallback(handle) {
		this.callbacks.delete(handle);
	}

	removeAttribute(name) {
		super.removeAttribute(name);
		if (name === "src") {
			this.src = "";
		}
	}

	load() {
		this.paused = true;
		this.seeking = false;
		this.position = 0;
	}

	async play() {
		this.paused = false;
		this.dispatchEvent(new Event("play"));
	}

	pause() {
		if (!this.paused) {
			this.paused = true;
			this.dispatchEvent(new Event("pause"));
		}
	}

	present(frame) {
		const callbacks = [...this.callbacks.values()];
		this.callbacks.clear();
		const mediaTime =
			Math.floor((this.originS + frame / this.rate) * 1e6) / 1e6;
		for (const callback of callbacks) {
			callback(0, { mediaTime });
		}
	}

	finishLoading() {
		this.position = this.originS;
		this.dispatchEvent(new Event("loadeddata"));
		this.present(0);
	}

	finishSeek(
		frame = Math.floor((this.position - this.originS) * this.rate + 1e-6),
	) {
		this.seeking = false;
		this.dispatchEvent(new Event("seeked"));
		if (frame !== null) {
			this.present(frame);
		}
	}

	playTo(frame) {
		this.position = this.originS + (frame + 0.5) / this.rate;
		this.present(frame);
	}
}
