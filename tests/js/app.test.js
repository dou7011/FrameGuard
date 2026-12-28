import assert from "node:assert/strict";
import test from "node:test";

import { UPLOAD_LIMIT_S } from "../../static/js/session.js";
import { REPLAY_MARGIN_S } from "../../static/js/timeline.js";
import { findCase } from "./contract.js";
import {
	ChartDouble,
	DocumentDouble,
	installPage,
	settle,
} from "./dom_double.js";
import { makeUnreadableFile } from "./file_double.js";
import { VideoDouble } from "./video_double.js";

const JOB = findCase("保留任務成功").response.body;
const RESULT = findCase("進度與心跳後接成功結果").response.lines.at(-1);
const PROGRESS = {
	type: "progress",
	stage: "analysis",
	completed_pairs: 3,
	total_pairs: 16,
	elapsed_s: 1,
	device: "cpu",
};
const DELETION = {
	kind: "deletion",
	frame: 5,
	start_s: 5 / 30,
	end_s: 5 / 30,
	evidence: [],
	reason: "超過門檻",
};
const MAX_BYTES = 1024 * 1024;
const encoder = new TextEncoder();
let openedPages = 0;

function makeFile(name, size = 1024) {
	return new File([new Uint8Array(size)], name, { type: "video/mp4" });
}

function makeServer(context) {
	const server = {
		calls: [],
		cleanup: () => new Response(null, { status: 204 }),
		upload: () => {},
	};
	context.mock.method(globalThis, "fetch", async (url, options) => {
		server.calls.push(`${options.method} ${url}`);
		server.lastRequest = options;
		if (options.method === "DELETE") {
			return server.cleanup();
		}
		if (url === "/api/jobs") {
			return Response.json(JOB, { status: 201 });
		}
		server.upload();
		return new Response(
			new ReadableStream({
				start(controller) {
					server.stream = controller;
					options.signal.addEventListener("abort", () =>
						controller.error(options.signal.reason),
					);
				},
			}),
			{ status: 200 },
		);
	});
	server.send = async (event) => {
		server.stream.enqueue(encoder.encode(`${JSON.stringify(event)}\n`));
		await settle();
	};
	server.finish = async (event) => {
		await server.send(event);
		server.stream.close();
		await settle();
	};
	server.count = (method) =>
		server.calls.filter((call) => call.startsWith(method)).length;
	return server;
}

async function openPage(context) {
	const server = makeServer(context);
	const page = installPage({ createVideo: () => new VideoDouble() });
	page.body.dataset.maxUploadBytes = String(MAX_BYTES);
	openedPages += 1;
	await import(`../../static/js/app.js?page=${openedPages}`);
	const byId = (id) => page.getElementById(id);
	const video = byId("video");
	const drop = (...files) => {
		const event = new Event("drop");
		event.dataTransfer = { files };
		page.dispatchEvent(event);
	};
	const open = async (file) => {
		drop(file);
		video.finishLoading();
		await settle();
	};
	const start = async () => {
		byId("start").click();
		await settle();
	};
	const showResult = async (change = () => {}) => {
		await open(makeFile("a.mp4"));
		await start();
		const event = structuredClone(RESULT);
		change(event.data);
		await server.finish(event);
	};
	context.after(() => globalThis.window.dispatchEvent(new Event("pagehide")));
	return { server, page, byId, video, drop, open, start, showResult };
}

test("載入新影片期間顯示載入中且不能開始分析", async (context) => {
	const { server, byId, video, open, drop } = await openPage(context);
	await open(makeFile("a.mp4"));

	drop(makeFile("b.mp4"));

	assert.equal(byId("start").isShown, false);
	assert.match(byId("loading").textContent, /b\.mp4/);
	byId("start").click();
	await settle();
	assert.equal(server.calls.length, 0);

	video.finishLoading();
	await settle();
	assert.equal(byId("start").isShown, true);
	assert.equal(byId("loading").textContent, "");
	assert.match(byId("video-info").textContent, /b\.mp4/);
});

