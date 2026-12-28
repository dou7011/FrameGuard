import { Stage } from "./contract.js";
import { ClientErrorCode, OutcomeType } from "./outcomes.js";

export const CANCEL_CHECK_LIMIT = 20;
export const UPLOAD_LIMIT_S = 45;
export const FILE_CHECK_LIMIT_S = 5;
const CANCEL_CHECK_INTERVAL_S = 1;
const CONNECTION_FAILURE_LIMIT = 3;
const JOB_NOT_FOUND = "JOB_NOT_FOUND";

export const SessionStage = Object.freeze({
	RESERVING: "reserving",
	UPLOADING: "uploading",
	CANCELLING: "cancelling",
});

export const SessionOutcome = Object.freeze({
	RESULT: OutcomeType.RESULT,
	CANCELLED: OutcomeType.CANCELLED,
	ERROR: OutcomeType.ERROR,
	UNCONFIRMED: "unconfirmed",
	INTERRUPTED: "interrupted",
	STALLED: "stalled",
	FILE_UNREADABLE: "file_unreadable",
});

function waitSeconds(seconds) {
	return new Promise((resolve) => setTimeout(resolve, seconds * 1000));
}

function isClientFailure({ code }) {
	return Object.hasOwn(ClientErrorCode, code);
}

function isServerFailure(answer) {
	return (
		answer.type === OutcomeType.ERROR &&
		answer.code !== JOB_NOT_FOUND &&
		!isClientFailure(answer)
	);
}

async function findReadFailure(file) {
	try {
		await file.slice(0, 1).arrayBuffer();
		return null;
	} catch (error) {
		return error;
	}
}

function makeUnconfirmed(cause) {
	return { type: SessionOutcome.UNCONFIRMED, ...(cause && { cause }) };
}

export class AnalysisSession {
	#api;
	#onUpdate;
	#wait;
	#transfer = new AbortController();
	#jobId = null;
	#isUploading = false;
	#uploadTimer;
	#isStalled = false;
	#isCancelling = false;
	#confirmation = null;

	constructor({ api, onUpdate, wait = waitSeconds }) {
		this.#api = api;
		this.#onUpdate = onUpdate;
		this.#wait = wait;
	}

	async run(file) {
		this.#onUpdate({ stage: SessionStage.RESERVING });
		const reservation = await this.#api.reserveJob();
		if (reservation.type !== OutcomeType.RESERVED) {
			if (!this.#isCancelling) {
				return reservation;
			}
			return isClientFailure(reservation)
				? makeUnconfirmed(reservation.cause)
				: { type: SessionOutcome.CANCELLED };
		}
		const { job_id: jobId, device } = reservation.job;
		this.#jobId = jobId;
		if (this.#isCancelling) {
			return this.#confirmCleanup();
		}

		this.#isUploading = true;
		this.#onUpdate({ stage: SessionStage.UPLOADING, device });
		this.#uploadTimer = setTimeout(
			() => this.#stopStalledUpload(),
			UPLOAD_LIMIT_S * 1000,
		);
		const outcome = await this.#api.analyzeVideo(jobId, file, {
			signal: this.#transfer.signal,
			onProgress: (progress) => this.#reportProgress(progress),
		});
		const isUploadInterrupted = this.#isUploading;
		this.#finishUpload();
		if (this.#confirmation) {
			return this.#confirmation;
		}
		if (this.#isCancelling) {
			return outcome;
		}
		if (outcome.type === OutcomeType.CANCELLED) {
			return this.#withCleanup({
				type: this.#isStalled
					? SessionOutcome.STALLED
					: SessionOutcome.INTERRUPTED,
			});
		}
		if (!isClientFailure(outcome)) {
			return outcome;
		}
		const cause =
			isUploadInterrupted && outcome.code === ClientErrorCode.NETWORK_ERROR
				? await this.#checkFile(file)
				: null;
		if (this.#confirmation) {
			return this.#confirmation;
		}
		return this.#withCleanup(
			cause ? { type: SessionOutcome.FILE_UNREADABLE, cause } : outcome,
		);
	}

	cancel() {
		if (this.#isCancelling) {
			return;
		}
		this.#isCancelling = true;
		this.#onUpdate({ stage: SessionStage.CANCELLING });
		if (this.#jobId === null) {
			return;
		}
		if (this.#isUploading) {
			this.#transfer.abort();
		}
		this.#confirmation ??= this.#confirmCleanup();
	}

	abandon() {
		this.#isCancelling = true;
		this.#finishUpload();
		if (this.#jobId !== null) {
			this.#api
				.cancelJob(this.#jobId, { isLeaving: true })
				.catch((error) => console.error(error));
		}
	}

	async #checkFile(file) {
		let timer;
		const givenUp = new Promise((resolve) => {
			const giveUp = () => resolve(null);
			timer = setTimeout(giveUp, FILE_CHECK_LIMIT_S * 1000);
			this.#transfer.signal.addEventListener("abort", giveUp);
		});
		try {
			return await Promise.race([findReadFailure(file), givenUp]);
		} finally {
			clearTimeout(timer);
		}
	}

	#stopStalledUpload() {
		this.#isStalled = true;
		this.#transfer.abort();
	}

	#finishUpload() {
		this.#isUploading = false;
		clearTimeout(this.#uploadTimer);
	}

	#reportProgress(progress) {
		this.#finishUpload();
		if (!this.#isCancelling) {
			this.#onUpdate(progress);
		}
	}

	async #withCleanup(outcome) {
		this.#onUpdate({ stage: Stage.CLEANING });
		this.#confirmation = this.#confirmCleanup();
		const { type, cause } = await this.#confirmation;
		return {
			...(cause && { cause }),
			...outcome,
			isCleanupConfirmed: type === SessionOutcome.CANCELLED,
		};
	}

	async #confirmCleanup() {
		let connectionFailures = 0;
		let cause;
		try {
			for (let count = 1; count <= CANCEL_CHECK_LIMIT; count += 1) {
				const answer = await this.#api.cancelJob(this.#jobId);
				if (answer.type === OutcomeType.CLEANED) {
					return { type: SessionOutcome.CANCELLED };
				}
				const isDisconnected = answer.code === ClientErrorCode.NETWORK_ERROR;
				connectionFailures = isDisconnected ? connectionFailures + 1 : 0;
				cause = answer.cause;
				if (isServerFailure(answer)) {
					return answer;
				}
				if (
					connectionFailures === CONNECTION_FAILURE_LIMIT ||
					(answer.type === OutcomeType.ERROR && !isDisconnected)
				) {
					break;
				}
				if (count < CANCEL_CHECK_LIMIT) {
					await this.#wait(CANCEL_CHECK_INTERVAL_S);
				}
			}
			return makeUnconfirmed(cause);
		} finally {
			this.#transfer.abort();
		}
	}
}
