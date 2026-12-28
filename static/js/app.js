import * as api from "./api.js";
import { SignalCharts } from "./charts.js";
import { ComparisonView } from "./comparison.js";
import { EventKind } from "./contract.js";
import { PlayerControls } from "./controls.js";
import { byId, create, fillFacts } from "./dom.js";
import { listEvents, listUndetermined, planComparison } from "./events.js";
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
	EventList,
	renderDetails,
	renderEvidence,
	renderSummary,
} from "./results.js";
import { AnalysisSession, SessionOutcome } from "./session.js";
import { FrameCapturer } from "./snapshots.js";
import { REPLAY_MARGIN_S, Timeline } from "./timeline.js";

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
	"charts-body": [View.RESULT],
	"event-tools": [View.RESULT],
	"result-actions": [View.RESULT],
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
const replayButton = byId("replay");
const details = byId("details");
const video = byId("video");
const player = new FramePlayer(video);
const controls = new PlayerControls({
	player,
	video,
	onError: reportPlaybackError,
	isKeyboardActive: () => !details.open,
});
const comparison = new ComparisonView({
	onShowFrame: (frame) => player.goToFrame(frame),
});
const progressView = new ProgressView();

let view = View.PICK;
let source = null;
let session = null;
let report = null;

function showView(next) {
	view = next;
	details.close();
	for (const [id, views] of Object.entries(VISIBLE_IN)) {
		byId(id).hidden = !views.includes(next);
	}
	byId("loading").textContent =
		next === View.LOADING ? `正在載入「${source.file.name}」…` : "";
	byId(INITIAL_FOCUS[next]).focus();
}

function showAlert(title, message, icon = "✕") {
	details.close();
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
	showAlert(
		"無法播放",
		"瀏覽器無法播放這部影片。請重新選擇影片；若仍無法播放，請先轉成固定幀率的 H.264 MP4。",
	);
}

function closeReport() {
	report?.charts.destroy();
	report?.capturer.close();
	report = null;
	replayButton.disabled = true;
	comparison.clear();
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
	if (report.selected === event) {
		return;
	}
	const { list, timeline, capturer } = report;
	report.selected = event;
	replayButton.disabled = false;
	list.mark(event);
	const shotPlans = planComparison(event, timeline.lastFrame + 1);
	renderEvidence(event, shotPlans);
	comparison.show({ shotPlans, timeline, capturer }).catch(recover);
	comparison.markFrame(event.start_frame);
}

function showReport(data) {
	const { video: info } = data;
	const timeline = new Timeline(info.pts_s, info.duration_s);
	const events = listEvents(data);
	const undetermined = listUndetermined(data);
	clearResults();
	renderSummary(data);
	renderDetails(data, source.file);
	const list = new EventList({ events, undetermined, onSelect: selectEvent });
	showView(View.RESULT);
	const charts = new SignalCharts({
		container: byId("charts-body"),
		data,
		timeline,
		marks: {
			deletions: events.filter(({ kind }) => kind === EventKind.DELETION),
			freezes: data.shared.freeze_events,
			undetermined,
		},
		onSelectTime: (timeS) => player.goToFrame(timeline.nearestFrame(timeS)),
	});
	const capturer = new FrameCapturer(source.url, timeline, player.originS);
	report = { timeline, list, charts, capturer, selected: null };
	controls.setTimeline(timeline);
	if (events.length > 0) {
		selectEvent(events[0]);
	}
}

const FAILURE_REASONS = Object.freeze({
	[SessionOutcome.INTERRUPTED]:
		"FrameGuard 中止了這次分析，沒有產生結果。請確認程式仍在執行後重新分析。",
	[SessionOutcome.STALLED]:
		"影片上傳停住，沒有產生結果。請重新分析；若仍停住，請重新啟動 FrameGuard。",
	[SessionOutcome.FILE_UNREADABLE]:
		"影片檔案在選取後被修改、移動或無法讀取，沒有產生結果。請按「選擇其他影片」重新選擇這部影片。",
});

function describeFailure({ type, message, isCleanupConfirmed = true }) {
	const reason = FAILURE_REASONS[type] ?? message;
	return isCleanupConfirmed ? reason : `${reason}${CLEANUP_UNCONFIRMED_TEXT}`;
}

function showOutcome(outcome) {
	if (outcome.type === SessionOutcome.RESULT) {
		clearAlert();
		showReport(outcome.data);
		if (player.hasFailed) {
			reportPlaybackError(video.error);
		}
		return;
	}
	if (outcome.cause) {
		console.error(outcome.cause);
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
replayButton.addEventListener("click", () => {
	player.replay(report.selected).catch(reportPlaybackError);
});
byId("open-details").addEventListener("click", () => details.showModal());
byId("close-details").addEventListener("click", () => details.close());
for (const id of ["choose-another", "restart"]) {
	byId(id).addEventListener("click", () => {
		clearAlert();
		reset();
	});
}
player.addEventListener("change", () => {
	const { frame, timeS } = player.state;
	report?.charts.showPosition(timeS);
	comparison.markFrame(frame);
});
player.addEventListener("failed", () => reportPlaybackError(video.error));
window.addEventListener("pagehide", reset);

replayButton.textContent = `重播前後 ${REPLAY_MARGIN_S} 秒`;
clearResults();
