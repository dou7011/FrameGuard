import assert from "node:assert/strict";
import test from "node:test";

import { SignalCharts } from "../../static/js/charts.js";
import { METHOD_MARKS, METHOD_NAMES } from "../../static/js/labels.js";
import { Timeline } from "../../static/js/timeline.js";
import {
	ChartDouble,
	DocumentDouble,
	installPage,
	readStyleVariables,
} from "./dom_double.js";
import { VideoDouble } from "./video_double.js";

const TIMELINE = new Timeline([0, 0.1, 0.2], 0.3);
const DATA = {
	shared: {
		diff: [1, 2],
		ssim: [0.9, 0.8],
		thresholds: { diff: [5, null], ssim_loss: [0.25, null] },
	},
	methods: {
		farneback: { motion: [3, 4], thresholds: { motion: [6, 7] } },
		raft_small: { motion: [5, 6], thresholds: {} },
	},
};
const NO_MARKS = { deletions: [], freezes: [], undetermined: [] };

function openCharts({
	onSelectTime = () => {},
	marks = NO_MARKS,
	onCreate = () => {},
} = {}) {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const container = page.getElementById("charts-body");
	globalThis.Chart = class extends ChartDouble {
		constructor(canvas, config) {
			super(canvas, config);
			onCreate(canvas, container);
		}
	};
	const charts = new SignalCharts({
		container,
		data: DATA,
		timeline: TIMELINE,
		marks,
		onSelectTime,
	});
	return { container, charts, created: ChartDouble.created };
}

function findSeries(created, label) {
	return created
		.flatMap(({ config }) => config.data.datasets)
		.find((dataset) => dataset.label === label);
}

test("每組數值畫在後一幀的時間上並保留無法計算的門檻", () => {
	const { created } = openCharts();

	assert.deepEqual(findSeries(created, "平均絕對差").data, [
		{ x: 0.1, y: 1 },
		{ x: 0.2, y: 2 },
	]);
	assert.deepEqual(findSeries(created, "平均絕對差門檻").data, [
		{ x: 0.1, y: 5 },
		{ x: 0.2, y: null },
	]);
});

test("SSIM 門檻由結構變化換算", () => {
	const { created } = openCharts();

	assert.deepEqual(findSeries(created, "SSIM 門檻").data, [
		{ x: 0.1, y: 0.75 },
		{ x: 0.2, y: null },
	]);
});

test("曲線顏色取自樣式表", () => {
	const variables = readStyleVariables();
	const { created } = openCharts();
	const { scales } = created[0].config.options;

	assert.equal(
		findSeries(created, "Farneback").borderColor,
		variables.get("--farneback"),
	);
	assert.equal(
		findSeries(created, "RAFT Small 門檻").borderColor,
		variables.get("--raft-small"),
	);
	assert.equal(scales.y.ticks.color, variables.get("--muted"));
});

test("點擊曲線回報對應時間", () => {
	const selected = [];
	const { created } = openCharts({
		onSelectTime: (timeS) => selected.push(timeS),
	});

	created[0].config.options.onClick({ x: 2 }, [], created[0]);

	assert.deepEqual(selected, [0.2]);
});

test("按住滑鼠拖曳曲線時持續回報時間而單純移過不會", () => {
	const selected = [];
	const { created } = openCharts({
		onSelectTime: (timeS) => selected.push(timeS),
	});
	const { onHover } = created[0].config.options;

	onHover({ x: 1, native: { buttons: 0 } }, [], created[0]);
	onHover({ x: 2, native: { buttons: 1 } }, [], created[0]);

	assert.deepEqual(selected, [0.2]);
});

test("一次只顯示一張曲線並可用按鈕切換", () => {
	const { container } = openCharts();
	const figures = container.findAll("figure");
	const tabs = container.findAll("button");
	const listShown = () => figures.map(({ hidden }) => !hidden);

	assert.deepEqual(listShown(), [true, false, false]);

	tabs[2].click();

	assert.deepEqual(listShown(), [false, false, true]);
	assert.deepEqual(
		tabs.map((tab) => tab.getAttribute("aria-pressed")),
		["false", "false", "true"],
	);
});

test("建立每張曲線時只顯示該張以免互相擠壓而量錯寬度", () => {
	const shown = [];

	openCharts({
		onCreate: (_, parent) =>
			shown.push(parent.findAll("figure").map(({ hidden }) => !hidden)),
	});

	assert.deepEqual(shown, [
		[true, false, false],
		[false, true, false],
		[false, false, true],
	]);
});

test("曲線末端對齊播放位置的最後一幀", () => {
	const { created } = openCharts();

	assert.equal(
		created[0].config.options.scales.x.max,
		TIMELINE.startOf(TIMELINE.lastFrame),
	);
});

