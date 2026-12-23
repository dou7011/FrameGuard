import * as api from "./api.js";
import { SignalCharts } from "./charts.js";
import { EventKind } from "./contract.js";
import { PlayerControls } from "./controls.js";
import { byId, create, fillFacts } from "./dom.js";
import { listEvents, listUndetermined } from "./events.js";
import {
	describeDevice,
	describeFileProblem,
	formatBytes,
	formatSeconds,
} from "./labels.js";
import { FramePlayer, LoadOutcome } from "./player.js";
import { ProgressView } from "./progress.js";
import {
	clearResults,
	EventTable,
	renderComparison,
	renderFreezes,
	renderMethods,
	renderSummary,
} from "./results.js";
import { AnalysisSession, SessionOutcome } from "./session.js";
import { FrameCapturer } from "./snapshots.js";
import { Timeline } from "./timeline.js";

const View = Object.freeze({
	PICK: "pick",
	LOADING: "loading",
	READY: "ready",
	ANALYZING: "analyzing",
	RESULT: "result",
});
const VISIBLE_IN = Object.freeze({
	picker: [View.PICK, View.LOADING],
	workspace: [View.READY, View.ANALYZING, View.RESULT],
	intake: [View.READY, View.ANALYZING],
	actions: [View.READY],
	progress: [View.ANALYZING],
	summary: [View.RESULT],
	events: [View.RESULT],
	comparison: [View.RESULT],
	details: [View.RESULT],
});
const INITIAL_FOCUS = Object.freeze({
	[View.PICK]: "file-input",
	[View.LOADING]: "file-input",
	[View.READY]: "start",
	[View.ANALYZING]: "cancel",
	[View.RESULT]: "summary-title",
});
const UNFINISHED_TITLE = "分析未完成";
const PENDING_TEXT = "讀取中（分析時確認）";
const CLEANUP_UNCONFIRMED_TEXT =
	"無法確認暫存影片已清除。請確認 FrameGuard 仍在執行；重新啟動程式會清除殘留的影片。";

const maxUploadBytes = Number(document.body.dataset.maxUploadBytes);
const alertBox = byId("alert");
const fileInput = byId("file-input");
const startButton = byId("start");
const video = byId("video");
const player = new FramePlayer(video);
const controls = new PlayerControls({
	player,
	video,
	onError: reportPlaybackError,
});
const progressView = new ProgressView();

let view = View.PICK;
let source = null;
let session = null;
let report = null;

function showView(next) {
	view = next;
	for (const [id, views] of Object.entries(VISIBLE_IN)) {
		byId(id).hidden = !views.includes(next);
	}
	byId("loading").textContent =
		next === View.LOADING ? `正在載入「${source.file.name}」…` : "";
	byId(INITIAL_FOCUS[next]).focus();
}

function showAlert(title, message, icon = "✕") {
	alertBox.replaceChildren(
		create("strong", {}, `${icon} ${title}`),
		create("p", {}, message),
	);
	alertBox.scrollIntoView({ block: "nearest" });
}

function clearAlert() {
	alertBox.replaceChildren();
}

function reportPlaybackError(error) {
	console.error(error);
	showAlert("無法播放", "瀏覽器無法播放這部影片。");
}

function closeReport() {
	report?.charts.destroy();
	report?.capturer.close();
	report = null;
	clearResults();
}

function release() {
	session?.abandon();
	session = null;
	progressView.stop();
	closeReport();
	controls.close();
	player.unload();
	if (source) {
		URL.revokeObjectURL(source.url);
		source = null;
	}
	startButton.textContent = "開始分析";
}

function reset() {
	release();
	showView(View.PICK);
}

function refuse(message) {
	showAlert("無法使用這個檔案", message);
	if (view === View.PICK) {
		fileInput.focus();
	}
}

function showVideoInfo() {
	const { device, frameCount } = source;
	fillFacts(byId("video-info"), [
		["檔名", source.file.name],
		["容量", formatBytes(source.file.size)],
		["解析度", `${video.videoWidth} × ${video.videoHeight}`],
		["長度", formatSeconds(video.duration)],
		["幀率", PENDING_TEXT],
		["影格數", frameCount ? `${frameCount} 幀` : PENDING_TEXT],
		["RAFT 裝置", device ? describeDevice(device) : PENDING_TEXT],
	]);
}

async function openFile(file) {
	clearAlert();
	const problem = describeFileProblem(file, maxUploadBytes);
	if (problem) {
		refuse(problem);
		return;
	}
	release();
	source = { file, url: URL.createObjectURL(file) };
	showView(View.LOADING);
	const outcome = await player.load(source.url);
	if (outcome === LoadOutcome.SUPERSEDED) {
		return;
	}
	if (outcome === LoadOutcome.UNPLAYABLE) {
		reset();
		refuse(
			"瀏覽器無法播放這個檔案。請選擇 MP4（H.264）影片，或先轉成固定幀率的 H.264 MP4。",
		);
		return;
	}
	showVideoInfo();
	controls.open();
	showView(View.READY);
}

