export const ClientErrorCode = Object.freeze({
	STREAM_INCOMPLETE: "STREAM_INCOMPLETE",
	INVALID_RESPONSE: "INVALID_RESPONSE",
	NETWORK_ERROR: "NETWORK_ERROR",
});

const MESSAGES = Object.freeze({
	STREAM_INCOMPLETE: "分析中途停止，沒有收到完整結果，請重新開始分析。",
	INVALID_RESPONSE: "收到的分析資料格式不正確，請重新整理頁面後再試。",
	NETWORK_ERROR: "無法連線到 FrameGuard，請確認程式仍在執行後再試。",
});

export const EventType = Object.freeze({
	PROGRESS: "progress",
	HEARTBEAT: "heartbeat",
	RESULT: "result",
	CANCELLED: "cancelled",
	ERROR: "error",
});

export const OutcomeType = Object.freeze({
	RESERVED: "reserved",
	RESULT: EventType.RESULT,
	CANCELLED: EventType.CANCELLED,
	CLEANING: "cleaning",
	CLEANED: "cleaned",
	ERROR: EventType.ERROR,
});

export class ClientError extends Error {
	constructor(code, options) {
		super(MESSAGES[code], options);
		this.code = code;
	}

	toOutcome() {
		const { code, message } = this;
		return { type: OutcomeType.ERROR, code, message, cause: this };
	}
}

export function ensureValid(isValid) {
	if (!isValid) {
		throw new ClientError(ClientErrorCode.INVALID_RESPONSE);
	}
}
