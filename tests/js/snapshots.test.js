import assert from "node:assert/strict";
import test from "node:test";

import { FrameCheck } from "../../static/js/player.js";
import { FrameCapturer } from "../../static/js/snapshots.js";
import { Timeline } from "../../static/js/timeline.js";
import { installPage, settle } from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const TIMELINE = new Timeline(
	Array.from({ length: 300 }, (_, index) => index / 30),
	10,
);

async function openCapturer({ originS = 0 } = {}) {
	const page = installPage({ createVideo: () => new VideoDouble({ originS }) });
	const capturer = new FrameCapturer("blob:video", TIMELINE, originS);
	const [video] = page.createdVideos;
	video.dispatchEvent(new Event("loadeddata"));
	await settle();
	return { page, video, capturer };
}

async function finishSeeks(video) {
	while (video.seeking) {
		video.finishSeek();
		await settle();
	}
}

test("截圖保留原始影片的完整解析度", async () => {
	const { video, capturer } = await openCapturer();
	const captured = [];

	const capturing = capturer.capture(4, ({ canvas }) => captured.push(canvas));
	await settle();
	await finishSeeks(video);
	await capturing;

	assert.deepEqual(
		captured.map(({ width, height }) => [width, height]),
		[[1920, 1080]],
	);
	assert.equal(captured[0].drawings.length, 1);
});

test("改選事件時不再回報舊事件的截圖", async () => {
	const { video, capturer } = await openCapturer();
	const captured = [];

	const first = capturer.capture(4, () => captured.push("舊"));
	await settle();
	const second = capturer.capture(200, () => captured.push("新"));
	await settle();
	await finishSeeks(video);
	await Promise.all([first, second]);

	assert.deepEqual(captured, ["新"]);
});

test("無法播放時回報擷取失敗", async () => {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const capturer = new FrameCapturer("blob:broken", TIMELINE, 0);
	page.createdVideos[0].dispatchEvent(new Event("error"));
	const captured = [];

	await capturer.capture(4, (shot) => captured.push(shot));

	assert.deepEqual(captured, [null]);
});

for (const originS of [0, 0.5]) {
	test(`載入時沒有影格回報但已知起始時間為 ${originS} 秒時仍可核對`, async () => {
		const { video, capturer } = await openCapturer({ originS });
		const checks = [];

		const capturing = capturer.capture(100, ({ check }) => checks.push(check));
		await settle();
		await finishSeeks(video);
		await capturing;

		assert.deepEqual(checks, [FrameCheck.EXACT]);
		assert.ok(video.currentTime > originS + 100 / 30);
		assert.ok(video.currentTime < originS + 101 / 30);
	});
}

test("畫面稍後才呈現時補上核對結果", async (context) => {
	const { video, capturer } = await openCapturer();
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const checks = [];

	const capturing = capturer.capture(100, ({ check }) => checks.push(check));
	await settle();
	video.finishSeek(null);
	context.mock.timers.tick(1000);
	await capturing;
	assert.deepEqual(checks, [FrameCheck.INEXACT]);

	video.present(100);
	video.present(100);

	assert.deepEqual(checks, [FrameCheck.INEXACT, FrameCheck.EXACT]);
});

test("停止擷取後不再補上核對結果", async (context) => {
	const { video, capturer } = await openCapturer();
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const checks = [];
	const capturing = capturer.capture(100, ({ check }) => checks.push(check));
	await settle();
	video.finishSeek(null);
	context.mock.timers.tick(1000);
	await capturing;

	capturer.stop();
	video.present(100);

	assert.deepEqual(checks, [FrameCheck.INEXACT]);
});

test("關閉後移除擷取用的影片", async () => {
	const { video, capturer } = await openCapturer();

	capturer.close();

	assert.equal(video.parent, null);
	assert.equal(video.src, "");
});

test("擷取用影片中途無法解碼時回報擷取失敗", async () => {
	const { video, capturer } = await openCapturer();
	const captured = [];
	const capturing = capturer.capture(4, (shot) => captured.push(shot));
	await settle();

	video.dispatchEvent(new Event("error"));
	await capturing;
	await capturer.capture(5, (shot) => captured.push(shot));

	assert.deepEqual(captured, [null, null]);
});

test("處理截圖時的錯誤交由呼叫端處理", async () => {
	const { video, capturer } = await openCapturer();
	const failure = new Error("draw");

	const capturing = capturer.capture(4, () => {
		throw failure;
	});
	await settle();
	const rejected = assert.rejects(capturing, failure);
	await finishSeeks(video);

	await rejected;
});
