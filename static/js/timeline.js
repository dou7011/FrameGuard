const BOUNDARY_TOLERANCE_S = 1e-4;
export const REPLAY_MARGIN_S = 3;

export class Timeline {
	#ptsS;
	#durationS;

	constructor(ptsS, durationS) {
		this.#ptsS = ptsS;
		this.#durationS = durationS;
	}

	get lastFrame() {
		return this.#ptsS.length - 1;
	}

	get durationS() {
		return this.#durationS;
	}

	startOf(frame) {
		return this.#ptsS[frame];
	}

	clampFrame(frame) {
		return Math.min(Math.max(frame, 0), this.lastFrame);
	}

	frameAt(timeS) {
		let low = 0;
		let high = this.lastFrame;
		while (low < high) {
			const middle = Math.ceil((low + high) / 2);
			if (this.#ptsS[middle] <= timeS + BOUNDARY_TOLERANCE_S) {
				low = middle;
			} else {
				high = middle - 1;
			}
		}
		return low;
	}

	nearestFrame(timeS) {
		const frame = this.frameAt(timeS);
		const next = this.clampFrame(frame + 1);
		const isNextCloser =
			Math.abs(this.#ptsS[next] - timeS) < Math.abs(this.#ptsS[frame] - timeS);
		return isNextCloser ? next : frame;
	}

	seekTime(frame) {
		const endS =
			frame < this.lastFrame ? this.#ptsS[frame + 1] : this.#durationS;
		return (this.#ptsS[frame] + endS) / 2;
	}

	replayRange({ start_s: startS, end_s: endS }) {
		return {
			startFrame: this.frameAt(startS - REPLAY_MARGIN_S),
			endFrame: this.frameAt(endS + REPLAY_MARGIN_S),
		};
	}
}
