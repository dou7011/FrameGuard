import assert from "node:assert/strict";
import test from "node:test";

import { Timeline } from "../../static/js/timeline.js";

function makeTimeline(frameCount, rate) {
	const ptsS = Array.from({ length: frameCount }, (_, index) => index / rate);
	return new Timeline(ptsS, frameCount / rate);
}

for (const rate of [25, 30, 30000 / 1001]) {
	test(`${rate.toFixed(2)} FPS 的每一幀都定位到自己的顯示區間內部`, () => {
		const timeline = makeTimeline(300, rate);

		for (let frame = 0; frame < 300; frame += 1) {
			const timeS = timeline.seekTime(frame);
			assert.ok(timeS > frame / rate && timeS < (frame + 1) / rate);
			assert.equal(timeline.frameAt(timeS), frame);
		}
	});
}

test("時間落在影格起點時屬於該影格", () => {
	const timeline = makeTimeline(300, 30);

	assert.equal(timeline.frameAt(5 - 3), 60);
	assert.equal(timeline.frameAt(1.033333), 31);
});

test("時間超出影片範圍時限制在首尾影格", () => {
	const timeline = makeTimeline(30, 30);

	assert.equal(timeline.frameAt(-1), 0);
	assert.equal(timeline.frameAt(99), 29);
	assert.equal(timeline.clampFrame(-5), 0);
	assert.equal(timeline.clampFrame(30), 29);
});

test("瀏覽器回報的微秒誤差仍對應到最接近的影格", () => {
	const timeline = makeTimeline(300, 30000 / 1001);

	assert.equal(timeline.nearestFrame(30 * (1001 / 30000) - 0.000001), 30);
	assert.equal(timeline.nearestFrame(30 * (1001 / 30000) + 0.000001), 30);
	assert.equal(timeline.nearestFrame(99), 299);
});

test("影片中段的事件重播前後各三秒", () => {
	const timeline = makeTimeline(300, 30);

	assert.deepEqual(timeline.replayRange({ start_s: 5, end_s: 5.5 }), {
		startFrame: 60,
		endFrame: 255,
	});
});

test("靠近首尾的事件重播範圍不超出影片", () => {
	const timeline = makeTimeline(150, 30);

	assert.deepEqual(timeline.replayRange({ start_s: 1, end_s: 4 }), {
		startFrame: 0,
		endFrame: 149,
	});
});
