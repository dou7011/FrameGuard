import assert from "node:assert/strict";
import test from "node:test";

import { SignalCharts } from "../../static/js/charts.js";
import { Timeline } from "../../static/js/timeline.js";
import { ChartDouble, installPage, readStyleVariables } from "./dom_double.js";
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
const MARKS = { deletions: [], freezes: [], undetermined: [] };

function openCharts(onSelectTime = () => {}) {
	const page = installPage({ createVideo: () => new VideoDouble() });
	const container = page.getElementById("charts-body");
	const charts = new SignalCharts({
		container,
		data: DATA,
		timeline: TIMELINE,
		marks: MARKS,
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
	assert.equal(scales.x.ticks.color, variables.get("--muted"));
});

test("點擊曲線回報對應時間", () => {
	const selected = [];
	const { created } = openCharts((timeS) => selected.push(timeS));

	created[0].config.options.onClick({ x: 2 }, [], created[0]);

	assert.deepEqual(selected, [0.2]);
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