test("播放位置同步到每張曲線", () => {
	const { container, charts } = openCharts();

	charts.showPosition(0.2);

	const playheads = container
		.findAll("div")
		.filter(({ className }) => className === "playhead");
	assert.deepEqual(
		playheads.map(({ style }) => style.left),
		["2px", "2px", "2px"],
	);
});

test("疑似刪幀在每張曲線畫直線並標出對應的方法", () => {
	const { created } = openCharts({
		marks: {
			...NO_MARKS,
			deletions: [
				{ start_s: 1, methods: ["farneback"] },
				{ start_s: 10, methods: ["raft_small"] },
				{ start_s: 20, methods: ["raft_small"] },
				{ start_s: 21, methods: ["farneback"] },
			],
		},
	});

	for (const chart of created) {
		const { lines, texts } = chart.draw();
		assert.deepEqual(
			lines,
			[10, 100, 200, 210].map((x) => ({
				from: { x, y: 0 },
				to: { x, y: 100 },
			})),
		);
		assert.deepEqual(
			texts.map(({ text }) => text),
			["F", "R", "F、R"],
		);
	}
});

test("疑似凍結畫底色且無法判定的區間畫斜線", () => {
	const variables = readStyleVariables();
	const { created } = openCharts({
		marks: {
			...NO_MARKS,
			freezes: [{ start_s: 1, end_s: 3 }],
			undetermined: [{ start_s: 5, end_s: 6 }],
		},
	});

	const { fills, clips, lines } = created[0].draw();

	assert.deepEqual(fills, [
		{
			left: 10,
			top: 0,
			width: 20,
			height: 100,
			color: variables.get("--chart-freeze"),
		},
	]);
	assert.deepEqual(clips, [{ left: 50, top: 0, width: 10, height: 100 }]);
	assert.ok(lines.length > 0);
});

test("重新繪製曲線後播放位置線仍在目前時間", () => {
	const { container, charts, created } = openCharts();
	charts.showPosition(0.2);
	const [playhead] = container
		.findAll("div")
		.filter(({ className }) => className === "playhead");
	created[0].scales.x.getPixelForValue = (value) => value * 100;

	created[0].draw();

	assert.deepEqual(playhead.style, {
		left: "20px",
		top: "0px",
		height: "100px",
	});
});

test("頁面的圖例說明與曲線上的方法標記一致", () => {
	const page = new DocumentDouble({ createVideo: () => new VideoDouble() });
	const text = page.getElementById("details").textContent;

	for (const [method, mark] of Object.entries(METHOD_MARKS)) {
		assert.ok(text.includes(`${mark}：${METHOD_NAMES[method]}`));
	}
});

test("靠近曲線末端的方法標記改放在直線左側", () => {
	const { created } = openCharts({
		marks: {
			...NO_MARKS,
			deletions: [{ start_s: 97, methods: ["farneback", "raft_small"] }],
		},
	});
	const [chart] = created;

	const {
		texts: [label],
		lines: [line],
	} = chart.draw();

	assert.equal(label.text, "F、R");
	const { width } = chart.ctx.measureText(label.text);
	assert.ok(label.x + width < line.from.x);
});

test("末端相鄰的標記合併而不互相遮住", () => {
	const { created } = openCharts({
		marks: {
			...NO_MARKS,
			deletions: [
				{ start_s: 95, methods: ["farneback"] },
				{ start_s: 99.5, methods: ["raft_small"] },
			],
		},
	});

	assert.deepEqual(
		created[0].draw().texts.map(({ text }) => text),
		["F、R"],
	);
});

test("曲線顯示以秒為單位的時間刻度", () => {
	const { created } = openCharts();

	for (const { config } of created) {
		const { display, ticks } = config.options.scales.x;
		assert.notEqual(display, false);
		assert.equal(ticks.callback(12), "12 秒");
		assert.equal(ticks.callback(119.967), "120 秒");
		assert.equal(ticks.callback(0.25), "0.25 秒");
	}
});

test("每張曲線直接寫出數值高低的意思", () => {
	const { container } = openCharts();

	assert.deepEqual(
		container
			.findAll("figcaption")
			.map(({ textContent }) =>
				[
					"越高移動越大",
					"0～255 灰階，越高變化越大",
					"1 為完全相同，低於門檻表示結構突變",
				].filter((meaning) => textContent.includes(meaning)),
			),
		[
			["越高移動越大"],
			["0～255 灰階，越高變化越大"],
			["1 為完全相同，低於門檻表示結構突變"],
		],
	);
});
