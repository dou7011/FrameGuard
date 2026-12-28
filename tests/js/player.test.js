import assert from "node:assert/strict";
import test from "node:test";

import {
	FrameCheck,
	FramePlayer,
	LoadOutcome,
} from "../../static/js/player.js";
import { Timeline } from "../../static/js/timeline.js";
import { VideoDouble } from "./video_double.js";

const FRAME_COUNT = 300;
const RATE = 30;

async function makePlayer(options) {
	const video = new VideoDouble(options);
	const player = new FramePlayer(video);
	const loading = player.load("blob:video");
	video.finishLoading();
	assert.equal(await loading, LoadOutcome.PLAYABLE);
	player.setTimeline(
		new Timeline(
			Array.from({ length: FRAME_COUNT }, (_, index) => index / RATE),
			FRAME_COUNT / RATE,
		),
	);
	video.finishSeek();
	return { video, player };
}

function goTo({ video, player }, frame) {
	player.goToFrame(frame);
	video.finishSeek();
}

test("無法解碼的檔案回報不可播放", async () => {
	const video = new VideoDouble();
	const loading = new FramePlayer(video).load("blob:broken");

	video.dispatchEvent(new Event("error"));

	assert.equal(await loading, LoadOutcome.UNPLAYABLE);
});

test("只有聲音的檔案回報不可播放", async () => {
	const video = new VideoDouble();
	video.videoWidth = 0;
	const loading = new FramePlayer(video).load("blob:audio");

	video.finishLoading();

	assert.equal(await loading, LoadOutcome.UNPLAYABLE);
});

test("載入途中改選其他檔案時舊的載入結果作廢", async () => {
	const video = new VideoDouble();
	const player = new FramePlayer(video);
	const first = player.load("blob:first");
	const second = player.load("blob:second");

	video.finishLoading();

	assert.equal(await first, LoadOutcome.SUPERSEDED);
	assert.equal(await second, LoadOutcome.PLAYABLE);
});

test("下一幀與上一幀各移動一幀並核對呈現畫面", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 100);

	player.step(1);
	assert.equal(player.state.check, FrameCheck.PENDING);
	video.finishSeek();
	assert.equal(player.state.frame, 101);
	assert.equal(player.state.check, FrameCheck.EXACT);

	player.step(-1);
	video.finishSeek();
	assert.equal(player.state.frame, 100);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("影片起始時間不為零時仍定位到正確影格", async () => {
	const { video, player } = await makePlayer({ originS: 0.5 });

	goTo({ video, player }, 100);

	assert.ok(video.currentTime > 0.5 + 100 / RATE);
	assert.ok(video.currentTime < 0.5 + 101 / RATE);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("快速連按時以最後目標為準", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 100);

	for (let count = 0; count < 5; count += 1) {
		player.step(1);
	}
	video.finishSeek();

	assert.equal(player.state.frame, 105);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("在首尾影格繼續逐幀不會越界", async () => {
	const { video, player } = await makePlayer();

	goTo({ video, player }, 0);
	player.step(-1);
	video.finishSeek();
	assert.equal(player.state.frame, 0);
	assert.equal(player.state.canStepBack, false);
	assert.equal(player.state.canStepForward, true);

	goTo({ video, player }, FRAME_COUNT - 1);
	player.step(1);
	video.finishSeek();
	assert.equal(player.state.frame, FRAME_COUNT - 1);
	assert.equal(player.state.canStepBack, true);
	assert.equal(player.state.canStepForward, false);
});

test("呈現的影格與目標不同時標示無法確認", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const { video, player } = await makePlayer();

	player.goToFrame(100);
	video.finishSeek(99);
	context.mock.timers.tick(1000);

	assert.equal(player.state.check, FrameCheck.INEXACT);
});

test("瀏覽器沒有回報呈現影格時標示無法確認", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const { video, player } = await makePlayer();

	player.goToFrame(100);
	video.finishSeek(null);
	assert.equal(player.state.check, FrameCheck.PENDING);
	context.mock.timers.tick(1000);
	assert.equal(player.state.check, FrameCheck.INEXACT);

	video.present(100);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("瀏覽器不支援影格回報時不宣稱精確", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const video = new VideoDouble();
	video.requestVideoFrameCallback = undefined;
	const player = new FramePlayer(video);
	const loading = player.load("blob:video");
	video.finishLoading();
	await loading;
	player.setTimeline(new Timeline([0, 0.1, 0.2], 0.3));

	player.goToFrame(1);
	video.finishSeek();
	context.mock.timers.tick(1000);

	assert.equal(player.state.check, FrameCheck.INEXACT);
});

test("重播從事件前三秒開始並在後三秒停止", async () => {
	const { video, player } = await makePlayer();

	await player.replay({ start_s: 5, end_s: 5 });
	assert.equal(video.paused, false);
	video.finishSeek();
	assert.equal(player.state.frame, 60);
	assert.equal(player.state.isReplaying, true);

	video.playTo(239);
	assert.equal(video.paused, false);
	video.playTo(240);
	assert.equal(video.paused, true);
	video.finishSeek();
	assert.equal(player.state.frame, 240);
	assert.equal(player.state.isReplaying, false);
});

test("從較後面的位置重播時不會因舊畫面提早停止", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 290);

	await player.replay({ start_s: 5, end_s: 5 });
	video.present(290);

	assert.equal(video.paused, false);
});