test("載入期間改選另一部影片時只顯示最後選的影片", async (context) => {
	const { byId, video, drop } = await openPage(context);
	drop(makeFile("a.mp4"));
	drop(makeFile("b.mp4"));

	video.finishLoading();
	await settle();

	assert.match(byId("video-info").textContent, /b\.mp4/);
});

test("結果頁改選影片期間操作進度條不會沿用舊的時間軸", async (context) => {
	const { byId, drop, showResult } = await openPage(context);
	await showResult();

	drop(makeFile("b.mp4"));
	byId("seek").value = "3";

	assert.equal(byId("summary").isShown, false);
	assert.doesNotThrow(() => {
		byId("seek").dispatchEvent(new Event("input"));
	});
	await settle();
});

test("無法播放的影片說明原因並回到選檔", async (context) => {
	const { server, page, byId, video, drop } = await openPage(context);
	drop(makeFile("broken.mp4"));

	video.dispatchEvent(new Event("error"));
	await settle();

	assert.match(byId("alert").textContent, /無法播放/);
	assert.equal(byId("picker").isShown, true);
	assert.equal(page.activeElement.id, "file-input");
	assert.equal(server.calls.length, 0);
});

test("選檔畫面拒絕過大的檔案後焦點回到選檔", async (context) => {
	const { server, page, byId, drop } = await openPage(context);

	drop(makeFile("huge.mp4", MAX_BYTES + 1));

	assert.match(byId("alert").textContent, /超過 1 MiB/);
	assert.equal(page.activeElement.id, "file-input");
	assert.equal(server.calls.length, 0);
});

for (const [name, files] of [
	["過大的檔案", [makeFile("huge.mp4", MAX_BYTES + 1)]],
	["多個檔案", [makeFile("a.mp4"), makeFile("b.mp4")]],
]) {
	test(`結果頁拖入${name}時只提示並保留結果`, async (context) => {
		const { byId, video, drop, showResult } = await openPage(context);
		await showResult();

		drop(...files);

		assert.match(byId("alert").textContent, /無法使用這個檔案/);
		assert.equal(byId("summary").isShown, true);
		assert.match(byId("summary").textContent, /未發現明顯異常/);
		assert.notEqual(video.src, "");
	});
}

test("分析成功時顯示結果且隱藏進度", async (context) => {
	const { byId, showResult } = await openPage(context);

	await showResult();

	assert.match(byId("summary").textContent, /未發現明顯異常/);
	assert.equal(byId("result-actions").isShown, true);
	assert.equal(byId("progress").isShown, false);
	assert.equal(byId("alert").textContent, "");
	assert.equal(ChartDouble.created.length, 3);
});

for (const [name, finish, message] of [
	[
		"收到錯誤事件",
		(server) =>
			server.finish({
				type: "error",
				code: "ANALYSIS_FAILED",
				message: "光流計算失敗",
			}),
		/光流計算失敗/,
	],
	[
		"串流提早結束",
		async (server) => {
			server.stream.close();
			await settle();
		},
		/沒有收到完整結果/,
	],
	["伺服器自行中止", (server) => server.finish({ type: "cancelled" }), /中止/],
]) {
	test(`${name}時顯示分析未完成而非結論`, async (context) => {
		const { server, byId, open, start } = await openPage(context);
		await open(makeFile("a.mp4"));
		await start();
		await server.send(PROGRESS);

		await finish(server);

		const text = byId("alert").textContent;
		assert.match(text, /分析未完成/);
		assert.match(text, message);
		assert.doesNotMatch(text, /已取消分析|無法確認/);
		assert.equal(byId("result-actions").isShown, false);
		assert.equal(byId("summary-body").textContent, "");
		assert.equal(byId("start").isShown, true);
	});
}

