import { Method } from "./contract.js";
import { create } from "./dom.js";
import { formatNumber, formatSeconds } from "./labels.js";

const COLOR_VARIABLES = Object.freeze({
	shared: "--chart-shared",
	[Method.FARNEBACK]: "--farneback",
	[Method.RAFT_SMALL]: "--raft-small",
	surface: "--surface",
	ink: "--ink",
	muted: "--muted",
	grid: "--chart-grid",
	freeze: "--chart-freeze",
	hatch: "--chart-hatch",
});
const METHOD_MARKS = Object.freeze({
	[Method.FARNEBACK]: "F",
	[Method.RAFT_SMALL]: "R",
});
const Y_AXIS_WIDTH = 64;
const LABEL_HEIGHT = 15;
const LABEL_GAP = 40;
const HATCH_SPACING = 8;

function readColors() {
	const styles = getComputedStyle(document.documentElement);
	return Object.fromEntries(
		Object.entries(COLOR_VARIABLES).map(([name, variable]) => [
			name,
			styles.getPropertyValue(variable).trim(),
		]),
	);
}

function toDataset({ label, values, color, isThreshold }, timeline) {
	return {
		label,
		data: values.map((y, index) => ({ x: timeline.startOf(index + 1), y })),
		borderColor: color,
		backgroundColor: color,
		borderWidth: isThreshold ? 1 : 1.5,
		borderDash: isThreshold ? [5, 4] : [],
	};
}

function pairLines({ labels, values, thresholds = [], color }) {
	const [label, thresholdLabel] = labels;
	return [
		{ label, values, color, isThreshold: false },
		{ label: thresholdLabel, values: thresholds, color, isThreshold: true },
	];
}

function describeCharts({ shared, methods }, colors) {
	const { diff, ssim_loss: ssimLoss = [] } = shared.thresholds;
	const describeMotion = (method, label) =>
		pairLines({
			labels: [label, `${label} 門檻`],
			values: methods[method].motion,
			thresholds: methods[method].thresholds.motion,
			color: colors[method],
		});
	return [
		{
			title: "平均絕對差（0～255 灰階，越高變化越大）",
			lines: pairLines({
				labels: ["平均絕對差", "平均絕對差門檻"],
				values: shared.diff,
				thresholds: diff,
				color: colors.shared,
			}),
		},
		{
			title: "SSIM（1 為完全相同，低於門檻表示結構突變）",
			lines: pairLines({
				labels: ["SSIM", "SSIM 門檻"],
				values: shared.ssim,
				thresholds: ssimLoss.map((value) =>
					value === null ? null : 1 - value,
				),
				color: colors.shared,
			}),
		},
		{
			title: "光流位移（兩種方法，越高移動越大）",
			lines: [
				...describeMotion(Method.FARNEBACK, "Farneback"),
				...describeMotion(Method.RAFT_SMALL, "RAFT Small"),
			],
		},
	];
}

function drawHatch({ ctx: context, chartArea: { top, bottom } }, left, right) {
	const height = bottom - top;
	context.save();
	context.beginPath();
	context.rect(left, top, right - left, height);
	context.clip();
	context.beginPath();
	for (let x = left - height; x < right; x += HATCH_SPACING) {
		context.moveTo(x, bottom);
		context.lineTo(x + height, top);
	}
	context.stroke();
	context.restore();
}

function groupLabels(deletions, axis) {
	const groups = [];
	for (const { start_s, methods } of deletions) {
		const x = axis.getPixelForValue(start_s);
		const latest = groups.at(-1);
		if (latest && x - latest.x < LABEL_GAP) {
			for (const method of methods) {
				latest.methods.add(method);
			}
		} else {
			groups.push({ x, methods: new Set(methods) });
		}
	}
	return groups.map(({ x, methods }) => ({
		x,
		text: Object.values(Method)
			.filter((method) => methods.has(method))
			.map((method) => METHOD_MARKS[method])
			.join("、"),
	}));
}

