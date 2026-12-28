import assert from "node:assert/strict";
import test from "node:test";

import {
	AnalysisSession,
	CANCEL_CHECK_LIMIT,
	FILE_CHECK_LIMIT_S,
	SessionOutcome,
	SessionStage,
	UPLOAD_LIMIT_S,
} from "../../static/js/session.js";
import { settle } from "./dom_double.js";
import { makeUnreadableFile } from "./file_double.js";

const FILE = new Blob(["video"]);
const RESERVED = {
	type: "reserved",
	job: { job_id: "job-1", device: "cpu", limits: {} },
};
const PROGRESS = {
	type: "progress",
	stage: "analysis",
	completed_pairs: 1,
	total_pairs: 16,
	elapsed_s: 1,
	device: "cpu",
};
const RESULT = { type: "result", data: {} };
const BUSY = { type: "error", code: "JOB_BUSY", message: "忙碌" };

function deferred() {
	return Promise.withResolvers();
}

function makeApi({ reserve = RESERVED, analyze, cancel = ["cleaned"] } = {}) {
	const calls = [];
	const answers = [...cancel];
	return {
		calls,
		count: (name) => calls.filter(([called]) => called === name).length,
		async reserveJob() {
			calls.push(["reserve"]);
			return reserve;
		},
		async analyzeVideo(jobId, file, options) {
			calls.push(["analyze", jobId, file]);
			return analyze ? analyze(options) : RESULT;
		},
		async cancelJob(jobId, options) {
			calls.push(["cancel", jobId, options]);
			const answer = answers.length > 1 ? answers.shift() : answers[0];
			return typeof answer === "string" ? { type: answer } : answer;
		},
	};
}

function makeSession(api) {
	const updates = [];
	const waits = [];
	const session = new AnalysisSession({
		api,
		onUpdate: (update) => updates.push(update),
		wait: async (seconds) => waits.push(seconds),
	});
	return { session, updates, waits };
}

function untilAborted({ signal }) {
	return new Promise((resolve) => {
		signal.addEventListener("abort", () => resolve({ type: "cancelled" }));
	});
}

test("分析成功時依序回報保留、上傳與進度並傳回結果", async () => {
	const api = makeApi({
		analyze: ({ onProgress }) => {
			onProgress(PROGRESS);
			return RESULT;
		},
	});
	const { session, updates } = makeSession(api);

	assert.deepEqual(await session.run(FILE), RESULT);

	assert.deepEqual(updates, [
		{ stage: SessionStage.RESERVING },
		{ stage: SessionStage.UPLOADING, device: "cpu" },
		PROGRESS,
	]);
	assert.deepEqual(api.calls, [["reserve"], ["analyze", "job-1", FILE]]);
});

test("保留失敗時傳回原因且不上傳", async () => {
	const api = makeApi({ reserve: BUSY });
	const { session } = makeSession(api);

	assert.deepEqual(await session.run(FILE), BUSY);
	assert.equal(api.count("analyze"), 0);
});

test("上傳中取消時停止傳送並每秒重送直到清理完成", async () => {
	const api = makeApi({
		analyze: untilAborted,
		cancel: ["cleaning", "cleaning", "cleaned"],
	});
	const { session, updates, waits } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();

	assert.equal(updates.at(-1).stage, SessionStage.CANCELLING);
	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
	assert.equal(api.count("cancel"), 3);
	assert.deepEqual(waits, [1, 1]);
});

test("連按兩次取消只送出一輪清理確認", async () => {
	const api = makeApi({ analyze: untilAborted });
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();
	session.cancel();
	await running;

	assert.equal(api.count("cancel"), 1);
});

test("保留途中取消時清除剛保留的任務且不上傳", async () => {
	const reservation = deferred();
	const api = makeApi({ reserve: reservation.promise });
	const { session } = makeSession(api);
	const running = session.run(FILE);

	session.cancel();
	reservation.resolve(RESERVED);

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
	assert.equal(api.count("analyze"), 0);
	assert.equal(api.count("cancel"), 1);
});

