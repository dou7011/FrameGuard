import assert from "node:assert/strict";
import test from "node:test";

import { listEvents } from "../../static/js/events.js";
import {
	clearResults,
	EventTable,
	renderComparison,
	renderFreezes,
	renderMethods,
	renderSummary,
} from "../../static/js/results.js";
import { Timeline } from "../../static/js/timeline.js";
import { findCase } from "./contract.js";
import { installPage } from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const { data: RESULT } = findCase("進度與心跳後接成功結果").response.lines.at(
	-1,
);
const HANDLERS = { onSelect: () => {}, onReplay: () => {} };
const DELETION = {
	kind: "deletion",
	frame: 5,
	start_s: 0.167,
	end_s: 0.167,
	evidence: [
		{ feature: "diff", value: 12.7, threshold: 6.2, hit: true },
		{
			feature: "motion",
			value: 4.2,
			threshold: null,
			operator: ">",
			hit: false,
		},
	],
	reason: "位移與結構變化同時超過局部門檻。",
};
const INTERVAL = {
	start_frame: 3,
	end_frame_exclusive: 8,
	start_s: 0.1,
	end_s: 0.267,
	evidence: [],
	reason: "連續 5 幀高度相似。",
};

function openPage() {
	const page = installPage({ createVideo: () => new VideoDouble() });
	return (id) => page.getElementById(id);
}

function makeResult(change) {
	const data = structuredClone(RESULT);
	change(data);
	return data;
}

for (const [status, text] of [
	["suspected", /偵測到疑似異常/],
	["none_detected", /未發現明顯異常/],
	["insufficient_evidence", /畫面變化不足，無法可靠判斷/],
]) {
	test(`摘要在 ${status} 時顯示對應文字與警告`, () => {
		const byId = openPage();
		const data = makeResult((changed) => {
			changed.status = status;
			changed.warnings = ["改用 CPU 分析。"];
		});

		renderSummary(data, new File(["video"], "a.mp4"));

		assert.match(byId("summary-body").textContent, text);
		assert.match(byId("summary-body").textContent, /改用 CPU 分析/);
	});
}

test("沒有事件時說明沒有疑似事件", () => {
	const byId = openPage();

	assert.ok(new EventTable([], HANDLERS));

	assert.match(byId("events-body").textContent, /沒有疑似刪幀或疑似凍結/);
});

test("事件表標示目前選取的事件並回報操作", () => {
	const byId = openPage();
	const data = makeResult(({ shared, methods }) => {
		methods.farneback.deletion_events = [DELETION];
		shared.freeze_events = [{ ...INTERVAL, kind: "freeze" }];
	});
	const events = listEvents(data);
	const calls = [];
	const table = new EventTable(events, {
		onSelect: (event) => calls.push(["select", event]),
		onReplay: (event) => calls.push(["replay", event]),
	});

	const buttons = byId("events-body").findAll("button");
	buttons[0].click();
	buttons[3].click();
	table.mark(events[1]);

	assert.deepEqual(calls, [
		["select", events[0]],
		["replay", events[1]],
	]);
	const rows = byId("events-body").findAll("tbody")[0].findAll("tr");
	assert.deepEqual(
		rows.map((row) => row.getAttribute("aria-current")),
		["false", "true"],
	);
});

test("方法面板列出證據且無法計算的門檻說明原因", () => {
	const byId = openPage();
	const data = makeResult(({ methods }) => {
		methods.farneback.deletion_events = [DELETION];
		methods.raft_small.boundary_candidates = [DELETION];
	});

	renderMethods(data);

	const [farneback, raftSmall] = byId("methods-body").findAll("article");
	assert.match(farneback.textContent, /第 4、5 幀之間/);
	assert.match(farneback.textContent, /＞ 6\.2000/);
	assert.match(farneback.textContent, /門檻無法計算/);
	assert.match(raftSmall.textContent, /沒有疑似刪幀/);
	assert.match(raftSmall.textContent, /候選 1 處（不列為刪幀）/);
});

test("凍結與無法判定區間分開列出", () => {
	const byId = openPage();
	const data = makeResult(({ shared }) => {
		shared.freeze_events = [{ ...INTERVAL, kind: "freeze" }];
		shared.undetermined_intervals = [
			{ ...INTERVAL, kind: "undetermined", reason: "活動不足" },
		];
	});

	renderFreezes(data, HANDLERS);

	const body = byId("freezes-body");
	assert.match(body.findAll("ul")[0].textContent, /第 3～7 幀/);
	assert.match(body.findAll("table")[0].textContent, /不算檢出.*活動不足/);
});

test("影格對照標示核對結果與缺少的影格", async () => {
	const byId = openPage();
	const timeline = new Timeline([0, 0.1, 0.2, 0.3], 0.4);
	const page = globalThis.document;
	const capturer = {
		async capture(frames, onCaptured) {
			for (const frame of frames) {
				onCaptured(
					frame,
					frame === 0
						? null
						: {
								canvas: page.createElement("canvas"),
								check: "exact",
							},
				);
			}
		},
	};

	await renderComparison({
		event: {
			kind: "freeze",
			start_frame: 1,
			end_frame_exclusive: 4,
			start_s: 0.1,
			end_s: 0.4,
		},
		timeline,
		capturer,
	});

	const text = byId("comparison-shots").textContent;
	assert.match(text, /瀏覽器無法擷取這一幀/);
	assert.match(text, /第 2 幀（0\.200 秒）✓ 畫面與影格編號相符/);
	assert.match(text, /沒有恢復後的畫面/);
});

test("清除結果後不殘留前一部影片的內容", () => {
	const byId = openPage();
	renderSummary(RESULT, new File(["video"], "a.mp4"));
	renderMethods(RESULT);

	clearResults();

	assert.equal(byId("summary-body").textContent, "");
	assert.equal(byId("methods-body").textContent, "");
});
