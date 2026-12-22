import { EventKind, Method } from "./contract.js";

function toDeletionRow(event, methods) {
	const { kind, frame, start_s, end_s, reason } = event;
	return {
		kind,
		methods,
		start_frame: frame,
		end_frame_exclusive: frame,
		start_s,
		end_s,
		reason,
	};
}

function toIntervalRow(event) {
	return { ...event, methods: [] };
}

export function listEvents({ shared, methods }) {
	const deletions = new Map();
	for (const method of Object.values(Method)) {
		for (const event of methods[method].deletion_events) {
			const row = deletions.get(event.frame);
			if (row) {
				row.methods.push(method);
			} else {
				deletions.set(event.frame, toDeletionRow(event, [method]));
			}
		}
	}
	return [
		...shared.freeze_events.map(toIntervalRow),
		...deletions.values(),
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
	if (kind === EventKind.DELETION) {
		return [
			planShot(
				"接點前一幀",
				start - 1,
				frameCount,
				"接點在影片開頭，沒有前一幀。",
			),
			planShot("接點幀", start, frameCount, "接點不在影片範圍內。"),
		];
	}
	return [
		planShot(
			"開始前",
			start - 1,
			frameCount,
			"區間從影片開頭開始，沒有開始前的畫面。",
		),
		planShot(
			"區間內",
			Math.floor((start + end - 1) / 2),
			frameCount,
			"區間不在影片範圍內。",
		),
		planShot(
			"恢復後",
			end,
			frameCount,
			"區間持續到影片結尾，沒有恢復後的畫面。",
		),
	];
}
