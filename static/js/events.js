import { EventKind, Method } from "./contract.js";

const METHOD_FEATURE = "motion";
const SHOT_LABELS = Object.freeze({
	[EventKind.DELETION]: ["異常前", "異常後"],
	[EventKind.FREEZE]: ["凍結前", "凍結中", "恢復後"],
	[EventKind.UNDETERMINED]: ["區間前", "區間中", "區間後"],
});

function mergeEvidence(findings) {
	const [{ event }] = findings;
	return [
		...findings.flatMap(({ method, event: { evidence } }) =>
			evidence
				.filter(({ feature }) => feature === METHOD_FEATURE)
				.map((item) => ({ ...item, method })),
		),
		...event.evidence.filter(({ feature }) => feature !== METHOD_FEATURE),
	];
}

function toDeletionRow(findings) {
	const [{ event }] = findings;
	const { kind, frame, start_s, end_s, reason } = event;
	return {
		kind,
		methods: findings.map(({ method }) => method),
		start_frame: frame,
		end_frame_exclusive: frame,
		start_s,
		end_s,
		reason,
		evidence: mergeEvidence(findings),
	};
}

function toIntervalRow(event) {
	return { ...event, methods: [] };
}

export function listEvents({ shared, methods }) {
	const deletions = new Map();
	for (const method of Object.values(Method)) {
		for (const event of methods[method].deletion_events) {
			const findings = deletions.get(event.frame) ?? [];
			deletions.set(event.frame, [...findings, { method, event }]);
		}
	}
	return [
		...shared.freeze_events.map(toIntervalRow),
		...[...deletions.values()].map(toDeletionRow),
	].sort((first, second) => first.start_frame - second.start_frame);
}

export function listUndetermined({ shared }) {
	return (shared.undetermined_intervals ?? []).map(toIntervalRow);
}

export function listBoundaries(method) {
	return method.boundary_candidates ?? [];
}

function planShot(label, frame, frameCount, missingReason) {
	const isAvailable = frame >= 0 && frame < frameCount;
	return isAvailable
		? { label, frame, missingReason: null }
		: { label, frame: null, missingReason };
}

export function planComparison(event, frameCount) {
	const { kind, start_frame: start, end_frame_exclusive: end } = event;
	const [before, inside, after] = SHOT_LABELS[kind];
	if (kind === EventKind.DELETION) {
		return [
			planShot(
				before,
				start - 1,
				frameCount,
				`接點在影片開頭，沒有${before}的畫面。`,
			),
			planShot(inside, start, frameCount, "接點不在影片範圍內。"),
		];
	}
	return [
		planShot(
			before,
			start - 1,
			frameCount,
			`區間從影片開頭開始，沒有${before}的畫面。`,
		),
		planShot(
			inside,
			Math.floor((start + end - 1) / 2),
			frameCount,
			"區間不在影片範圍內。",
		),
		planShot(
			after,
			end,
			frameCount,
			`區間持續到影片結尾，沒有${after}的畫面。`,
		),
	];
}