for (const code of ["NETWORK_ERROR", "INVALID_RESPONSE"]) {
	test(`保留途中取消而保留結果為 ${code} 時回報無法確認`, async () => {
		const reservation = deferred();
		const { session } = makeSession(makeApi({ reserve: reservation.promise }));
		const running = session.run(FILE);

		session.cancel();
		reservation.resolve({ type: "error", code, message: "失敗" });

		assert.deepEqual(await running, { type: SessionOutcome.UNCONFIRMED });
	});
}

test("保留途中取消而伺服器拒絕保留時視為已取消", async () => {
	const reservation = deferred();
	const { session } = makeSession(makeApi({ reserve: reservation.promise }));
	const running = session.run(FILE);

	session.cancel();
	reservation.resolve(BUSY);

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
});

test("分析中取消時不中止串流並忽略之後的進度與結果", async () => {
	const stream = deferred();
	let options;
	const api = makeApi({
		analyze: (received) => {
			options = received;
			received.onProgress(PROGRESS);
			return stream.promise;
		},
		cancel: ["cleaning", "cleaned"],
	});
	const { session, updates } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();
	assert.equal(options.signal.aborted, false);
	options.onProgress(PROGRESS);
	stream.resolve(RESULT);

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
	assert.equal(updates.at(-1).stage, SessionStage.CANCELLING);
});

test("已確認清理但串流未結束時不會一直等待", async () => {
	const api = makeApi({
		analyze: (options) => {
			options.onProgress(PROGRESS);
			return untilAborted(options);
		},
	});
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
});

for (const [name, answer] of [
	["任務不存在", { type: "error", code: "JOB_NOT_FOUND", message: "找不到" }],
	["連線失敗", { type: "error", code: "NETWORK_ERROR", message: "無法連線" }],
]) {
	test(`取消時${name}則回報無法確認而非取消完成`, async () => {
		const api = makeApi({ analyze: untilAborted, cancel: [answer] });
		const { session } = makeSession(api);
		const running = session.run(FILE);
		await settle();

		session.cancel();

		assert.deepEqual(await running, { type: SessionOutcome.UNCONFIRMED });
	});
}

for (const isReserving of [true, false]) {
	test(`${isReserving ? "保留" : "上傳"}途中取消而連線失敗時保留原因`, async () => {
		const cause = new TypeError("Failed to fetch");
		const failure = {
			type: "error",
			code: "NETWORK_ERROR",
			message: "",
			cause,
		};
		const reservation = deferred();
		const { session } = makeSession(
			makeApi({
				reserve: reservation.promise,
				analyze: untilAborted,
				cancel: [failure],
			}),
		);
		const running = session.run(FILE);
		if (!isReserving) {
			reservation.resolve(RESERVED);
			await settle();
		}

		session.cancel();
		reservation.resolve(failure);

		assert.deepEqual(await running, {
			type: SessionOutcome.UNCONFIRMED,
			cause,
		});
	});
}

test("一直停在清理中時於上限後回報無法確認", async () => {
	const api = makeApi({ analyze: untilAborted, cancel: ["cleaning"] });
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();

	assert.deepEqual(await running, { type: SessionOutcome.UNCONFIRMED });
	assert.equal(api.count("cancel"), CANCEL_CHECK_LIMIT);
});

test("清理失敗時傳回伺服器的錯誤", async () => {
	const failure = {
		type: "error",
		code: "CLEANUP_FAILED",
		message: "無法刪除",
	};
	const api = makeApi({ analyze: untilAborted, cancel: [failure] });
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();

	assert.deepEqual(await running, failure);
});

for (const code of ["STREAM_INCOMPLETE", "INVALID_RESPONSE", "NETWORK_ERROR"]) {
	test(`前端判定 ${code} 時通知伺服器清理並保留原因`, async () => {
		const failure = { type: "error", code, message: "失敗" };
		const api = makeApi({ analyze: () => failure });
		const { session } = makeSession(api);

		assert.deepEqual(await session.run(FILE), {
			...failure,
			isCleanupConfirmed: true,
		});
		assert.equal(api.count("cancel"), 1);
	});
}