function createMarkers({ deletions, freezes, undetermined }, colors) {
	return {
		id: "eventMarkers",
		beforeDatasetsDraw(chart) {
			const { ctx: context, chartArea, scales } = chart;
			context.save();
			context.strokeStyle = colors.hatch;
			for (const { start_s, end_s } of undetermined) {
				drawHatch(
					chart,
					scales.x.getPixelForValue(start_s),
					scales.x.getPixelForValue(end_s),
				);
			}
			context.fillStyle = colors.freeze;
			for (const { start_s, end_s } of freezes) {
				const left = scales.x.getPixelForValue(start_s);
				const width = scales.x.getPixelForValue(end_s) - left;
				context.fillRect(
					left,
					chartArea.top,
					width,
					chartArea.bottom - chartArea.top,
				);
			}
			context.restore();
		},
		afterDatasetsDraw({ ctx: context, chartArea, scales }) {
			context.save();
			context.strokeStyle = colors.ink;
			context.lineWidth = 1;
			context.font = "12px system-ui, sans-serif";
			context.textAlign = "left";
			for (const { start_s } of deletions) {
				const x = scales.x.getPixelForValue(start_s);
				context.beginPath();
				context.moveTo(x, chartArea.top);
				context.lineTo(x, chartArea.bottom);
				context.stroke();
			}
			for (const { x, text } of groupLabels(deletions, scales.x)) {
				const { width } = context.measureText(text);
				context.fillStyle = colors.surface;
				context.fillRect(x + 2, chartArea.top + 1, width + 4, LABEL_HEIGHT);
				context.fillStyle = colors.ink;
				context.fillText(text, x + 4, chartArea.top + LABEL_HEIGHT - 3);
			}
			context.restore();
		},
	};
}

function createOptions({ timeline, colors, onSelectTime }) {
	return {
		animation: false,
		parsing: false,
		normalized: true,
		maintainAspectRatio: false,
		layout: { padding: { top: 4, right: 12 } },
		interaction: { mode: "index", intersect: false },
		elements: { point: { radius: 0, hoverRadius: 4 }, line: { tension: 0 } },
		onClick: (event, _, chart) => {
			onSelectTime(chart.scales.x.getValueForPixel(event.x));
		},
		scales: {
			x: {
				type: "linear",
				min: 0,
				max: timeline.durationS,
				title: { display: true, text: "時間（秒）", color: colors.muted },
				ticks: { color: colors.muted },
				grid: { display: false },
			},
			y: {
				afterFit: (axis) => {
					axis.width = Y_AXIS_WIDTH;
				},
				ticks: { color: colors.muted, maxTicksLimit: 5 },
				grid: { color: colors.grid },
			},
		},
		plugins: {
			legend: {
				align: "start",
				labels: {
					color: colors.ink,
					usePointStyle: true,
					pointStyle: "line",
					padding: 18,
				},
			},
			tooltip: {
				callbacks: {
					title: ([item]) =>
						item
							? `第 ${item.dataIndex + 1} 幀・${formatSeconds(item.parsed.x)}`
							: "",
					label: ({ dataset, parsed }) =>
						`${dataset.label}：${formatNumber(parsed.y)}`,
				},
			},
		},
	};
}

export class SignalCharts {
	#charts;
	#timeS = 0;

	constructor({ container, data, timeline, marks, onSelectTime }) {
		const colors = readColors();
		const views = describeCharts(data, colors).map(({ title, lines }) => {
			const canvas = create("canvas", { role: "img", "aria-label": title });
			const playhead = create("div", { className: "playhead" });
			const figure = create(
				"figure",
				{ className: "chart" },
				create("figcaption", {}, title),
				create("div", { className: "chart-frame" }, canvas, playhead),
			);
			const datasets = lines.map((line) => toDataset(line, timeline));
			return { figure, canvas, playhead, datasets };
		});
		container.replaceChildren(...views.map(({ figure }) => figure));
		this.#charts = views.map(({ canvas, playhead, datasets }) => ({
			playhead,
			chart: new globalThis.Chart(canvas, {
				type: "line",
				data: { datasets },
				options: createOptions({ timeline, colors, onSelectTime }),
				plugins: [
					createMarkers(marks, colors),
					{
						id: "playhead",
						afterDraw: (chart) => this.#placePlayhead(chart, playhead),
					},
				],
			}),
		}));
	}

	showPosition(timeS) {
		this.#timeS = timeS;
		for (const { chart, playhead } of this.#charts) {
			this.#placePlayhead(chart, playhead);
		}
	}

	#placePlayhead({ chartArea: { top, bottom }, scales }, playhead) {
		playhead.style.left = `${scales.x.getPixelForValue(this.#timeS)}px`;
		playhead.style.top = `${top}px`;
		playhead.style.height = `${bottom - top}px`;
	}

	destroy() {
		for (const { chart } of this.#charts) {
			chart.destroy();
		}
		this.#charts = [];
	}
}
