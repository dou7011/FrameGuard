import {
	Device,
	EventKind,
	Method,
	Operator,
	Stage,
	Status,
} from "./contract.js";
import { FrameCheck } from "./player.js";
import { SessionStage } from "./session.js";

const BYTES_PER_MIB = 1024 * 1024;
const LARGEST_UNFINISHED_RATIO = 0.99;
const SECOND_DIGITS = 3;
const VALUE_DIGITS = 4;
const UNAVAILABLE = "無法計算";

const STATUSES = new Map([
	[Status.SUSPECTED, "偵測到疑似異常"],
	[Status.NONE_DETECTED, "未發現明顯異常"],
	[Status.INSUFFICIENT_EVIDENCE, "畫面變化不足，無法可靠判斷"],
]);

export const STAGE_TEXT = Object.freeze({
	[SessionStage.RESERVING]: "準備中",
	[SessionStage.UPLOADING]: "上傳中",
	[SessionStage.CANCELLING]: "取消中",
	[Stage.VALIDATING]: "驗證中",
	[Stage.PREPARING_MODEL]: "模型準備中",
	[Stage.ANALYSIS]: "逐幀分析中",
	[Stage.SUMMARIZING]: "整理結果中",
	[Stage.CLEANING]: "清理中",
});

export const METHOD_NAMES = Object.freeze({
	[Method.FARNEBACK]: "Farneback",
	[Method.RAFT_SMALL]: "RAFT Small",
});

export const METHOD_MARKS = Object.freeze({
	[Method.FARNEBACK]: "F",
	[Method.RAFT_SMALL]: "R",
});

export function describeMethod(method) {
	return `${METHOD_NAMES[method]}＋SSIM`;
}

export const KIND_TEXT = Object.freeze({
	[EventKind.DELETION]: "疑似刪幀",
	[EventKind.FREEZE]: "疑似凍結",
	[EventKind.UNDETERMINED]: "無法判定",
});

export const FRAME_CHECK_TEXT = Object.freeze({
	[FrameCheck.PENDING]: "定位中",
	[FrameCheck.EXACT]: "✓ 畫面與影格編號相符",
	[FrameCheck.INEXACT]: "⚠ 瀏覽器無法確認是否為此幀",
});

const FEATURE_TEXT = new Map([
	["diff", "平均絕對差"],
	["ssim_loss", "結構變化（1−SSIM）"],
	["motion", "光流位移"],
	["similar_frame_count", "相似影格數"],
	["max_diff", "最大平均絕對差"],
	["min_ssim", "最低 SSIM"],
	["valid_pairs_before", "之前可比較的影格組"],
	["active_pairs_before", "之前有活動的影格組"],
	["valid_pairs_after", "之後可比較的影格組"],
	["active_pairs_after", "之後有活動的影格組"],
]);

const OPERATOR_TEXT = new Map([
	[Operator.GREATER, "＞"],
	[Operator.AT_LEAST, "≥"],
	[Operator.AT_MOST, "≤"],
]);

export function describeStatus(status) {
	return STATUSES.get(status);
}

export function describeFeature(feature, method) {
	const text = FEATURE_TEXT.get(feature) ?? feature;
	return method ? `${text}（${METHOD_NAMES[method]}）` : text;
}

export function describeOperator(operator = Operator.GREATER) {
	return OPERATOR_TEXT.get(operator) ?? operator;
}

export function describeDevice(device) {
	return device === Device.CUDA ? "NVIDIA 顯示卡（CUDA）" : "CPU";
}

export function describeFileProblem({ size }, maxBytes) {
	if (size === 0) {
		return "這個檔案沒有內容，請選擇其他影片。";
	}
	if (size > maxBytes) {
		return `檔案大小為 ${formatBytes(size)}，超過 ${maxBytes / BYTES_PER_MIB} MiB 上限，請剪短或壓縮後再選擇。`;
	}
	return null;
}

export function formatBytes(bytes) {
	return bytes < BYTES_PER_MIB
		? `${bytes} bytes`
		: `${(bytes / BYTES_PER_MIB).toFixed(1)} MiB`;
}

export function formatSeconds(seconds) {
	return `${seconds.toFixed(SECOND_DIGITS)} 秒`;
}

export function formatNumber(value) {
	if (value === null) {
		return UNAVAILABLE;
	}
	return Number.isInteger(value) ? String(value) : value.toFixed(VALUE_DIGITS);
}

export function formatRate(value, unit) {
	return value === null ? UNAVAILABLE : `${value.toFixed(2)} ${unit}`;
}

export function describeJoint(frame, startS) {
	return `第 ${frame - 1}、${frame} 幀之間（${formatSeconds(startS)}）`;
}

function describeLength({
	start_frame: start,
	end_frame_exclusive: end,
	start_s: startS,
	end_s: endS,
}) {
	return `共 ${end - start} 幀、${formatSeconds(endS - startS)}`;
}

export function describePosition(event) {
	const {
		kind,
		start_frame: start,
		end_frame_exclusive: end,
		start_s: startS,
		end_s: endS,
	} = event;
	return kind === EventKind.DELETION
		? describeJoint(start, startS)
		: `第 ${start}～${end - 1} 幀（${formatSeconds(startS)}～${formatSeconds(endS)}，${describeLength(event)}）`;
}

export function describeEventSummary(event) {
	const { kind, methods } = event;
	if (kind !== EventKind.DELETION) {
		return `${describeLength(event)}，兩種方法共用`;
	}
	return methods.length === Object.keys(Method).length
		? "兩種方法都標出"
		: `只有 ${methods.map((method) => METHOD_NAMES[method]).join("、")} 標出`;
}

export function progressRatio(completedPairs, totalPairs) {
	return totalPairs
		? Math.min(completedPairs / totalPairs, LARGEST_UNFINISHED_RATIO)
		: null;
}
