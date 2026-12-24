import assert from "node:assert/strict";
import test from "node:test";

import {
	describeEventSummary,
	describeFileProblem,
	describeOperator,
	describeStatus,
	formatBytes,
	formatNumber,
	progressRatio,
} from "../../static/js/labels.js";

const LIMIT = 200 * 1024 * 1024;

test("三種結果狀態各有不同文字", () => {
	assert.deepEqual(
		["suspected", "none_detected", "insufficient_evidence"].map(describeStatus),
		["偵測到疑似異常", "未發現明顯異常", "畫面變化不足，無法可靠判斷"],
	);
});

test("事件摘要說明標出的方法或共用的凍結長度", () => {
	const deletion = { kind: "deletion", methods: ["farneback", "raft_small"] };
	const freeze = {
		kind: "freeze",
		methods: [],
		start_frame: 3,
		end_frame_exclusive: 8,
		start_s: 0.1,
		end_s: 0.267,
	};

	assert.equal(describeEventSummary(deletion), "兩種方法都標出");
	assert.equal(
		describeEventSummary({ ...deletion, methods: ["raft_small"] }),
		"只有 RAFT Small 標出",
	);
	assert.equal(describeEventSummary(freeze), "共 5 幀、0.167 秒，兩種方法共用");
});

test("容量剛好等於上限時可接受", () => {
	assert.equal(describeFileProblem({ size: LIMIT }, LIMIT), null);
});

test("容量超過上限時說明原因與上限", () => {
	assert.match(describeFileProblem({ size: LIMIT + 1 }, LIMIT), /200 MiB/);
});

test("空檔案說明沒有內容", () => {
	assert.match(describeFileProblem({ size: 0 }, LIMIT), /沒有內容/);
});

test("全部影格組完成但尚未收到結果時不顯示百分之百", () => {
	assert.ok(progressRatio(16, 16) < 1);
	assert.equal(progressRatio(4, 16), 0.25);
});

test("預估總數未知時沒有進度比例", () => {
	assert.equal(progressRatio(0, null), null);
	assert.equal(progressRatio(0, 0), null);
});

test("無法計算的數值顯示原因而非空白", () => {
	assert.equal(formatNumber(null), "無法計算");
	assert.equal(formatNumber(0.99951), "0.9995");
	assert.equal(formatNumber(15), "15");
});

test("容量以易讀單位顯示", () => {
	assert.equal(formatBytes(512), "512 bytes");
	assert.equal(formatBytes(50 * 1024 * 1024), "50.0 MiB");
});

test("判斷條件依約定顯示且未知條件不冒充大於", () => {
	assert.equal(describeOperator(undefined), "＞");
	assert.equal(describeOperator(">="), "≥");
	assert.equal(describeOperator("<="), "≤");
	assert.equal(describeOperator("!="), "!=");
});