function openFiles(files) {
	if (view === View.ANALYZING) {
		showAlert("正在分析", "請先取消目前的分析，再選擇其他影片。", "⚠");
		return;
	}
	if (files.length > 1) {
		refuse("一次只能分析一部影片，請只選擇一個檔案。");
		return;
	}
	if (files.length === 1) {
		openFile(files[0]).catch(recover);
	}
}

function selectEvent(event) {
	player.goToFrame(event.start_frame);
	showEvent(event);
}

function replayEvent(event) {
	player.replay(event).catch(reportPlaybackError);
	showEvent(event);
}

function showEvent(event) {
	report.table.mark(event);
	if (report.selected === event) {
		return;
	}
	report.selected = event;
	renderComparison({
		event,
		timeline: report.timeline,
		capturer: report.capturer,
	}).catch(recover);
}

function showReport(data) {
	const { video: info } = data;
	const timeline = new Timeline(info.pts_s, info.duration_s);
	const handlers = { onSelect: selectEvent, onReplay: replayEvent };
	const events = listEvents(data);
	clearResults();
	renderSummary(data, source.file);
	renderMethods(data);
	renderFreezes(data, handlers);
	const table = new EventTable(events, handlers);
	showView(View.RESULT);
	const charts = new SignalCharts({
		container: byId("charts-body"),
		data,
		timeline,
		marks: {
			deletions: events.filter(({ kind }) => kind === EventKind.DELETION),
			freezes: data.shared.freeze_events,
			undetermined: listUndetermined(data),
		},
		onSelectTime: (timeS) => player.goToFrame(timeline.nearestFrame(timeS)),
	});
	const capturer = new FrameCapturer(source.url, timeline);
	report = { timeline, table, charts, capturer, selected: null };
	controls.setTimeline(timeline);
}

function describeFailure({ type, message, isCleanupConfirmed = true }) {
	const reason =
		type === SessionOutcome.INTERRUPTED
			? "FrameGuard 中止了這次分析，沒有產生結果。請確認程式仍在執行後重新分析。"
			: message;
	return isCleanupConfirmed ? reason : `${reason}${CLEANUP_UNCONFIRMED_TEXT}`;
}

function showOutcome(outcome) {
	if (outcome.type === SessionOutcome.RESULT) {
		clearAlert();
		showReport(outcome.data);
		return;
	}
	startButton.textContent = "重新分析";
	showView(View.READY);
	switch (outcome.type) {
		case SessionOutcome.CANCELLED:
			showAlert("已取消分析", "暫存影片已清除，可以重新分析。", "✓");
			break;
		case SessionOutcome.UNCONFIRMED:
			showAlert("無法確認是否已取消", CLEANUP_UNCONFIRMED_TEXT, "⚠");
			break;
		default:
			showAlert(UNFINISHED_TITLE, describeFailure(outcome));
	}
}

function recover(error) {
	console.error(error);
	if (view === View.LOADING) {
		release();
	}
	session?.abandon();
	session = null;
	progressView.stop();
	closeReport();
	showView(source ? View.READY : View.PICK);
	showAlert(UNFINISHED_TITLE, "頁面發生未預期的錯誤，請重新整理頁面後再試。");
}

async function startAnalysis() {
	if (session || view !== View.READY) {
		return;
	}
	clearAlert();
	const current = new AnalysisSession({
		api,
		onUpdate: (update) => {
			if (session !== current) {
				return;
			}
			progressView.update(update);
			source.device = update.device ?? source.device;
			if (update.total_pairs) {
				source.frameCount = update.total_pairs + 1;
			}
			showVideoInfo();
		},
	});
	session = current;
	progressView.start();
	showView(View.ANALYZING);
	const outcome = await current.run(source.file);
	if (session !== current) {
		return;
	}
	progressView.stop();
	session = null;
	showOutcome(outcome);
}

fileInput.addEventListener("change", () => {
	const files = [...fileInput.files];
	fileInput.value = "";
	openFiles(files);
});
document.addEventListener("dragover", (event) => {
	event.preventDefault();
	document.body.classList.add("is-dragging");
});
document.addEventListener("dragleave", (event) => {
	if (event.relatedTarget === null) {
		document.body.classList.remove("is-dragging");
	}
});
document.addEventListener("drop", (event) => {
	event.preventDefault();
	document.body.classList.remove("is-dragging");
	openFiles([...event.dataTransfer.files]);
});
startButton.addEventListener("click", () => startAnalysis().catch(recover));
byId("cancel").addEventListener("click", () => session?.cancel());
for (const id of ["choose-another", "restart"]) {
	byId(id).addEventListener("click", () => {
		clearAlert();
		reset();
	});
}
player.addEventListener("change", () => {
	report?.charts.showPosition(player.state.timeS);
});
window.addEventListener("pagehide", reset);

clearResults();
