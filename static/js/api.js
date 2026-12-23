import { ClientError, ClientErrorCode, OutcomeType } from "./outcomes.js";
import {
	readAnalysis,
	readCancellation,
	readReservation,
} from "./responses.js";

const RESPONSE_LIMIT_MS = 5000;

async function send(url, options, read) {
	let response;
	try {
		response = await fetch(url, options);
	} catch (cause) {
		return new ClientError(ClientErrorCode.NETWORK_ERROR, {
			cause,
		}).toOutcome();
	}
	return read(response);
}

export function reserveJob() {
	return send(
		"/api/jobs",
		{ method: "POST", signal: AbortSignal.timeout(RESPONSE_LIMIT_MS) },
		readReservation,
	);
}

export async function analyzeVideo(jobId, file, { onProgress, signal } = {}) {
	const outcome = await send(
		`/api/jobs/${encodeURIComponent(jobId)}/analyze`,
		{
			method: "POST",
			headers: { "Content-Type": "application/octet-stream" },
			body: file,
			signal,
		},
		(response) => readAnalysis(response, onProgress),
	);
	const isAborted =
		outcome.code === ClientErrorCode.NETWORK_ERROR && signal?.aborted;
	return isAborted ? { type: OutcomeType.CANCELLED } : outcome;
}

export function cancelJob(jobId, { isLeaving = false } = {}) {
	return send(
		`/api/jobs/${encodeURIComponent(jobId)}`,
		{
			method: "DELETE",
			keepalive: isLeaving,
			signal: AbortSignal.timeout(RESPONSE_LIMIT_MS),
		},
		readCancellation,
	);
}