test("上傳停住時不會一直停在上傳中而是說明原因並可重新分析", async (context) => {
	const { server, byId, open, start } = await openPage(context);
	const { fetch } = globalThis;
	context.mock.method(globalThis, "fetch", (url, options) =>
		url.endsWith("/analyze")
			? new Promise((_, reject) => {
					options.signal.addEventListener("abort", () =>
						reject(options.signal.reason),
					);
				})
			: fetch(url, options),
	);
	context.mock.timers.enable({ apis: ["setTimeout"] });
	await open(makeFile("a.mp4"));
	await start();
	assert.equal(byId("stage").textContent, "上傳中");

	context.mock.timers.tick(UPLOAD_LIMIT_S * 1000);
	await settle();

	const text = byId("alert").textContent;
	assert.match(text, /分析未完成/);
	assert.match(text, /上傳停住/);
	assert.doesNotMatch(text, /已取消分析|無法確認/);
	assert.equal(byId("start").isShown, true);
	assert.equal(server.count("DELETE"), 1);
});

test("失敗後無法確認清理時一併告知", async (context) => {
	const { server, byId, open, start } = await openPage(context);
	server.cleanup = () =>
		Response.json(
			{ code: "JOB_NOT_FOUND", message: "找不到" },
			{ status: 404 },
		);
	await open(makeFile("a.mp4"));
	await start();

	server.stream.close();
	await settle();

	assert.match(byId("alert").textContent, /分析未完成/);
	assert.match(byId("alert").textContent, /無法確認暫存影片已清除/);
});

test("使用者取消後可重新分析", async (context) => {
	const { server, byId, open, start } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();
	await server.send(PROGRESS);

	byId("cancel").click();
	byId("cancel").click();
	assert.equal(byId("stage").textContent, "取消中");
	await settle();

	assert.match(byId("alert").textContent, /已取消分析/);
	assert.equal(server.count("DELETE"), 1);
	await start();
	assert.equal(server.count("POST"), 4);
});

test("分析中不接受其他影片", async (context) => {
	const { byId, open, start, drop } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();

	drop(makeFile("b.mp4"));

	assert.match(byId("alert").textContent, /正在分析/);
	assert.match(byId("video-info").textContent, /a\.mp4/);
});

test("分析完成後清除分析中的提示", async (context) => {
	const { server, byId, open, start, drop } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();
	drop(makeFile("b.mp4"));

	await server.finish(RESULT);

	assert.equal(byId("summary").isShown, true);
	assert.equal(byId("alert").textContent, "");
});

test("分析中顯示已完成影格組與進度條", async (context) => {
	const { server, byId, open, start } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();

	await server.send(PROGRESS);

	assert.equal(byId("stage").textContent, "逐幀分析中");
	assert.match(byId("progress-facts").textContent, /已完成影格組3／16/);
	assert.equal(byId("upload-progress").value, 1);
	assert.equal(byId("analysis-progress").value, 3 / 16);
	assert.match(byId("video-info").textContent, /17 幀/);
});

test("選取事件後影片停在該影格並顯示判斷依據", async (context) => {
	const { byId, video, showResult } = await openPage(context);
	await showResult((data) => {
		data.methods.farneback.deletion_events = [DELETION];
	});

	byId("events-body").findAll("button")[0].click();

	assert.ok(video.currentTime >= 5 / 30 && video.currentTime < 6 / 30);
	assert.match(byId("position").textContent, /第 5 幀/);
	assert.match(byId("evidence-title").textContent, /第 4、5 幀之間/);
	const [playhead] = byId("charts-body")
		.findAll("div")
		.filter(({ className }) => className === "playhead");
	assert.equal(playhead.style.left, `${(5 / 30) * 10}px`);
	await settle();
});

test("結果出現時自動選取第一個事件", async (context) => {
	const { byId, video, showResult } = await openPage(context);

	await showResult((data) => {
		data.methods.raft_small.deletion_events = [DELETION];
	});

	assert.ok(video.currentTime >= 5 / 30 && video.currentTime < 6 / 30);
	assert.equal(byId("evidence").isShown, true);
	assert.equal(byId("replay").disabled, false);
	const [event] = byId("events-body").findAll("button");
	assert.equal(event.getAttribute("aria-current"), "true");
});

