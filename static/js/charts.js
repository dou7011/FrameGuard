import { Method } from "./contract.js";
import { create } from "./dom.js";
import {
	formatNumber,
	formatSeconds,
	METHOD_MARKS,
	METHOD_NAMES,
} from "./labels.js";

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
	deletion: "--chart-deletion",
});
const PRIMARY_BUTTON = 1;
const DELETION_WIDTH = 8;
const LABEL_HEIGHT = 15;
const LABEL_SLOT_WIDTH = 40;
const TIME_DIGITS = 3;
const HATCH_SPACING = 8;
const AXIS_FONT_SIZE = 11;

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
	const describeMotion = (method) =>
		pairLines({
			labels: [METHOD_NAMES[method], `${METHOD_NAMES[method]} 門檻`],
			values: methods[method].motion,
			thresholds: methods[method].thresholds.motion,
			color: colors[method],
		});
	return [
		{
			name: "光流位移",
			meaning: "越高移動越大",
			lines: Object.values(Method).flatMap(describeMotion),
		},
		{
			name: "平均絕對差",
			meaning: "0～255 灰階，越高變化越大",
			lines: pairLines({
				labels: ["平均絕對差", "平均絕對差門檻"],
				values: shared.diff,
				thresholds: diff,
				color: colors.shared,
			}),
		},
		{
			name: "SSIM",
			meaning: "1 為完全相同，低於門檻表示結構突變",
			lines: pairLines({
				labels: ["SSIM", "SSIM 門檻"],
				values: shared.ssim,
				thresholds: ssimLoss.map((value) =>
					value === null ? null : 1 - value,
				),
				color: colors.shared,
			}),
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
		const hasRoomOnRight = x + LABEL_SLOT_WIDTH <= axis.right;
		const left = hasRoomOnRight ? x : x - LABEL_SLOT_WIDTH;
		const latest = groups.at(-1);
		if (latest && left - latest.left < LABEL_SLOT_WIDTH) {
			for (const method of methods) {
				latest.methods.add(method);
			}
		} else {
			groups.push({ left, methods: new Set(methods) });
		}
	}
	return groups.map(({ left, methods }) => ({
		left,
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
			context.strokeStyle = colors.deletion;
			context.lineWidth = DELETION_WIDTH;
			for (const { start_s } of deletions) {
				const x = scales.x.getPixelForValue(start_s);
				context.beginPath();
				context.moveTo(x, chartArea.top);
				context.lineTo(x, chartArea.bottom);
				context.stroke();
			}
			context.restore();
		},
		afterDatasetsDraw({ ctx: context, chartArea, scales }) {
			context.save();
			context.font = "12px system-ui, sans-serif";
			context.textAlign = "left";
			for (const { left, text } of groupLabels(deletions, scales.x)) {
				const { width } = context.measureText(text);
				context.fillStyle = colors.surface;
				context.fillRect(left + 4, chartArea.top + 1, width + 4, LABEL_HEIGHT);
				context.fillStyle = colors.ink;
				context.fillText(text, left + 6, chartArea.top + LABEL_HEIGHT - 3);
			}
			context.restore();
		},
	};
}

function createCaption({ meaning, lines }) {
	const items = lines
		.filter(({ isThreshold }) => !isThreshold)
		.map(({ label, color }) => {
			const swatch = create("i");
			swatch.style.background = color;
			return create("span", {}, swatch, label);
		});
	return create(
		"figcaption",
		{},
		create("span", {}, meaning),
		...items,
		create("span", {}, create("i", { className: "threshold" }), "門檻"),
	);
}

function createOptions({ timeline, colors, onSelectTime }) {
	const selectTime = ({ x }, chart) =>
		onSelectTime(chart.scales.x.getValueForPixel(x));
	return {
		animation: false,
		parsing: false,
		normalized: true,
		maintainAspectRatio: false,
		interaction: { mode: "index", intersect: false },
		elements: { point: { radius: 0, hoverRadius: 4 }, line: { tension: 0 } },
		onClick: (event, _, chart) => selectTime(event, chart),
		onHover: (event, _, chart) => {
			if (event.native?.buttons === PRIMARY_BUTTON) {
				selectTime(event, chart);
			}
		},
		scales: {
			x: {
				type: "linear",
				min: 0,
				max: timeline.startOf(timeline.lastFrame),
				border: { display: false },
				grid: { display: false },
				ticks: {
					align: "inner",
					callback: (timeS) => `${Number(timeS.toPrecision(TIME_DIGITS))} 秒`,
					color: colors.muted,
					font: { size: AXIS_FONT_SIZE },
					maxRotation: 0,
					maxTicksLimit: 7,
					padding: 0,
				},
			},
			y: {
				afterFit: (axis) => {
					axis.width = 0;
				},
				border: { display: false },
				ticks: {
					color: colors.muted,
					font: { size: AXIS_FONT_SIZE },
					maxTicksLimit: 3,
					mirror: true,
					padding: 0,
				},
				grid: { color: colors.grid },
			},
		},
		plugins: {
			legend: { display: false },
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
		const views = describeCharts(data, colors).map((view) => {
			const { name, meaning, lines } = view;
			const title = `${name}（${meaning}）`;
			const canvas = create("canvas", { role: "img", "aria-label": title });
			const playhead = create("div", { className: "playhead" });
			const figure = create(
				"figure",
				{ className: "chart" },
				createCaption(view),
				create("div", { className: "chart-frame" }, canvas, playhead),
			);
			const datasets = lines.map((line) => toDataset(line, timeline));
			const tab = create(
				"button",
				{ type: "button", onclick: () => showView(figure) },
				name,
			);
			return { figure, tab, canvas, playhead, datasets };
		});
		const showView = (selected) => {
			for (const { figure, tab } of views) {
				figure.hidden = figure !== selected;
				tab.setAttribute("aria-pressed", String(figure === selected));
			}
		};
		container.replaceChildren(
			create(
				"div",
				{ className: "chart-tabs", role: "group", "aria-label": "曲線種類" },
				...views.map(({ tab }) => tab),
			),
			...views.map(({ figure }) => figure),
		);
		this.#charts = views.map(({ figure, canvas, playhead, datasets }) => {
			showView(figure);
			const chart = new globalThis.Chart(canvas, {
				type: "line",
				data: { datasets },
				options: createOptions({ timeline, colors, onSelectTime }),
				plugins: [
					createMarkers(marks, colors),
					{
						id: "playhead",
						afterDraw: (drawn) => this.#placePlayhead(drawn, playhead),
					},
				],
			});
			return { playhead, chart };
		});
		showView(views[0].figure);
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
