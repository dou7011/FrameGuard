import assert from "node:assert/strict";
import test from "node:test";

import { analyzeVideo, cancelJob, reserveJob } from "../../static/js/api.js";
import {
	readAnalysis,
	readCancellation,
	readReservation,
} from "../../static/js/responses.js";
import { findCase } from "./contract.js";

const SUCCESS_LINES = findCase("進度與心跳後接成功結果").response.lines;
const RESULT = SUCCESS_LINES.at(-1);
const PROGRESS = SUCCESS_LINES[0];
const ERROR = {
	type: "error",
	code: "VFR_UNSUPPORTED",
	message: "不支援可變幀率影片。",
};

const encoder = new TextEncoder();

function toText(events) {
	return events.map((event) => `${JSON.stringify(event)}\n`).join("");
}

function streamOf(chunks, onCancel = () => {}) {
	const remaining = [...chunks];
	return new Response(
		new ReadableStream({
			pull(controller) {
				if (remaining.length === 0) {
					controller.close();
					return;
				}
				controller.enqueue(remaining.shift());
			},
			cancel: onCancel,
		}),
		{ status: 200, headers: { "Content-Type": "application/x-ndjson" } },
	);
}

function streamText(text) {
	return streamOf([encoder.encode(text)]);
}

function changeResult(change) {
	const event = structuredClone(RESULT);
	change(event.data);
	return event;
}

function makeDeletion(change = {}) {
	return {
		kind: "deletion",
		frame: 5,
		start_s: 0.2,
		end_s: 0.2,
		evidence: [
			{ feature: "diff", value: 12.7, threshold: 6.2, hit: true },
			{ feature: "motion", value: 4.2, threshold: null, hit: false },
		],
		reason: "超過門檻",
		...change,
	};
}

function makeInterval(kind, change = {}) {
	return {
		kind,
		start_frame: 3,
		end_frame_exclusive: 8,
		start_s: 0.1,
		end_s: 0.3,
		evidence: [],
		reason: "高度相似",
		...change,
	};
}

function assertFailure(outcome, code) {
	assert.deepEqual(Object.keys(outcome).sort(), [
		"cause",
		"code",
		"message",
		"type",
	]);
	assert.equal(outcome.type, "error");
	assert.equal(outcome.code, code);
	assert.ok(outcome.message.length > 0);
	assert.ok(outcome.cause instanceof Error);
}

test("每個位元組分開送達時仍能還原中文與事件", async () => {
	const bytes = encoder.encode(toText([PROGRESS, ERROR]));
	const progress = [];

	const outcome = await readAnalysis(
		streamOf(Array.from(bytes, (byte) => Uint8Array.of(byte))),
		(event) => progress.push(event),
	);

	assert.deepEqual(outcome, ERROR);
	assert.deepEqual(progress, [PROGRESS]);
});

test("多個事件同時送達時依序回報進度且忽略心跳", async () => {
	const progress = [];

	const outcome = await readAnalysis(
		streamText(toText(SUCCESS_LINES)),
		(event) => progress.push(event.stage),
	);

	assert.deepEqual(outcome, RESULT);
	assert.deepEqual(progress, [
		"validating",
		"preparing_model",
		"analysis",
		"summarizing",
		"cleaning",
	]);
});

test("不認得的欄位不影響解析", async () => {
	const result = changeResult((data) => {
		data.extra = "new";
		data.methods.farneback.extra = [];
	});

	const outcome = await readAnalysis(
		streamText(toText([{ ...PROGRESS, extra: 1 }, result])),
	);

	assert.deepEqual(outcome, result);
});

test("不認得的錯誤代碼仍視為失敗並保留訊息", async () => {
	const error = { type: "error", code: "NEW_CODE", message: "新的原因" };

	assert.deepEqual(await readAnalysis(streamText(toText([error]))), error);
});

for (const [name, text] of [
	["沒有任何內容", ""],
	["只有進度", toText([PROGRESS])],
	["最後一行被截斷", toText([PROGRESS]) + JSON.stringify(RESULT).slice(0, 50)],
	["最後一行沒有換行", JSON.stringify(RESULT)],
]) {
	test(`串流${name}時回報未完成`, async () => {
		assertFailure(await readAnalysis(streamText(text)), "STREAM_INCOMPLETE");
	});
}

for (const [name, text] of [
	["不是 JSON", "<html></html>\n"],
	["是空行", "\n"],
	["是 null", "null\n"],
	["是未知事件", '{"type":"unknown"}\n'],
	["進度缺少欄位", '{"type":"progress","stage":"analysis"}\n'],
	["進度階段不在約定內", toText([{ ...PROGRESS, stage: "other" }])],
	["錯誤缺少訊息", '{"type":"error","code":"VFR_UNSUPPORTED"}\n'],
	["錯誤代碼不是字串", '{"type":"error","code":404,"message":"原因"}\n'],
	["含 Infinity", '{"type":"result","data":{"x":Infinity}}\n'],
	["終止後還有事件", toText([RESULT, PROGRESS])],
	["終止後還有殘留", `${toText([RESULT])}{`],
]) {
	test(`內容${name}時回報格式錯誤`, async () => {
		assertFailure(await readAnalysis(streamText(text)), "INVALID_RESPONSE");
	});
}

