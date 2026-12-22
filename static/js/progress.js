import { byId, fillFacts } from "./dom.js";
import { describeDevice, progressRatio, STAGE_TEXT } from "./labels.js";
import { SessionStage } from "./session.js";

const TICK_MS = 1000;

export class ProgressView {
	#stage = byId("stage");
	#upload = byId("upload-progress");
	#analysis = byId("analysis-progress");
	#facts = byId("progress-facts");
	#cancel = byId("cancel");
	#timer = null;
	#startedAt = 0;
	#latest = {};

	start() {
		this.#latest = {};
		this.#startedAt = performance.now();
		this.#timer = setInterval(() => this.#renderFacts(), TICK_MS);
		this.#cancel.disabled = false;
		this.#upload.value = 0;
		this.#analysis.value = 0;
		this.#renderFacts();
	}

	stop() {
		clearInterval(this.#timer);
		this.#timer = null;
	}

	update(progress) {
		this.#latest = { ...this.#latest, ...progress };
		const { stage } = progress;
		if (this.#stage.textContent !== STAGE_TEXT[stage]) {
			this.#stage.textContent = STAGE_TEXT[stage];
		}
		this.#renderFacts();
		switch (stage) {
			case SessionStage.RESERVING:
				break;
			case SessionStage.CANCELLING:
				this.#cancel.disabled = true;
				break;
			case SessionStage.UPLOADING:
				this.#upload.removeAttribute("value");
				break;
			default:
				this.#upload.value = 1;
				this.#renderAnalysis(progress);
		}
	}

	#renderAnalysis({ completed_pairs, total_pairs }) {
		const ratio = progressRatio(completed_pairs, total_pairs);
		if (completed_pairs === 0 || ratio === null) {
			this.#analysis.removeAttribute("value");
		} else {
			this.#analysis.value = ratio;
		}
	}

	#renderFacts() {
		const { completed_pairs, total_pairs, device } = this.#latest;
		const elapsedS = Math.floor((performance.now() - this.#startedAt) / 1000);
		fillFacts(this.#facts, [
			["已完成影格組", `${completed_pairs ?? 0}／${total_pairs ?? "讀取中"}`],
			["經過時間", `${elapsedS} 秒`],
			["RAFT 裝置", device ? describeDevice(device) : "讀取中"],
		]);
	}
}
