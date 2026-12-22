import assert from "node:assert/strict";
import test from "node:test";

import { FrameCapturer } from "../../static/js/snapshots.js";
import { Timeline } from "../../static/js/timeline.js";
import { installPage, settle } from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const TIMELINE = new Timeline(
	Array.from({ length: 300 }, (_, index) => index / 30),
	10,
);

async function openCapturer() {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const capturer = new FrameCapturer("blob:video", TIMELINE);
	const [video] = page.createdVideos;
	video.finishLoading();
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

	const capturing = capturer.capture([4, 5], (frame, shot) =>
		captured.push([frame, shot.canvas]),
	);
	await settle();
	await finishSeeks(video);
	await capturing;

	assert.deepEqual(
		captured.map(([frame, { width, height }]) => [frame, width, height]),
		[
			[4, 1920, 1080],
			[5, 1920, 1080],
		],
	);
	assert.equal(captured[0][1].drawings.length, 1);
});

test("改選事件時不再回報舊事件的截圖", async () => {
	const { video, capturer } = await openCapturer();
	const captured = [];

	const first = capturer.capture([4, 5], () => captured.push("舊"));
	await settle();
	const second = capturer.capture([200], (frame) => captured.push(frame));
	await settle();
	await finishSeeks(video);
	await Promise.all([first, second]);

	assert.deepEqual(captured, [200]);
});

test("無法播放時逐幀回報擷取失敗", async () => {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const capturer = new FrameCapturer("blob:broken", TIMELINE);
	page.createdVideos[0].dispatchEvent(new Event("error"));
	const captured = [];

	await capturer.capture([4], (frame, shot) => captured.push([frame, shot]));

	assert.deepEqual(captured, [[4, null]]);
});

test("關閉後移除擷取用的影片", async () => {
	const { video, capturer } = await openCapturer();

	capturer.close();

	assert.equal(video.parent, null);
	assert.equal(video.src, "");
});
