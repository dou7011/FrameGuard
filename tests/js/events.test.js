import assert from "node:assert/strict";
import test from "node:test";

import {
	listBoundaries,
	listEvents,
	planComparison,
} from "../../static/js/events.js";

function deletion(frame, evidence = []) {
	return {
		kind: "deletion",
		frame,
		start_s: frame / 30,
		end_s: frame / 30,
		evidence,
		reason: "超過門檻",
	};
}

function freeze(startFrame, endFrame) {
	return {
		kind: "freeze",
		start_frame: startFrame,
		end_frame_exclusive: endFrame,
		start_s: startFrame / 30,
		end_s: endFrame / 30,
		evidence: [],
		reason: "高度相似",
	};
}

function makeResult({ farneback = [], raftSmall = [], freezes = [] }) {
	return {
		video: { frame_count: 300 },
		shared: { freeze_events: freezes },
		methods: {
			farneback: { deletion_events: farneback },
			raft_small: { deletion_events: raftSmall },
		},
	};
}

test("兩方法在同一接點的刪幀合併為一列並列出兩種方法", () => {
	const events = listEvents(
		makeResult({ farneback: [deletion(150)], raftSmall: [deletion(150)] }),
	);

	assert.equal(events.length, 1);
	assert.deepEqual(events[0].methods, ["farneback", "raft_small"]);
	assert.equal(events[0].start_frame, 150);
});

test("合併的刪幀分別保留兩種方法的位移且共用特徵只列一次", () => {
	const measure = (motion) => [
		{ feature: "diff", value: 9 },
		{ feature: "ssim_loss", value: 0.2 },
		{ feature: "motion", value: motion },
	];

	const [event] = listEvents(
		makeResult({
			farneback: [deletion(150, measure(6))],
			raftSmall: [deletion(150, measure(7))],
		}),
	);

	assert.deepEqual(event.evidence, [
		{ feature: "motion", value: 6, method: "farneback" },
		{ feature: "motion", value: 7, method: "raft_small" },
		{ feature: "diff", value: 9 },
		{ feature: "ssim_loss", value: 0.2 },
	]);
});

test("不同接點的刪幀分開列出並註明各自方法", () => {
	const events = listEvents(
		makeResult({ farneback: [deletion(200)], raftSmall: [deletion(150)] }),
	);

	assert.deepEqual(
		events.map(({ start_frame, methods }) => [start_frame, methods]),
		[
			[150, ["raft_small"]],
			[200, ["farneback"]],
		],
	);
});

test("凍結與刪幀依時間排序且凍結不屬於任何方法", () => {
	const events = listEvents(
		makeResult({ farneback: [deletion(200)], freezes: [freeze(100, 115)] }),
	);

	assert.deepEqual(
		events.map(({ kind, methods }) => [kind, methods]),
		[
			["freeze", []],
			["deletion", ["farneback"]],
		],
	);
});

test("沒有事件時傳回空清單", () => {
	assert.deepEqual(listEvents(makeResult({})), []);
});

test("沒有邊界候選欄位時視為沒有候選", () => {
	assert.deepEqual(listBoundaries({ deletion_events: [] }), []);
});

test("刪幀對照異常前後的影格", () => {
	const [event] = listEvents(makeResult({ farneback: [deletion(150)] }));

	assert.deepEqual(
		planComparison(event, 300).map(({ label, frame }) => [label, frame]),
		[
			["異常前", 149],
			["異常後", 150],
		],
	);
});

test("凍結對照凍結前、凍結中與恢復後的影格", () => {
	const [event] = listEvents(makeResult({ freezes: [freeze(100, 115)] }));

	assert.deepEqual(
		planComparison(event, 300).map(({ label, frame }) => [label, frame]),
		[
			["凍結前", 99],
			["凍結中", 107],
			["恢復後", 115],
		],
	);
});

test("凍結涵蓋整部影片時說明缺少前後影格的原因", () => {
	const [event] = listEvents(makeResult({ freezes: [freeze(0, 300)] }));

	const [before, inside, after] = planComparison(event, 300);

	assert.equal(before.frame, null);
	assert.match(before.missingReason, /開頭/);
	assert.equal(inside.frame, 149);
	assert.equal(after.frame, null);
	assert.match(after.missingReason, /結尾/);
});

for (const [kind, before, after] of [
	["freeze", "凍結前", "恢復後"],
	["undetermined", "區間前", "區間後"],
]) {
	test(`${kind} 缺少前後影格時原因沿用按鈕的名稱`, () => {
		const plans = planComparison({ ...freeze(0, 300), kind }, 300);

		assert.deepEqual(
			[plans[0], plans[2]].map(({ label }) => label),
			[before, after],
		);
		assert.match(plans[0].missingReason, new RegExp(`沒有${before}的畫面`));
		assert.match(plans[2].missingReason, new RegExp(`沒有${after}的畫面`));
	});
}

test("刪幀在影片開頭時原因沿用按鈕的名稱", () => {
	const [event] = listEvents(makeResult({ farneback: [deletion(0)] }));

	const [before] = planComparison(event, 300);

	assert.equal(before.label, "異常前");
	assert.match(before.missingReason, /沒有異常前的畫面/);
});