test("伺服器回報的失敗不需再要求清理", async () => {
	const failure = { type: "error", code: "VFR_UNSUPPORTED", message: "VFR" };
	const api = makeApi({ analyze: () => failure });
	const { session } = makeSession(api);

	assert.deepEqual(await session.run(FILE), failure);
	assert.equal(api.count("cancel"), 0);
});

test("離開頁面時以可在關閉後送達的請求取消任務", async () => {
	const stream = deferred();
	const api = makeApi({ analyze: () => stream.promise });
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.abandon();
	stream.resolve({ type: "cancelled" });
	await running;

	assert.equal(api.count("cancel"), 1);
	assert.deepEqual(api.calls.at(-1), ["cancel", "job-1", { isLeaving: true }]);
});

test("離開時的取消請求發生例外會留下紀錄", async (context) => {
	const logged = context.mock.method(console, "error", () => {});
	const failure = new RangeError("無法解析");
	const stream = deferred();
	const api = makeApi({ analyze: () => stream.promise });
	api.cancelJob = async () => {
		throw failure;
	};
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.abandon();
	stream.resolve({ type: "cancelled" });
	await running;

	assert.deepEqual(logged.mock.calls[0]?.arguments, [failure]);
});

test("清理期間短暫連線失敗時繼續重送", async () => {
	const failure = { type: "error", code: "NETWORK_ERROR", message: "無法連線" };
	const api = makeApi({
		analyze: untilAborted,
		cancel: [failure, "cleaning", failure, "cleaned"],
	});
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
	assert.equal(api.count("cancel"), 4);
});

test("取消時伺服器回報內部錯誤會保留原因", async () => {
	const failure = {
		type: "error",
		code: "INTERNAL_ERROR",
		message: "磁碟錯誤",
	};
	const api = makeApi({ analyze: untilAborted, cancel: [failure] });
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();

	assert.deepEqual(await running, failure);
});

test("使用者未取消而伺服器中止時回報中止並確認清理", async () => {
	const api = makeApi({
		analyze: () => ({ type: "cancelled" }),
		cancel: ["cleaning", "cleaned"],
	});
	const { session } = makeSession(api);

	assert.deepEqual(await session.run(FILE), {
		type: "interrupted",
		isCleanupConfirmed: true,
	});
	assert.equal(api.count("cancel"), 2);
});

test("分析失敗後無法確認清理時一併回報", async () => {
	const failure = { type: "error", code: "STREAM_INCOMPLETE", message: "中斷" };
	const missing = { type: "error", code: "JOB_NOT_FOUND", message: "找不到" };
	const api = makeApi({ analyze: () => failure, cancel: [missing] });
	const { session } = makeSession(api);

	assert.deepEqual(await session.run(FILE), {
		...failure,
		isCleanupConfirmed: false,
	});
});

test("上傳停住超過上限時停止傳送、確認清理並回報", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const api = makeApi({ analyze: untilAborted });
	const { session, updates } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	context.mock.timers.tick(UPLOAD_LIMIT_S * 1000 - 1);
	await settle();
	assert.equal(api.count("cancel"), 0);
	context.mock.timers.tick(1);

	assert.deepEqual(await running, {
		type: SessionOutcome.STALLED,
		isCleanupConfirmed: true,
	});
	assert.equal(updates.at(-1).stage, "cleaning");
	assert.equal(api.count("cancel"), 1);
});

test("收到進度後不再限制時間", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const stream = deferred();
	const api = makeApi({
		analyze: (options) => {
			options.onProgress(PROGRESS);
			return Promise.race([stream.promise, untilAborted(options)]);
		},
	});
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	context.mock.timers.tick(UPLOAD_LIMIT_S * 1000);
	stream.resolve(RESULT);

	assert.deepEqual(await running, RESULT);
	assert.equal(api.count("cancel"), 0);
});