test("畫面回報中斷時重播仍依播放時間停止", async () => {
	const { video, player } = await makePlayer();
	await player.replay({ start_s: 5, end_s: 5 });
	video.finishSeek();

	video.position = 8.2;
	video.dispatchEvent(new Event("timeupdate"));

	assert.equal(video.paused, true);
	video.finishSeek();
	assert.equal(player.state.frame, 240);
});

test("重播中快速連按下一幀後停在最後目標且不再自動停止", async () => {
	const { video, player } = await makePlayer();
	await player.replay({ start_s: 5, end_s: 5 });
	video.finishSeek();
	video.playTo(100);

	for (let count = 0; count < 5; count += 1) {
		player.step(1);
	}
	video.finishSeek();
	assert.equal(player.state.frame, 105);
	assert.equal(player.state.isReplaying, false);

	await player.togglePlay();
	video.playTo(260);
	assert.equal(video.paused, false);
});

test("重播中跳到其他影格時取消舊的停止條件", async () => {
	const { video, player } = await makePlayer();
	await player.replay({ start_s: 5, end_s: 5 });
	video.finishSeek();

	goTo({ video, player }, 200);
	assert.equal(player.state.frame, 200);
	assert.equal(video.paused, true);

	await player.togglePlay();
	video.playTo(250);
	assert.equal(video.paused, false);
});

test("重播中改重播另一事件時只在新事件的終點停止", async () => {
	const { video, player } = await makePlayer();
	await player.replay({ start_s: 2, end_s: 2 });
	video.finishSeek();
	video.playTo(100);

	await player.replay({ start_s: 6, end_s: 6 });
	video.finishSeek();
	assert.equal(player.state.frame, 90);

	video.playTo(160);
	assert.equal(video.paused, false);
	video.playTo(270);
	assert.equal(video.paused, true);
	video.finishSeek();
	assert.equal(player.state.frame, 270);
});

test("重播中暫停後繼續播放仍在事件後三秒停止", async () => {
	const { video, player } = await makePlayer();
	await player.replay({ start_s: 5, end_s: 5 });
	video.finishSeek();
	video.playTo(100);

	await player.togglePlay();
	video.finishSeek();
	assert.equal(player.state.frame, 100);
	await player.togglePlay();
	video.playTo(239);
	assert.equal(video.paused, false);
	video.playTo(240);

	assert.equal(video.paused, true);
});

