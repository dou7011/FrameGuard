import { Method } from "./contract.js";
import { byId, create, createTable, fillFacts } from "./dom.js";
import { listBoundaries, listUndetermined, planComparison } from "./events.js";
import {
	describeDevice,
	describeFeature,
	describeJoint,
	describeOperator,
	describePosition,
	describeStatus,
	FRAME_CHECK_TEXT,
	formatBytes,
	formatNumber,
	formatRate,
	formatSeconds,
	KIND_TEXT,
	METHOD_TEXT,
} from "./labels.js";

function describeMethods({ methods }) {
	return methods.length > 0
		? methods.map((method) => METHOD_TEXT[method]).join("、")
		: "兩種方法共用";
}

function createActions(event, { onSelect, onReplay }) {
	const target = `${KIND_TEXT[event.kind]} ${describePosition(event)}`;
	const createButton = (text, act) =>
		create(
			"button",
			{ type: "button", "aria-label": `${text}：${target}`, onclick: act },
			text,
		);
	return create(
		"div",
		{ className: "row-actions" },
		createButton("跳轉", () => onSelect(event)),
		createButton("重播", () => onReplay(event)),
	);
}

function createEvidence(evidence) {
	return createTable(
		"判斷依據",
		["特徵", "數值", "條件", "結果"],
		evidence.map(({ feature, value, threshold, operator, hit }) =>
			create(
				"tr",
				{},
				create("td", {}, describeFeature(feature)),
				create("td", {}, formatNumber(value)),
				create(
					"td",
					{},
					threshold === null
						? "門檻無法計算（鄰近資料不足）"
						: `${describeOperator(operator)} ${formatNumber(threshold)}`,
				),
				create("td", {}, hit ? "✓ 符合" : "－ 未符合"),
			),
		),
	);
}

function createFinding(event, position) {
	const { reason, evidence } = event;
	return create(
		"li",
		{},
		create("p", { className: "finding-title" }, position),
		create("p", {}, reason),
		evidence.length > 0 ? createEvidence(evidence) : "",
	);
}

function createFindings(events, describe) {
	return create(
		"ul",
		{ className: "findings" },
		...events.map((event) => createFinding(event, describe(event))),
	);
}

function createDeletionFindings(events) {
	return createFindings(events, ({ frame, start_s }) =>
		describeJoint(frame, start_s),
	);
}

export function renderSummary(
	{ status, video, methods, timing, warnings },
	file,
) {
	const { icon, text } = describeStatus(status);
	const facts = create("dl", { className: "facts" });
	fillFacts(facts, [
		["檔名", file.name],
		["容量", formatBytes(file.size)],
		["解析度", `${video.width} × ${video.height}`],
		["幀率", formatRate(video.fps, "FPS")],
		["影片長度", formatSeconds(video.duration_s)],
		["有效影格", `${video.frame_count} 幀`],
		["總耗時", formatSeconds(timing.total_analysis_s)],
		["端到端處理速度", formatRate(timing.analysis_fps, "FPS")],
		["RAFT 裝置", describeDevice(methods[Method.RAFT_SMALL].device)],
	]);
	const notices = warnings.map((warning) => create("li", {}, `⚠ ${warning}`));
	byId("summary-body").replaceChildren(
		create(
			"p",
			{ className: `status status-${status}` },
			create("span", { "aria-hidden": "true" }, icon),
			` ${text}`,
		),
		create(
			"p",
			{ className: "note" },
			"結果只描述觀測到的跡象，不代表人為修改，請回看影片確認。",
		),
		facts,
		notices.length > 0
			? create("ul", { className: "warnings" }, ...notices)
			: "",
	);
}

export class EventTable {
	#rows = new Map();

