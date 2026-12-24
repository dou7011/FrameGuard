import assert from "node:assert/strict";
import test from "node:test";

import { PlayerControls } from "../../static/js/controls.js";
import { FramePlayer } from "../../static/js/player.js";
import { Timeline } from "../../static/js/timeline.js";
import { installPage } from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const TIMELINE = new Timeline(
	Array.from({ length: 300 }, (_, index) => index / 30),
	10,
);

async function openControls() {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const video = page.getElementById("video");
	const player = new FramePlayer(video);
	const controls = new PlayerControls({
		player,
		video,
		onError: (error) => {
			throw error;
		},
		isKeyboardActive: () => true,
	});
	const loading = player.load("blob:video");
	video.finishLoading();
	await loading;
	controls.open();
	const press = (key, target = page.body) => {
		const event = new Event("keydown", { cancelable: true });
		Object.assign(event, { key });
		Object.defineProperty(event, "target", { value: target });
		page.dispatchEvent(event);
		return event;
	};
	return { page, video, player, controls, press };
}

async function openAnalyzed() {
	const opened = await openControls();
	opened.controls.setTimeline(TIMELINE);
	opened.video.finishSeek();
	return opened;
}

test("重播中拖曳進度條時停在拖曳位置並取消舊的停止條件", async () => {
	const { page, video, player } = await openAnalyzed();
	await player.replay({ start_s: 5, end_s: 5 });
	video.finishSeek();
	video.playTo(100);
	const seek = page.getElementById("seek");

	seek.value = "30";
	seek.dispatchEvent(new Event("input"));
	video.finishSeek();
	assert.equal(player.state.frame, 30);
	assert.equal(video.paused, true);

	await player.togglePlay();
	video.playTo(250);
	assert.equal(video.paused, false);
});

test("方向鍵逐幀而空白鍵播放與暫停", async () => {
	const { video, player, press } = await openAnalyzed();
	player.goToFrame(100);
	video.finishSeek();

	press("ArrowRight");
	video.finishSeek();
	press("ArrowRight");
	video.finishSeek();
	press("ArrowLeft");
	video.finishSeek();
	assert.equal(player.state.frame, 101);

	press(" ");
	assert.equal(video.paused, false);
	press(" ");
	assert.equal(video.paused, true);
});

test("播放按鈕的名稱隨播放狀態改變", async () => {
	const { page, video, player } = await openAnalyzed();
	const toggle = page.getElementById("toggle-play");
	assert.equal(toggle.getAttribute("aria-label"), "播放");

	await player.togglePlay();
	assert.equal(video.paused, false);
	assert.equal(toggle.getAttribute("aria-label"), "暫停");
});

test("焦點在按鈕上時空白鍵留給按鈕", async () => {
	const { page, video, press } = await openAnalyzed();

	const event = press(" ", page.getElementById("start"));

	assert.equal(event.defaultPrevented, false);
	assert.equal(video.paused, true);
});

test("首尾影格停用對應的逐幀按鈕", async () => {
	const { page, video, player } = await openAnalyzed();
	const back = page.getElementById("step-back");
	const forward = page.getElementById("step-forward");

	player.goToFrame(0);
	video.finishSeek();
	assert.deepEqual([back.disabled, forward.disabled], [true, false]);

	player.goToFrame(299);
	video.finishSeek();
	assert.deepEqual([back.disabled, forward.disabled], [false, true]);
});

test("尚未分析時說明無法逐幀且可依時間拖曳", async () => {
	const { page, video } = await openControls();
	const seek = page.getElementById("seek");

	seek.value = "3";
	seek.dispatchEvent(new Event("input"));

	assert.equal(video.currentTime, 3);
	assert.equal(page.getElementById("step-forward").disabled, true);
	assert.match(page.getElementById("frame-check").textContent, /分析完成後/);
});
