import assert from "node:assert/strict";
import test from "node:test";

import {
	listEvents,
	listUndetermined,
	planComparison,
} from "../../static/js/events.js";
import {
	clearResults,
	EventList,
	renderDetails,
	renderEvidence,
	renderSummary,
} from "../../static/js/results.js";
import { findCase } from "./contract.js";
import { installPage } from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const { data: RESULT } = findCase("進度與心跳後接成功結果").response.lines.at(
	-1,
);
const FILE = new File(["video"], "a.mp4");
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

		renderSummary(data);

		assert.match(byId("summary-title").textContent, text);
		assert.match(byId("summary-body").textContent, /改用 CPU 分析/);
	});
}

test("摘要分別列出兩種方法的刪幀數與共用的凍結數", () => {
	const byId = openPage();
	const data = makeResult(({ shared, methods }) => {
		methods.raft_small.deletion_events = [DELETION];
		shared.freeze_events = [{ ...INTERVAL, kind: "freeze" }];
	});

	renderSummary(data);

	assert.match(
		byId("summary-body").textContent,
		/Farneback 0 處、RAFT Small 1 處。疑似凍結：1 處/,
	);
});

test("沒有事件時說明沒有疑似事件", () => {
	const byId = openPage();

	assert.ok(
		new EventList({ events: [], undetermined: [], onSelect: () => {} }),
	);

	assert.match(byId("events-body").textContent, /沒有疑似刪幀或疑似凍結/);
});

test("事件清單標示目前選取的事件並回報選取", () => {
	const byId = openPage();
	const events = listEvents(
		makeResult(({ shared, methods }) => {
			methods.farneback.deletion_events = [DELETION];
			shared.freeze_events = [{ ...INTERVAL, kind: "freeze" }];
		}),
	);
	const selected = [];
	const list = new EventList({
		events,
		undetermined: [],
		onSelect: (event) => selected.push(event),
	});

	const buttons = byId("events-body").findAll("button");
	buttons[1].click();
	list.mark(events[1]);

	assert.deepEqual(selected, [events[1]]);
	assert.deepEqual(
		buttons.map((button) => button.getAttribute("aria-current")),
		["false", "true"],
	);
	assert.match(buttons[0].textContent, /疑似凍結共 5 幀.*兩種方法共用/);
	assert.match(buttons[1].textContent, /疑似刪幀只有 Farneback 標出/);
});

test("無法判定區間列在事件之後並註明不算檢出", () => {
	const byId = openPage();
	const data = makeResult(({ shared }) => {
		shared.freeze_events = [{ ...INTERVAL, kind: "freeze" }];
		shared.undetermined_intervals = [{ ...INTERVAL, kind: "undetermined" }];
	});

	assert.ok(
		new EventList({
			events: listEvents(data),
			undetermined: listUndetermined(data),
			onSelect: () => {},
		}),
	);

	assert.match(
		byId("events-body").textContent,
		/疑似凍結.*無法判定，不算檢出.*無法判定/,
	);
});

test("判斷依據列出位置、理由與每項條件", () => {
	const byId = openPage();
	const [event] = listEvents(
		makeResult(({ methods }) => {
			methods.farneback.deletion_events = [DELETION];
		}),
	);

	renderEvidence(event, planComparison(event, 300));

	const text = byId("evidence-body").textContent;
	assert.equal(byId("evidence").hidden, false);
	assert.match(byId("evidence-title").textContent, /第 4、5 幀之間/);
	assert.match(text, /位移與結構變化同時超過局部門檻/);
	assert.match(text, /平均絕對差12\.7000條件 ＞ 6\.2000，✓ 符合/);
	assert.match(text, /光流位移（Farneback）4\.2000門檻無法計算.*未符合/);
});

for (const [name, count, isCompact] of [
	["刪幀的四項條件", 4, false],
	["凍結的七項條件", 7, true],
]) {
	test(`${name}${isCompact ? "改用" : "不用"}緊密排列`, () => {
		const byId = openPage();
		const evidence = Array(count).fill(DELETION.evidence[0]);

		renderEvidence({ ...INTERVAL, kind: "freeze", evidence }, []);

		const [list] = byId("evidence-body").findAll("dl");
		assert.equal(
			list.className.split(" ").includes("evidence-compact"),
			isCompact,
		);
	});
}

test("缺少的對照影格在判斷依據說明原因", () => {
	const byId = openPage();

	const event = { ...INTERVAL, kind: "freeze", start_frame: 0 };
	renderEvidence(event, planComparison(event, 8));

	assert.match(
		byId("evidence-body").textContent,
		/沒有凍結前的畫面.*沒有恢復後的畫面/,
	);
});

test("方法資訊並列兩種方法且邊界候選不列為刪幀", () => {
	const byId = openPage();
	const data = makeResult(({ methods }) => {
		methods.farneback.deletion_events = [DELETION];
		methods.raft_small.boundary_candidates = [DELETION];
	});

	renderDetails(data, FILE);

	const [farneback, raftSmall] = byId("methods-body").findAll("article");
	assert.match(farneback.textContent, /疑似刪幀1 處/);
	assert.match(raftSmall.textContent, /疑似刪幀0 處/);
	assert.match(raftSmall.textContent, /候選 1 處（不列為刪幀）/);
	assert.match(raftSmall.textContent, /第 4、5 幀之間/);
	assert.match(byId("result-facts").textContent, /a\.mp4/);
});

test("清除結果後不殘留前一部影片的內容", () => {
	const byId = openPage();
	renderSummary(RESULT);
	renderDetails(RESULT, FILE);
	renderEvidence({ ...INTERVAL, kind: "freeze" }, []);

	clearResults();

	assert.equal(byId("summary").textContent, "");
	assert.equal(byId("methods-body").textContent, "");
	assert.equal(byId("result-facts").textContent, "");
	assert.equal(byId("evidence").hidden, true);
	assert.equal(byId("evidence").textContent, "");
});