for (const [name, change] of [
	["狀態不在約定內", (data) => Object.assign(data, { status: "ok" })],
	["缺少影片資訊", (data) => delete data.video],
	["時間軸長度不符", (data) => data.video.pts_s.pop()],
	["時間軸未遞增", (data) => data.video.pts_s.reverse()],
	["共用曲線長度不符", (data) => data.shared.diff.pop()],
	["曲線含有空值", (data) => data.shared.ssim.splice(0, 1, null)],
	["缺少凍結事件", (data) => delete data.shared.freeze_events],
	["缺少一種方法", (data) => delete data.methods.raft_small],
	["位移長度不符", (data) => data.methods.raft_small.motion.pop()],
	["缺少門檻", (data) => delete data.methods.farneback.thresholds],
	["缺少耗時", (data) => delete data.timing.total_analysis_s],
	["缺少警告", (data) => delete data.warnings],
	[
		"刪幀事件改名",
		(data) => {
			data.methods.farneback.deletions = data.methods.farneback.deletion_events;
			delete data.methods.farneback.deletion_events;
		},
	],
	[
		"刪幀事件缺少位置",
		(data) => data.methods.farneback.deletion_events.push({ start_s: 0 }),
	],
	[
		"凍結事件缺少結尾",
		(data) => data.shared.freeze_events.push({ start_frame: 1 }),
	],
	[
		"刪幀事件缺少理由",
		(data) =>
			data.methods.farneback.deletion_events.push(
				makeDeletion({ reason: undefined }),
			),
	],
	[
		"刪幀事件缺少證據",
		(data) =>
			data.methods.farneback.deletion_events.push(
				makeDeletion({ evidence: undefined }),
			),
	],
	[
		"證據缺少數值",
		(data) =>
			data.methods.farneback.deletion_events.push(
				makeDeletion({ evidence: [{ feature: "diff", hit: true }] }),
			),
	],
	[
		"凍結事件種類不符",
		(data) => data.shared.freeze_events.push(makeInterval("other")),
	],
	[
		"影格差異門檻不是陣列",
		(data) => {
			data.shared.thresholds.diff = 5;
		},
	],
	[
		"光流門檻不是陣列",
		(data) => {
			data.methods.raft_small.thresholds.motion = "5";
		},
	],
	[
		"門檻內容不是數值",
		(data) => {
			data.shared.thresholds.ssim_loss = data.shared.ssim.map(() => "5");
		},
	],
	[
		"門檻數量與相鄰影格組數不符",
		(data) => {
			data.shared.thresholds.diff = [1];
		},
	],
	[
		"無法判定區間缺少理由",
		(data) => {
			data.shared.undetermined_intervals = [
				makeInterval("undetermined", { reason: "" }),
			];
		},
	],
	[
		"邊界候選缺少證據",
		(data) => {
			data.methods.raft_small.boundary_candidates = [
				makeDeletion({ evidence: null }),
			];
		},
	],
]) {
	test(`結果${name}時回報格式錯誤`, async () => {
		const text = toText([changeResult(change)]);

		assertFailure(await readAnalysis(streamText(text)), "INVALID_RESPONSE");
	});
}

test("超出範圍的數值被解析成無限大時回報格式錯誤", async () => {
	const text = toText([RESULT]).replace('"fps":30', '"fps":1e999');

	assertFailure(await readAnalysis(streamText(text)), "INVALID_RESPONSE");
});

test("無效的 UTF-8 回報格式錯誤", async () => {
	const outcome = await readAnalysis(streamOf([Uint8Array.of(0xff, 0x0a)]));

	assertFailure(outcome, "INVALID_RESPONSE");
});

test("格式錯誤時停止接收後續內容", async () => {
	let isCancelled = false;
	const chunks = [encoder.encode("{}\n"), encoder.encode(toText([RESULT]))];

	await readAnalysis(
		streamOf(chunks, () => {
			isCancelled = true;
		}),
	);

	assert.ok(isCancelled);
});

test("讀取途中斷線時回報連線失敗", async () => {
	const response = new Response(
		new ReadableStream({
			start(controller) {
				controller.enqueue(encoder.encode(toText([PROGRESS])));
			},
			pull(controller) {
				controller.error(new TypeError("network error"));
			},
		}),
		{ headers: { "Content-Type": "application/x-ndjson" } },
	);

	assertFailure(await readAnalysis(response), "NETWORK_ERROR");
});

