import assert from "node:assert/strict";
import test from "node:test";

import { ComparisonView } from "../../static/js/comparison.js";
import { planComparison } from "../../static/js/events.js";
import { Timeline } from "../../static/js/timeline.js";
import { installPage } from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const TIMELINE = new Timeline([0, 0.1, 0.2, 0.3], 0.4);
const FREEZE = {
	kind: "freeze",
	start_frame: 1,
	end_frame_exclusive: 4,
	start_s: 0.1,
	end_s: 0.4,
};

function openView({ canCapture = true } = {}) {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const shownFrames = [];
	const view = new ComparisonView({
		onShowFrame: (frame) => shownFrames.push(frame),
	});
	const capturer = {
		stopCount: 0,
		async capture(_, onCaptured) {
			const canvas = page.createElement("canvas");
			onCaptured(canCapture ? { canvas, check: "exact" } : null);
		},
		stop() {
			this.stopCount += 1;
		},
	};
	const show = (event) =>
		view.show({
			shotPlans: planComparison(event, TIMELINE.lastFrame + 1),
			timeline: TIMELINE,
			capturer,
		});
	return {
		view,
		show,
		shownFrames,
		capturer,
		byId: (id) => page.getElementById(id),
	};
}

test("並排對照預設收起並可用按鈕切換", async () => {
	const { show, byId } = openView();
	assert.equal(byId("compare").disabled, true);
	await show(FREEZE);

	assert.equal(byId("comparison").hidden, true);
	byId("compare").click();
	assert.equal(byId("comparison").hidden, false);
	assert.equal(byId("video-caption").hidden, false);
	assert.equal(byId("compare").getAttribute("aria-pressed"), "true");
	byId("compare").click();
	assert.equal(byId("comparison").hidden, true);
});

test("定格畫面標示影格、時間與核對結果", async () => {
	const { show, byId } = openView();

	await show(FREEZE);

	assert.match(
		byId("comparison-caption").textContent,
		/凍結前（定格）.*第 0 幀，0\.000 秒/,
	);
	assert.equal(byId("comparison-shot").findAll("canvas").length, 1);
	assert.match(byId("comparison-check").textContent, /畫面與影格編號相符/);
});

test("無法擷取或缺少影格時說明原因", async () => {
	const failed = openView({ canCapture: false });
	await failed.show(FREEZE);
	assert.match(
		failed.byId("comparison-shot").textContent,
		/瀏覽器無法擷取這一幀.*對照按鈕/,
	);

	const missing = openView();
	await missing.show({ ...FREEZE, start_frame: 0 });
	assert.match(missing.byId("comparison-shot").textContent, /沒有凍結前的畫面/);
});

test("改選缺少影格的事件時停止先前的擷取", async () => {
	const { show, capturer } = openView();
	await show(FREEZE);

	await show({ ...FREEZE, start_frame: 0 });

	assert.equal(capturer.stopCount, 1);
});

test("按對照按鈕時跳到對應的影格", async () => {
	const { show, shownFrames, byId } = openView();
	await show(FREEZE);
	const [before, inside] = byId("shots").findAll("button");

	inside.click();
	before.click();

	assert.deepEqual(shownFrames, [2, 0]);
});

test("對照按鈕標示目前所在的影格", async () => {
	const { view, show, byId } = openView();
	await show(FREEZE);

	view.markFrame(2);

	assert.deepEqual(
		byId("shots")
			.findAll("button")
			.slice(0, 2)
			.map((button) => button.getAttribute("aria-pressed")),
		["false", "true"],
	);
});

test("缺少影格的對照按鈕停用並說明原因", async () => {
	const { show, shownFrames, byId } = openView();
	await show(FREEZE);
	const after = byId("shots").findAll("button").at(-1);

	after.click();

	assert.equal(after.disabled, true);
	assert.match(after.title, /沒有恢復後的畫面/);
	assert.deepEqual(shownFrames, []);
});