	constructor(events, handlers) {
		const rows = events.map((event) => {
			const row = create(
				"tr",
				{},
				create("td", {}, KIND_TEXT[event.kind]),
				create("td", {}, describeMethods(event)),
				create("td", {}, describePosition(event)),
				create("td", {}, event.reason),
				create("td", {}, createActions(event, handlers)),
			);
			this.#rows.set(event, row);
			return row;
		});
		byId("events-body").replaceChildren(
			rows.length > 0
				? createTable(
						"兩種方法在同一接點的結果合併為一列，不代表發生兩次。",
						["類型", "方法", "位置", "判斷理由", "操作"],
						rows,
					)
				: create("p", {}, "沒有疑似刪幀或疑似凍結的事件。"),
		);
	}

	mark(selected) {
		for (const [event, row] of this.#rows) {
			row.setAttribute("aria-current", String(event === selected));
		}
	}
}

export function renderMethods({ methods }) {
	const panels = Object.values(Method).map((name) => {
		const method = methods[name];
		const facts = create("dl", { className: "facts" });
		fillFacts(facts, [
			["疑似刪幀", `${method.deletion_events.length} 處`],
			["光流耗時", formatSeconds(method.flow_elapsed_s)],
			["光流速度", formatRate(method.flow_pairs_per_second, "組／秒")],
			["運算裝置", describeDevice(method.device)],
		]);
		const boundaries = listBoundaries(method);
		return create(
			"article",
			{ className: `panel method-${name}` },
			create("h3", {}, METHOD_TEXT[name]),
			facts,
			method.deletion_events.length > 0
				? createDeletionFindings(method.deletion_events)
				: create("p", {}, "沒有疑似刪幀。"),
			boundaries.length > 0
				? create(
						"details",
						{},
						create(
							"summary",
							{},
							`凍結邊界上的候選 ${boundaries.length} 處（不列為刪幀）`,
						),
						createDeletionFindings(boundaries),
					)
				: "",
		);
	});
	byId("methods-body").replaceChildren(...panels);
}

export function renderFreezes(data, handlers) {
	const freezes = data.shared.freeze_events;
	const undetermined = listUndetermined(data);
	byId("freezes-body").replaceChildren(
		freezes.length > 0
			? createFindings(freezes, describePosition)
			: create("p", {}, "沒有疑似凍結。"),
		undetermined.length > 0
			? createTable(
					"無法判定區間（不算檢出）",
					["位置", "原因", "操作"],
					undetermined.map((event) =>
						create(
							"tr",
							{},
							create("td", {}, describePosition(event)),
							create("td", {}, event.reason),
							create("td", {}, createActions(event, handlers)),
						),
					),
				)
			: "",
	);
}

export function renderComparison({ event, timeline, capturer }) {
	const plans = planComparison(event, timeline.lastFrame + 1);
	const figures = new Map();
	const shots = plans.map(({ label, frame, missingReason }) => {
		const image = create(
			"div",
			{ className: "shot-image" },
			missingReason ?? "擷取中",
		);
		const caption =
			frame === null
				? label
				: `${label}：第 ${frame} 幀（${formatSeconds(timeline.startOf(frame))}）`;
		const note = create("p", { className: "note" });
		if (frame !== null) {
			figures.set(frame, { image, note, caption });
		}
		return create("figure", {}, image, create("figcaption", {}, caption), note);
	});
	byId("comparison-event").textContent =
		`${KIND_TEXT[event.kind]}：${describePosition(event)}`;
	byId("comparison-shots").replaceChildren(...shots);
	return capturer.capture([...figures.keys()], (frame, captured) => {
		const { image, note, caption } = figures.get(frame);
		if (!captured) {
			image.textContent = "瀏覽器無法擷取這一幀。";
			return;
		}
		const { canvas, check } = captured;
		canvas.setAttribute("role", "img");
		canvas.setAttribute("aria-label", caption);
		image.replaceChildren(canvas);
		note.textContent = FRAME_CHECK_TEXT[check];
	});
}

export function clearResults() {
	for (const id of [
		"summary-body",
		"events-body",
		"methods-body",
		"freezes-body",
		"charts-body",
		"comparison-shots",
	]) {
		byId(id).replaceChildren();
	}
	byId("comparison-event").textContent = "選擇事件的「跳轉」以顯示影格對照。";
}