test("上傳中離開頁面後不再計時", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	let transfer;
	const api = makeApi({
		analyze: ({ signal }) => {
			transfer = signal;
			return new Promise(() => {});
		},
	});
	const { session } = makeSession(api);
	session.run(FILE);
	await settle();

	session.abandon();
	context.mock.timers.tick(UPLOAD_LIMIT_S * 1000);

	assert.equal(transfer.aborted, false);
});

test("上傳中取消後即使超過上限仍回報已取消", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const cleanup = deferred();
	const api = makeApi({ analyze: untilAborted });
	const { cancelJob } = api;
	api.cancelJob = async (...parameters) => {
		await cleanup.promise;
		return cancelJob(...parameters);
	};
	const { session } = makeSession(api);
	const running = session.run(FILE);
	await settle();

	session.cancel();
	context.mock.timers.tick(UPLOAD_LIMIT_S * 1000);
	cleanup.resolve();

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
	assert.equal(api.count("cancel"), 1);
});

test("上傳失敗且影片檔已無法讀取時回報檔案問題並確認清理", async () => {
	const failure = new DOMException("changed", "NotReadableError");
	const disconnected = { type: "error", code: "NETWORK_ERROR", message: "" };
	const api = makeApi({ analyze: () => disconnected });
	const { session } = makeSession(api);

	assert.deepEqual(await session.run(makeUnreadableFile(failure)), {
		type: SessionOutcome.FILE_UNREADABLE,
		cause: failure,
		isCleanupConfirmed: true,
	});
	assert.equal(api.count("cancel"), 1);
});

test("上傳中取消後不因影片檔無法讀取而改變結果", async () => {
	const api = makeApi({ analyze: untilAborted });
	const { session } = makeSession(api);
	const running = session.run(makeUnreadableFile(new Error("changed")));
	await settle();

	session.cancel();

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
});

test("確認影片檔期間取消時仍回報已取消", async () => {
	const reading = deferred();
	const file = { slice: () => ({ arrayBuffer: () => reading.promise }) };
	const disconnected = { type: "error", code: "NETWORK_ERROR", message: "" };
	const api = makeApi({ analyze: () => disconnected });
	const { session } = makeSession(api);
	const running = session.run(file);
	await settle();

	session.cancel();
	reading.reject(new Error("changed"));

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
	assert.equal(api.count("cancel"), 1);
});

test("分析途中斷線時不檢查影片檔而回報連線失敗", async () => {
	const disconnected = { type: "error", code: "NETWORK_ERROR", message: "" };
	const api = makeApi({
		analyze: ({ onProgress }) => {
			onProgress(PROGRESS);
			return disconnected;
		},
	});
	const { session } = makeSession(api);

	assert.deepEqual(await session.run(makeUnreadableFile(new Error("moved"))), {
		...disconnected,
		isCleanupConfirmed: true,
	});
});

test("讀取影片檔沒有回應時仍可取消", async () => {
	const file = { slice: () => ({ arrayBuffer: () => new Promise(() => {}) }) };
	const disconnected = { type: "error", code: "NETWORK_ERROR", message: "" };
	const { session } = makeSession(makeApi({ analyze: () => disconnected }));
	const running = session.run(file);
	await settle();

	session.cancel();

	assert.deepEqual(await running, { type: SessionOutcome.CANCELLED });
});

test("讀取影片檔沒有回應時於時限後回報連線失敗", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const file = { slice: () => ({ arrayBuffer: () => new Promise(() => {}) }) };
	const disconnected = { type: "error", code: "NETWORK_ERROR", message: "" };
	const { session } = makeSession(makeApi({ analyze: () => disconnected }));
	const running = session.run(file);
	await settle();

	context.mock.timers.tick(FILE_CHECK_LIMIT_S * 1000);

	assert.deepEqual(await running, {
		...disconnected,
		isCleanupConfirmed: true,
	});
});
