import { Method } from "./contract.js";
import { byId, create, fillFacts } from "./dom.js";
import { listBoundaries } from "./events.js";
import {
	describeDevice,
	describeEventSummary,
	describeFeature,
	describeJoint,
	describeMethod,
	describeOperator,
	describePosition,
	describeStatus,
	formatBytes,
	formatNumber,
	formatRate,
	formatSeconds,
	KIND_TEXT,
	METHOD_NAMES,
} from "./labels.js";

const COMPACT_EVIDENCE_COUNT = 5;

function describeCondition({ threshold, operator, hit }) {
	const condition =
		threshold === null
			? "門檻無法計算（鄰近資料不足）"
			: `條件 ${describeOperator(operator)} ${formatNumber(threshold)}`;
	return `${condition}，${hit ? "✓ 符合" : "－ 未符合"}`;
}

function createEvidence(evidence) {
	const className =
		evidence.length >= COMPACT_EVIDENCE_COUNT
			? "evidence evidence-compact"
			: "evidence";
	return create(
		"dl",
		{ className, "aria-label": "判斷依據" },
		...evidence.map((item) =>
			create(
				"div",
				{},
				create("dt", {}, describeFeature(item.feature, item.method)),
				create("dd", { className: "value" }, formatNumber(item.value)),
				create("dd", { className: "note" }, describeCondition(item)),
			),
		),
	);
}

export function renderSummary({ status, shared, methods, warnings }) {
	const counts = Object.values(Method).map(
		(name) =>
			`${METHOD_NAMES[name]} ${methods[name].deletion_events.length} 處`,
	);
	const notices = warnings.map((warning) => create("li", {}, `⚠ ${warning}`));
	byId("summary-title").textContent = describeStatus(status);
	byId("summary-body").replaceChildren(
		create(
			"p",
			{},
			`疑似刪幀：${counts.join("、")}。疑似凍結：${shared.freeze_events.length} 處。`,
		),
		create(
			"p",
			{ className: "note" },
			"只描述觀測到的跡象，不代表人為修改，請回看影片確認。",
		),
		notices.length > 0
			? create("ul", { className: "warnings" }, ...notices)
			: "",
	);
}

export class EventList {
	#buttons = new Map();

	constructor({ events, undetermined, onSelect }) {
		const createButtons = (items) =>
			items.map((event) => this.#createButton(event, onSelect));
		byId("events-body").replaceChildren(
			...(events.length > 0
				? createButtons(events)
				: [create("p", {}, "沒有疑似刪幀或疑似凍結的事件。")]),
			...(undetermined.length > 0
				? [
						create("p", { className: "note" }, "以下區間無法判定，不算檢出。"),
						...createButtons(undetermined),
					]
				: []),
		);
	}

	#createButton(event, onSelect) {
		const button = create(
			"button",
			{
				type: "button",
				className: `event event-${event.kind}`,
				"aria-current": "false",
				onclick: () => onSelect(event),
			},
			create("strong", {}, formatSeconds(event.start_s)),
			create("em", {}, KIND_TEXT[event.kind]),
			create("small", {}, describeEventSummary(event)),
		);
		this.#buttons.set(event, button);
		return button;
	}

	mark(selected) {
		for (const [event, button] of this.#buttons) {
			button.setAttribute("aria-current", String(event === selected));
		}
	}
}

export function renderEvidence(event, shotPlans) {
	const missing = shotPlans
		.filter(({ frame }) => frame === null)
		.map(({ missingReason }) => missingReason);
	byId("evidence").hidden = false;
	byId("evidence-title").textContent = describePosition(event);
	byId("evidence-body").replaceChildren(
		create("p", { className: "note" }, [event.reason, ...missing].join("")),
		event.evidence.length > 0 ? createEvidence(event.evidence) : "",
	);
}

function createBoundaries(boundaries) {
	return create(
		"details",
		{},
		create(
			"summary",
			{},
			`凍結邊界上的候選 ${boundaries.length} 處（不列為刪幀）`,
		),
		create(
			"ul",
			{ className: "findings" },
			...boundaries.map(({ frame, start_s, reason, evidence }) =>
				create(
					"li",
					{},
					create("strong", {}, describeJoint(frame, start_s)),
					create("p", { className: "note" }, reason),
					evidence.length > 0 ? createEvidence(evidence) : "",
				),
			),
		),
	);
}

export function renderDetails({ video, methods, timing }, file) {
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
			{ className: `method-${name}` },
			create("h3", {}, describeMethod(name)),
			facts,
			boundaries.length > 0 ? createBoundaries(boundaries) : "",
		);
	});
	byId("methods-body").replaceChildren(...panels);
	fillFacts(byId("result-facts"), [
		["檔名", file.name],
		["容量", formatBytes(file.size)],
		["解析度", `${video.width} × ${video.height}`],
		["幀率", formatRate(video.fps, "FPS")],
		["影片長度", formatSeconds(video.duration_s)],
		["有效影格", `${video.frame_count} 幀（編號 0～${video.frame_count - 1}）`],
		["總耗時", formatSeconds(timing.total_analysis_s)],
		["端到端處理速度", formatRate(timing.analysis_fps, "FPS")],
	]);
}

export function clearResults() {
	for (const id of [
		"summary-title",
		"summary-body",
		"events-body",
		"evidence-title",
		"evidence-body",
		"methods-body",
		"result-facts",
		"charts-body",
	]) {
		byId(id).replaceChildren();
	}
	byId("evidence").hidden = true;
}