test("沒有事件時不顯示判斷依據且不能重播或對照", async (context) => {
	const { byId, showResult } = await openPage(context);

	await showResult();

	assert.equal(byId("evidence").isShown, false);
	assert.equal(byId("replay").disabled, true);
	assert.equal(byId("compare").disabled, true);
});

test("改選影片後收起並排對照與資訊視窗", async (context) => {
	const { byId, open, showResult } = await openPage(context);
	await showResult((data) => {
		data.methods.farneback.deletion_events = [DELETION];
	});
	byId("compare").click();
	byId("open-details").click();
	assert.equal(byId("comparison").isShown, true);
	assert.equal(byId("details").open, true);

	await open(makeFile("b.mp4"));

	assert.equal(byId("comparison").isShown, false);
	assert.equal(byId("details").open, false);
	assert.equal(byId("shots").textContent, "");
	assert.equal(byId("compare").disabled, true);
});

test("資訊視窗開著時按鍵不控制後面的影片", async (context) => {
	const { page, byId, video, showResult } = await openPage(context);
	await showResult((data) => {
		data.methods.farneback.deletion_events = [DELETION];
	});
	video.finishSeek();
	const press = (key) => {
		const event = new Event("keydown", { cancelable: true });
		Object.assign(event, { key });
		Object.defineProperty(event, "target", { value: page.body });
		page.dispatchEvent(event);
	};

	byId("open-details").click();
	press("ArrowRight");
	press(" ");

	assert.match(byId("position").textContent, /第 5 幀/);
	assert.equal(video.paused, true);

	byId("close-details").click();
	press("ArrowRight");

	assert.match(byId("position").textContent, /第 6 幀/);
});

test("重播按鈕的秒數取自重播範圍的設定", async (context) => {
	const template = new DocumentDouble({ createVideo: () => new VideoDouble() });
	assert.doesNotMatch(template.getElementById("replay").textContent, /\d/);

	const { byId } = await openPage(context);

	assert.equal(byId("replay").textContent, `重播前後 ${REPLAY_MARGIN_S} 秒`);
});

test("點擊曲線後影片停在最近的影格", async (context) => {
	const { byId, video, showResult } = await openPage(context);
	await showResult();
	const [chart] = ChartDouble.created;

	chart.config.options.onClick({ x: (7.2 / 30) * 10 }, [], chart);

	assert.ok(video.currentTime >= 7 / 30 && video.currentTime < 8 / 30);
	assert.match(byId("position").textContent, /第 7 幀/);
});

for (const [method, mark] of [
	["farneback", "F"],
	["raft_small", "R"],
]) {
	test(`曲線標出 ${method} 檢出的刪幀與凍結區間`, async (context) => {
		const { showResult } = await openPage(context);
		await showResult((data) => {
			data.methods[method].deletion_events = [DELETION];
			data.shared.freeze_events = [
				{
					...DELETION,
					kind: "freeze",
					start_frame: 9,
					end_frame_exclusive: 12,
					start_s: 9 / 30,
					end_s: 12 / 30,
				},
			];
		});

		const { texts, lines, fills } = ChartDouble.created[0].draw();

		assert.deepEqual(
			texts.map(({ text }) => text),
			[mark],
		);
		assert.equal(lines[0].from.x, (5 / 30) * 10);
		assert.equal(fills[0].left, (9 / 30) * 10);
	});
}

test("顯示結果時發生例外仍可重新操作", async (context) => {
	const logged = context.mock.method(console, "error", () => {});
	const { byId, open, start, server } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();
	globalThis.Chart = undefined;

	await server.finish(RESULT);

	assert.match(byId("alert").textContent, /分析未完成/);
	assert.equal(byId("start").isShown, true);
	assert.equal(byId("summary-body").textContent, "");
	assert.equal(logged.mock.callCount(), 1);
});