test("無法連線時回報連線失敗", async (context) => {
	context.mock.method(globalThis, "fetch", async () => {
		throw new TypeError("fetch failed");
	});

	const outcome = await reserveJob();

	assertFailure(outcome, "NETWORK_ERROR");
	assert.equal(outcome.cause.cause.message, "fetch failed");
});

test("內容不是 JSON 時保留解析失敗的原因", async () => {
	const outcome = await readAnalysis(streamText("<html></html>\n"));

	assertFailure(outcome, "INVALID_RESPONSE");
	assert.ok(outcome.cause.cause instanceof SyntaxError);
});

test("使用者中止上傳時視為取消而非連線失敗", async (context) => {
	const controller = new AbortController();
	context.mock.method(globalThis, "fetch", async () => {
		controller.abort();
		throw controller.signal.reason;
	});

	const outcome = await analyzeVideo("job-1", new Blob(["video"]), {
		signal: controller.signal,
	});

	assert.deepEqual(outcome, { type: "cancelled" });
});

test("處理進度的程式出錯時不會被當成連線失敗", async () => {
	await assert.rejects(
		readAnalysis(streamText(toText([PROGRESS, RESULT])), () => {
			throw new RangeError("畫面錯誤");
		}),
		RangeError,
	);
});

for (const [name, body, contentType] of [
	["HTML 錯誤頁", "<html></html>", "text/html"],
	["空的錯誤代碼", '{"code":"","message":"原因"}', "application/json"],
	["數字錯誤代碼", '{"code":404,"message":"原因"}', "application/json"],
	["空的訊息", '{"code":"JOB_BUSY","message":""}', "application/json"],
	["外層包裝", '{"ok":false,"error":"JOB_BUSY"}', "application/json"],
]) {
	test(`HTTP 錯誤回${name}時回報格式錯誤`, async () => {
		for (const read of [readReservation, readAnalysis, readCancellation]) {
			const response = new Response(body, {
				status: 409,
				headers: { "Content-Type": contentType },
			});

			assertFailure(await read(response), "INVALID_RESPONSE");
		}
	});
}

for (const key of ["job_id", "device", "limits"]) {
	test(`保留回應缺少 ${key} 時回報格式錯誤`, async () => {
		const { body } = findCase("保留任務成功").response;
		delete body[key];

		const outcome = await readReservation(Response.json(body, { status: 201 }));

		assertFailure(outcome, "INVALID_RESPONSE");
	});
}

test("狀態碼不在約定內時回報格式錯誤", async () => {
	const { body } = findCase("保留任務成功").response;

	for (const outcome of [
		await readReservation(Response.json(body, { status: 200 })),
		await readAnalysis(new Response(null, { status: 204 })),
		await readCancellation(new Response("", { status: 200 })),
	]) {
		assertFailure(outcome, "INVALID_RESPONSE");
	}
});

test("事件、無法判定區間與邊界候選完整時可解析", async () => {
	const result = changeResult((data) => {
		data.shared.freeze_events.push(makeInterval("freeze"));
		data.shared.undetermined_intervals = [makeInterval("undetermined")];
		data.methods.farneback.deletion_events.push(makeDeletion());
		data.methods.farneback.boundary_candidates = [makeDeletion()];
	});

	assert.deepEqual(await readAnalysis(streamText(toText([result]))), result);
});

for (const [name, options, isKept] of [
	["離開頁面", { isLeaving: true }, true],
	["一般取消", undefined, false],
]) {
	test(`${name}時${isKept ? "要求" : "不要求"}瀏覽器在關閉後送達`, async (context) => {
		const fetched = context.mock.method(
			globalThis,
			"fetch",
			async () => new Response(null, { status: 204 }),
		);

		assert.deepEqual(await cancelJob("job-1", options), { type: "cleaned" });

		const [url, request] = fetched.mock.calls[0].arguments;
		assert.equal(url, "/api/jobs/job-1");
		assert.equal(request.method, "DELETE");
		assert.equal(request.keepalive, isKept);
	});
}

test("門檻無法計算時以空值表示仍可解析", async () => {
	const result = changeResult((data) => {
		data.shared.thresholds.diff = data.shared.diff.map(() => null);
	});

	assert.deepEqual(await readAnalysis(streamText(toText([result]))), result);
});

for (const [name, request] of [
	["保留", () => reserveJob()],
	["取消", () => cancelJob("job-1")],
]) {
	test(`伺服器一直不回應${name}請求時回報連線失敗`, async (context) => {
		const limit = new AbortController();
		const timeout = context.mock.method(
			AbortSignal,
			"timeout",
			() => limit.signal,
		);
		context.mock.method(
			globalThis,
			"fetch",
			(_, { signal }) =>
				new Promise((_, reject) => {
					signal.addEventListener("abort", () => reject(signal.reason));
				}),
		);

		const outcome = request();
		assert.ok(timeout.mock.calls[0].arguments[0] > 0);
		limit.abort(new DOMException("逾時", "TimeoutError"));

		assertFailure(await outcome, "NETWORK_ERROR");
	});
}