test("重播暫停後逐幀再播放時不受舊的停止條件影響", async () => {
	const { video, player } = await makePlayer();
	await player.replay({ start_s: 5, end_s: 5 });
	video.finishSeek();
	video.playTo(100);
	await player.togglePlay();
	video.finishSeek();

	player.step(1);
	video.finishSeek();
	await player.togglePlay();
	video.playTo(250);

	assert.equal(video.paused, false);
});

test("重播剛開始就按下一幀時從重播起點起算", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 290);

	await player.replay({ start_s: 5, end_s: 5 });
	video.present(290);
	player.step(1);
	video.finishSeek();

	assert.equal(player.state.frame, 61);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("暫停後顯示的影格編號重新核對", async () => {
	const { video, player } = await makePlayer();
	await player.togglePlay();
	video.playTo(50);

	await player.togglePlay();
	video.finishSeek();

	assert.equal(player.state.frame, 50);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("無法確認的影格播放後立刻暫停仍標示無法確認", async (context) => {
	const { video, player } = await makePlayer();
	context.mock.timers.enable({ apis: ["setTimeout"] });
	player.goToFrame(50);
	video.finishSeek(null);
	context.mock.timers.tick(1000);
	assert.equal(player.state.check, FrameCheck.INEXACT);

	await player.togglePlay();
	video.position = 50.9 / RATE;
	await player.togglePlay();
	video.finishSeek(null);
	context.mock.timers.tick(1000);

	assert.equal(player.state.frame, 50);
	assert.equal(player.state.check, FrameCheck.INEXACT);
});

test("已核對的影格播放後在同一幀暫停仍標示相符", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);

	await player.togglePlay();
	video.position = 50.9 / RATE;
	await player.togglePlay();
	video.finishSeek(null);

	assert.equal(player.state.frame, 50);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("播放中沒有影格回報時位置跟著播放時間前進", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);

	await player.togglePlay();
	video.position = 80.5 / RATE;
	video.dispatchEvent(new Event("timeupdate"));

	assert.equal(player.state.frame, 80);
	assert.equal(player.state.timeS, 80 / RATE);
});

test("離開已核對的影格後再跳回仍要重新核對", async (context) => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);
	context.mock.timers.enable({ apis: ["setTimeout"] });

	player.goToFrame(90);
	video.finishSeek(null);
	player.goToFrame(50);
	video.finishSeek(null);
	context.mock.timers.tick(1000);

	assert.equal(player.state.check, FrameCheck.INEXACT);
});

test("播放離開已核對的影格後再跳回仍要重新核對", async (context) => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);
	context.mock.timers.enable({ apis: ["setTimeout"] });

	await player.togglePlay();
	video.position = 80.5 / RATE;
	player.goToFrame(50);
	video.finishSeek(null);
	context.mock.timers.tick(1000);

	assert.equal(player.state.check, FrameCheck.INEXACT);
});

test("畫面還沒離開就按回已核對的影格時維持相符", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);

	player.step(1);
	player.step(-1);
	video.finishSeek(null);

	assert.equal(player.state.frame, 50);
	assert.equal(player.state.check, FrameCheck.EXACT);
});

test("播放中影格回報中斷時位置改跟著播放時間前進", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);

	await player.togglePlay();
	video.playTo(60);
	video.position = 120.5 / RATE;
	video.dispatchEvent(new Event("timeupdate"));

	assert.equal(player.state.frame, 120);
});

test("播放中影格回報稍有延遲時顯示最後回報的影格", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, 50);

	await player.togglePlay();
	video.playTo(60);
	video.position = 62.5 / RATE;

	assert.equal(player.state.frame, 60);
});

test("停在最後一幀時按播放會從頭開始", async () => {
	const { video, player } = await makePlayer();
	goTo({ video, player }, FRAME_COUNT - 1);

	await player.togglePlay();

	assert.ok(video.currentTime < 1 / RATE);
	assert.equal(video.paused, false);
});

