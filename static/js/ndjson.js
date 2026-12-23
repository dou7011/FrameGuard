import {
	ClientError,
	ClientErrorCode,
	EventType,
	ensureValid,
	OutcomeType,
} from "./outcomes.js";
import {
	isObject,
	validateError,
	validateProgress,
	validateResult,
} from "./validation.js";

export function parseJson(text) {
	try {
		return JSON.parse(text);
	} catch (cause) {
		throw new ClientError(ClientErrorCode.INVALID_RESPONSE, { cause });
	}
}

async function* readLines(response) {
	const reader = response.body.getReader();
	const decoder = new TextDecoder("utf-8", { fatal: true });
	let pending = "";
	try {
		while (true) {
			const { done, value } = await reader.read().catch((cause) => {
				throw new ClientError(ClientErrorCode.NETWORK_ERROR, { cause });
			});
			if (done) {
				break;
			}
			try {
				pending += decoder.decode(value, { stream: true });
			} catch (cause) {
				throw new ClientError(ClientErrorCode.INVALID_RESPONSE, { cause });
			}
			const lines = pending.split("\n");
			pending = lines.pop();
			for (const text of lines) {
				yield { text, isComplete: true };
			}
		}
		if (pending) {
			yield { text: pending, isComplete: false };
		}
	} finally {
		await reader.cancel().catch(() => {});
	}
}

export async function readTerminalEvent(response, onProgress) {
	let terminal = null;
	for await (const { text, isComplete } of readLines(response)) {
		ensureValid(terminal === null);
		if (!isComplete) {
			break;
		}
		const event = parseJson(text);
		ensureValid(isObject(event));
		switch (event.type) {
			case EventType.PROGRESS:
				validateProgress(event);
				onProgress(event);
				break;
			case EventType.HEARTBEAT:
				break;
			case EventType.RESULT:
				validateResult(event);
				terminal = event;
				break;
			case EventType.CANCELLED:
				terminal = { type: OutcomeType.CANCELLED };
				break;
			case EventType.ERROR:
				terminal = validateError(event);
				break;
			default:
				throw new ClientError(ClientErrorCode.INVALID_RESPONSE);
		}
	}
	if (terminal === null) {
		throw new ClientError(ClientErrorCode.STREAM_INCOMPLETE);
	}
	return terminal;
}
