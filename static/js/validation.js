import { Device, EventKind, Method, Stage, Status } from "./contract.js";
import { ensureValid, OutcomeType } from "./outcomes.js";

const STAGES = new Set(Object.values(Stage));
const STATUSES = new Set(Object.values(Status));
const DEVICES = new Set(Object.values(Device));

export function isObject(value) {
	return value !== null && typeof value === "object" && !Array.isArray(value);
}

function isText(value) {
	return typeof value === "string" && value.length > 0;
}

function isCount(value) {
	return Number.isInteger(value) && value >= 0;
}

function isDuration(value) {
	return Number.isFinite(value) && value >= 0;
}

function isPositive(value) {
	return Number.isFinite(value) && value > 0;
}

function isOptionalNumber(value) {
	return value === null || Number.isFinite(value);
}

function isSeries(value, length) {
	return (
		Array.isArray(value) &&
		value.length === length &&
		value.every(Number.isFinite)
	);
}

function isOptionalThresholds(value, length) {
	return (
		value === undefined ||
		(isListOf(value, isOptionalNumber) && value.length === length)
	);
}

function isIncreasing(values) {
	return values.every(
		(value, index) => index === 0 || value > values[index - 1],
	);
}

function isEvidence(item) {
	return (
		isObject(item) &&
		isText(item.feature) &&
		isOptionalNumber(item.value) &&
		isOptionalNumber(item.threshold) &&
		typeof item.hit === "boolean"
	);
}

function isEvent(event, kind) {
	return (
		isObject(event) &&
		event.kind === kind &&
		isDuration(event.start_s) &&
		isDuration(event.end_s) &&
		event.end_s >= event.start_s &&
		isText(event.reason) &&
		Array.isArray(event.evidence) &&
		event.evidence.every(isEvidence)
	);
}

function isDeletion(event) {
	return isEvent(event, EventKind.DELETION) && isCount(event.frame);
}

function isInterval(event, kind) {
	return (
		isEvent(event, kind) &&
		isCount(event.start_frame) &&
		isCount(event.end_frame_exclusive)
	);
}

function isFreeze(event) {
	return isInterval(event, EventKind.FREEZE);
}

function isUndetermined(event) {
	return isInterval(event, EventKind.UNDETERMINED);
}

function isListOf(value, isItem) {
	return Array.isArray(value) && value.every(isItem);
}

function isOptionalListOf(value, isItem) {
	return value === undefined || isListOf(value, isItem);
}

export function validateError({ code, message }) {
	ensureValid(isText(code) && isText(message));
	return { type: OutcomeType.ERROR, code, message };
}

export function validateProgress(event) {
	ensureValid(STAGES.has(event.stage) && DEVICES.has(event.device));
	ensureValid(isCount(event.completed_pairs) && isDuration(event.elapsed_s));
	const isTotalUnknown =
		event.stage === Stage.VALIDATING && event.total_pairs === null;
	ensureValid(isTotalUnknown || isCount(event.total_pairs));
}

function validateVideo(video) {
	ensureValid(isObject(video));
	for (const key of ["width", "height", "fps", "duration_s"]) {
		ensureValid(isPositive(video[key]));
	}
	ensureValid(isCount(video.frame_count));
	ensureValid(
		isSeries(video.pts_s, video.frame_count) && isIncreasing(video.pts_s),
	);
}

function validateMethod(method, pairCount) {
	ensureValid(isObject(method) && DEVICES.has(method.device));
	ensureValid(
		isSeries(method.motion, pairCount) && isObject(method.thresholds),
	);
	ensureValid(isOptionalThresholds(method.thresholds.motion, pairCount));
	ensureValid(isListOf(method.deletion_events, isDeletion));
	ensureValid(isOptionalListOf(method.boundary_candidates, isDeletion));
	ensureValid(isDuration(method.flow_elapsed_s));
	ensureValid(isOptionalNumber(method.flow_pairs_per_second));
}

export function validateResult({ data }) {
	ensureValid(isObject(data) && STATUSES.has(data.status));
	validateVideo(data.video);
	const pairCount = data.video.frame_count - 1;

	const { shared, methods, timing } = data;
	ensureValid(isObject(shared) && isObject(shared.thresholds));
	for (const key of ["diff", "ssim_loss"]) {
		ensureValid(isOptionalThresholds(shared.thresholds[key], pairCount));
	}
	ensureValid(
		isSeries(shared.diff, pairCount) && isSeries(shared.ssim, pairCount),
	);
	ensureValid(isListOf(shared.freeze_events, isFreeze));
	ensureValid(isOptionalListOf(shared.undetermined_intervals, isUndetermined));

	ensureValid(isObject(methods));
	for (const name of Object.values(Method)) {
		validateMethod(methods[name], pairCount);
	}

	ensureValid(isObject(timing));
	for (const key of ["total_analysis_s", "model_load_s", "preprocessing_s"]) {
		ensureValid(isDuration(timing[key]));
	}
	ensureValid(isOptionalNumber(timing.analysis_fps));
	ensureValid(isListOf(data.warnings, isText));
}

export function validateJob(job) {
	ensureValid(isText(job.job_id) && DEVICES.has(job.device));
	ensureValid(isObject(job.limits));
	for (const key of [
		"max_upload_bytes",
		"max_duration_s",
		"min_frame_count",
		"reservation_timeout_s",
	]) {
		ensureValid(isPositive(job.limits[key]));
	}
}