test("沒有時間軸時可播放但不能逐幀", async () => {
	const video = new VideoDouble();
	const player = new FramePlayer(video);
	const loading = player.load("blob:video");
	video.finishLoading();
	await loading;

	player.step(1);
	assert.deepEqual(video.seeks, []);
	assert.equal(player.state.frame, null);
	assert.equal(player.state.canStepForward, false);

	player.goToTime(3);
	assert.equal(video.currentTime, 3);
	await player.togglePlay();
	assert.equal(video.paused, false);
});

test("卸載後不再處理舊影片的畫面", async () => {
	const { video, player } = await makePlayer();
	const [staleCallback] = video.callbacks.values();

	player.unload();
	staleCallback(0, { mediaTime: 1 });

	assert.equal(video.src, "");
	assert.equal(player.state.frame, null);
	assert.equal(video.callbacks.size, 0);
});

test("播放請求被暫停中斷時不視為錯誤", async () => {
	const { video, player } = await makePlayer();
	video.play = async () => {
		throw new DOMException("interrupted", "AbortError");
	};

	await assert.doesNotReject(player.togglePlay());
});

test("第一個畫面呈現後才回報可播放", async () => {
	const video = new VideoDouble();
	let outcome = null;
	const loading = new FramePlayer(video).load("blob:video");
	loading.then((value) => {
		outcome = value;
	});

	video.dispatchEvent(new Event("loadeddata"));
	await new Promise(setImmediate);
	assert.equal(outcome, null);

	video.present(0);
	assert.equal(await loading, LoadOutcome.PLAYABLE);
});

test("第一個畫面一直沒有呈現時可播放但不宣稱精確", async (context) => {
	context.mock.timers.enable({ apis: ["setTimeout"] });
	const video = new VideoDouble();
	const player = new FramePlayer(video);
	const loading = player.load("blob:video");
	video.dispatchEvent(new Event("loadeddata"));
	context.mock.timers.tick(10000);
	assert.equal(await loading, LoadOutcome.PLAYABLE);
	player.setTimeline(new Timeline([0, 1, 2], 3));

	player.goToFrame(2);
	video.finishSeek(60);
	context.mock.timers.tick(1000);

	assert.equal(player.state.check, FrameCheck.INEXACT);
});

test("載入後影片無法繼續解碼時回報並停止核對", async () => {
	const { video, player } = await makePlayer();
	let failureCount = 0;
	player.addEventListener("failed", () => {
		failureCount += 1;
	});
	player.goToFrame(100);

	video.dispatchEvent(new Event("error"));

	assert.equal(failureCount, 1);
	assert.equal(player.state.check, FrameCheck.INEXACT);
	assert.equal(player.state.isReplaying, false);
});

test("載入期間與卸載後的錯誤不當成播放中途失敗", async () => {
	const video = new VideoDouble();
	const player = new FramePlayer(video);
	let failureCount = 0;
	player.addEventListener("failed", () => {
		failureCount += 1;
	});
	const loading = player.load("blob:broken");
	video.dispatchEvent(new Event("error"));
	assert.equal(await loading, LoadOutcome.UNPLAYABLE);

	player.unload();
	video.dispatchEvent(new Event("error"));

	assert.equal(failureCount, 0);
});

test("影片無法解碼後逐幀不停在定位中", async () => {
	const { video, player } = await makePlayer();
	video.dispatchEvent(new Event("error"));

	player.step(1);

	assert.equal(player.state.check, FrameCheck.INEXACT);
	assert.equal(player.hasFailed, true);
});

test("重新載入影片後恢復核對", async () => {
	const { video, player } = await makePlayer();
	video.dispatchEvent(new Event("error"));

	const loading = player.load("blob:other");
	video.finishLoading();
	await loading;
	player.setTimeline(new Timeline([0, 1 / 30, 2 / 30], 0.1));

	assert.equal(player.hasFailed, false);
	assert.equal(player.state.check, FrameCheck.PENDING);
});
