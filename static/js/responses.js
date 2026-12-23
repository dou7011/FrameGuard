import { parseJson, readTerminalEvent } from "./ndjson.js";
import {
	ClientError,
	ClientErrorCode,
	ensureValid,
	OutcomeType,
} from "./outcomes.js";
import { isObject, validateError, validateJob } from "./validation.js";

async function readBody(response) {
	const text = await response.text().catch((cause) => {
		throw new ClientError(ClientErrorCode.NETWORK_ERROR, { cause });
	});
	const body = parseJson(text);
	ensureValid(isObject(body));
	return body;
}

async function interpret(response, readSuccess) {
	try {
		if (response.ok) {
			return await readSuccess();
		}
		return validateError(await readBody(response));
	} catch (error) {
		if (error instanceof ClientError) {
			return error.toOutcome();
		}
		throw error;
	}
}

export function readReservation(response) {
	return interpret(response, async () => {
		ensureValid(response.status === 201);
		const job = await readBody(response);
		validateJob(job);
		return { type: OutcomeType.RESERVED, job };
	});
}

export function readAnalysis(response, onProgress = () => {}) {
	return interpret(response, () => {
		ensureValid(response.status === 200 && response.body !== null);
		return readTerminalEvent(response, onProgress);
	});
}

export function readCancellation(response) {
	return interpret(response, () => {
		ensureValid(response.status === 202 || response.status === 204);
		const isCleaned = response.status === 204;
		return { type: isCleaned ? OutcomeType.CLEANED : OutcomeType.CLEANING };
	});
}