for (const [name, play] of [
	["播放", ({ byId }) => byId("toggle-play").click()],
	["重播", ({ byId }) => byId("replay").click()],
]) {
	test(`${name}失敗時提示並記錄原始錯誤`, async (context) => {
		const logged = context.mock.method(console, "error", () => {});
		const opened = await openPage(context);
		await opened.showResult((data) => {
			data.status = "suspected";
			data.methods.farneback.deletion_events = [DELETION];
		});
		const failure = new DOMException("decode", "NotSupportedError");
		opened.video.play = async () => {
			throw failure;
		};

		play(opened);
		await settle();

		assert.match(opened.byId("alert").textContent, /無法播放.*重新選擇/);
		assert.deepEqual(logged.mock.calls[0]?.arguments, [failure]);
	});
}

test("播放途中影片無法解碼時提示並記錄原因", async (context) => {
	const logged = context.mock.method(console, "error", () => {});
	const { byId, video, showResult } = await openPage(context);
	await showResult();
	video.error = { code: 3, message: "decode" };

	video.dispatchEvent(new Event("error"));

	assert.match(byId("alert").textContent, /無法播放.*重新選擇/);
	assert.deepEqual(logged.mock.calls[0]?.arguments, [video.error]);
});

test("分析期間影片無法解碼時結果頁仍保留提示", async (context) => {
	context.mock.method(console, "error", () => {});
	const { server, byId, video, open, start } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();
	video.error = { code: 3, message: "decode" };
	video.dispatchEvent(new Event("error"));

	await server.finish(RESULT);

	assert.equal(byId("summary").isShown, true);
	assert.match(byId("alert").textContent, /無法播放.*重新選擇/);
	assert.match(byId("frame-check").textContent, /無法確認/);
});

test("選檔後影片檔被修改時說明檔案問題而非無法連線", async (context) => {
	const logged = context.mock.method(console, "error", () => {});
	const { server, byId, open, start } = await openPage(context);
	const failure = new DOMException("changed", "NotReadableError");
	server.upload = () => {
		throw new TypeError("Failed to fetch");
	};
	await open(makeUnreadableFile(failure));

	await start();
	await settle();

	const text = byId("alert").textContent;
	assert.match(text, /分析未完成.*影片檔案.*選擇其他影片/);
	assert.doesNotMatch(text, /無法連線/);
	assert.deepEqual(logged.mock.calls[0]?.arguments, [failure]);
});

test("前端判定失敗時在主控台留下原因", async (context) => {
	const logged = context.mock.method(console, "error", () => {});
	const { server, open, start } = await openPage(context);
	await open(makeFile("a.mp4"));
	await start();

	await server.send({ type: "result", data: {} });

	assert.equal(logged.mock.callCount(), 1);
	assert.equal(logged.mock.calls[0].arguments[0].code, "INVALID_RESPONSE");
});

test("離開頁面時取消任務並釋放影片", async (context) => {
	const { server, byId, video, open, start } = await openPage(context);
	const revoked = context.mock.method(URL, "revokeObjectURL");
	await open(makeFile("a.mp4"));
	await start();
	await server.send(PROGRESS);

	globalThis.window.dispatchEvent(new Event("pagehide"));
	await settle();

	assert.equal(server.count("DELETE"), 1);
	assert.equal(server.lastRequest.keepalive, true);
	assert.equal(revoked.mock.callCount(), 1);
	assert.equal(video.src, "");
	assert.equal(byId("picker").isShown, true);
});

test("改選影片時釋放前一次的曲線與擷取用影片", async (context) => {
	const { page, byId, showResult } = await openPage(context);
	await showResult();
	const [capture] = page.createdVideos;
	assert.notEqual(capture.src, "");

	byId("restart").click();

	assert.ok(ChartDouble.created.every(({ isDestroyed }) => isDestroyed));
	assert.equal(capture.src, "");
	assert.equal(capture.parent, null);
	assert.equal(byId("summary-body").textContent, "");
	assert.equal(byId("picker").isShown, true);
});
