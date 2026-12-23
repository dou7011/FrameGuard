import argparse
import json
import sys
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from itertools import islice
from pathlib import Path

from config import DEFAULT_CONFIG, DetectionConfig
from detectors.console import print_file_error, use_utf8_output
from detectors.errors import ErrorCode, VideoError
from detectors.events import (
    DeletionEvent,
    DetectionResult,
    Feature,
    FeatureSeries,
    IntervalEvent,
    Method,
    Status,
    Thresholds,
    detect_events,
)
from detectors.features import compute_shared
from detectors.flow import (
    Device,
    ModelNotReadyError,
    RaftRunner,
    choose_device,
    compute_farneback,
)
from detectors.video import Frame, VideoInfo, iter_frames, probe_video

VIDEO_FILE_ADVICE = "請確認影片路徑與讀取權限後再試。"
RETRY_ADVICE = "請關閉其他佔用記憶體的程式後重試；若仍失敗，請保留此訊息以便查明原因。"


class Stage(StrEnum):
    VALIDATING = "validating"
    PREPARING_MODEL = "preparing_model"
    ANALYSIS = "analysis"
    SUMMARIZING = "summarizing"


class AnalysisCancelledError(Exception):
    pass


@dataclass(frozen=True)
class Progress:
    stage: Stage
    completed_pairs: int
    total_pairs: int | None
    elapsed_s: float
    device: Device


@dataclass(frozen=True)
class SharedResult:
    diff: Sequence[float]
    ssim: Sequence[float]
    thresholds: Mapping[Feature, Thresholds]
    freeze_events: tuple[IntervalEvent, ...]
    undetermined_intervals: tuple[IntervalEvent, ...]


@dataclass(frozen=True)
class MethodResult:
    device: Device
    motion: Sequence[float]
    thresholds: Mapping[Feature, Thresholds]
    deletion_events: tuple[DeletionEvent, ...]
    boundary_candidates: tuple[DeletionEvent, ...]
    flow_elapsed_s: float
    flow_pairs_per_second: float | None


@dataclass(frozen=True)
class Timing:
    total_analysis_s: float
    model_load_s: float
    preprocessing_s: float
    analysis_fps: float | None


@dataclass(frozen=True)
class AnalysisResult:
    status: Status
    video: VideoInfo
    shared: SharedResult
    methods: Mapping[Method, MethodResult]
    timing: Timing
    warnings: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class _Stopwatch:
    def __init__(self) -> None:
        self.elapsed_s = 0.0

    @contextmanager
    def measure(self) -> Iterator[None]:
        started = time.perf_counter()
        try:
            yield
        finally:
            self.elapsed_s += time.perf_counter() - started


@dataclass
class _Measurements:
    diff: list[float] = field(default_factory=list)
    ssim: list[float] = field(default_factory=list)
    motions: dict[Method, list[float]] = field(
        default_factory=lambda: {method: [] for method in Method}
    )
    flow_clocks: dict[Method, _Stopwatch] = field(
        default_factory=lambda: {method: _Stopwatch() for method in Method}
    )
    preprocessing: _Stopwatch = field(default_factory=_Stopwatch)
    model_load: _Stopwatch = field(default_factory=_Stopwatch)
    warnings: list[str] = field(default_factory=list)


def _per_second(count: int, elapsed_s: float) -> float | None:
    return count / elapsed_s if elapsed_s > 0 else None


def _build_method_result(
    method: Method, device: Device, measured: _Measurements, detection: DetectionResult
) -> MethodResult:
    motion = measured.motions[method]
    elapsed_s = measured.flow_clocks[method].elapsed_s
    detected = detection.methods[method]
    return MethodResult(
        device=device,
        motion=motion,
        thresholds={Feature.MOTION: detected.motion_thresholds},
        deletion_events=detected.deletion_events,
        boundary_candidates=detected.boundary_candidates,
        flow_elapsed_s=elapsed_s,
        flow_pairs_per_second=_per_second(len(motion), elapsed_s),
    )


def _iter_pairs(path: Path, preprocessing: _Stopwatch) -> Iterator[tuple[Frame, Frame]]:
    with closing(iter_frames(path)) as frames:
        with preprocessing.measure():
            previous = next(frames)
        while True:
            with preprocessing.measure():
                current = next(frames, None)
            if current is None:
                return
            yield previous, current
            previous = current


class _Analysis:
    def __init__(
        self,
        path: Path,
        on_progress: Callable[[Progress], None],
        is_cancelled: Callable[[], bool],
    ) -> None:
        self.path = path
        self.on_progress = on_progress
        self.is_cancelled = is_cancelled
        self.started = time.perf_counter()
        self.measured = _Measurements()
        self.device = Device(choose_device().type)
        self.total_pairs: int | None = None

    def run(self, config: DetectionConfig) -> AnalysisResult:
        self._stop_if_cancelled()
        self._report(Stage.VALIDATING)
        with self.measured.preprocessing.measure():
            info = probe_video(self.path, on_frame=self._stop_if_cancelled)
        self.total_pairs = info.frame_count - 1

        self._stop_if_cancelled()
        self._report(Stage.PREPARING_MODEL)
        with self.measured.model_load.measure():
            runner = RaftRunner()
        if runner.device.type != self.device:
            self.device = Device(runner.device.type)
            self.measured.warnings.append(
                f"顯示卡無法載入 RAFT 模型，已改用 {self.device.upper()} 運算。"
            )

        self._report(Stage.ANALYSIS)
        self._measure_pairs(runner)
        self._stop_if_cancelled()
        self._report(Stage.SUMMARIZING, self.total_pairs)
        return self._build_result(info, config)

    def _report(self, stage: Stage, completed_pairs: int = 0) -> None:
        elapsed_s = time.perf_counter() - self.started
        self.on_progress(Progress(stage, completed_pairs, self.total_pairs, elapsed_s, self.device))

    def _stop_if_cancelled(self) -> None:
        if self.is_cancelled():
            raise AnalysisCancelledError

    def _measure_pairs(self, runner: RaftRunner) -> None:
        measured = self.measured
        with closing(_iter_pairs(self.path, measured.preprocessing)) as pairs:
            for previous, current in pairs:
                self._stop_if_cancelled()
                with measured.preprocessing.measure():
                    shared = compute_shared(previous.gray, current.gray)
                measured.diff.append(shared.diff)
                measured.ssim.append(shared.ssim)

                with measured.flow_clocks[Method.FARNEBACK].measure():
                    motion = compute_farneback(previous.gray, current.gray)
                measured.motions[Method.FARNEBACK].append(motion)

                self._stop_if_cancelled()
                self._measure_raft(runner, previous, current)
                if runner.device.type != self.device:
                    self.device = Device(runner.device.type)
                    self._recompute_raft(runner, current.index)
                self._report(Stage.ANALYSIS, current.index)
        if len(measured.diff) != self.total_pairs:
            raise VideoError(ErrorCode.DECODE_FAILED)

    def _measure_raft(self, runner: RaftRunner, previous: Frame, current: Frame) -> None:
        with self.measured.flow_clocks[Method.RAFT_SMALL].measure():
            motion = runner.compute(previous.rgb, current.rgb)
        self.measured.motions[Method.RAFT_SMALL].append(motion)

    def _recompute_raft(self, runner: RaftRunner, last_frame: int) -> None:
        measured = self.measured
        measured.warnings.append(
            f"顯示卡運算失敗或記憶體不足，RAFT 已改用 {self.device.upper()} 從頭重新計算。"
        )
        measured.motions[Method.RAFT_SMALL] = []
        measured.flow_clocks[Method.RAFT_SMALL] = _Stopwatch()
        with closing(_iter_pairs(self.path, measured.preprocessing)) as pairs:
            for previous, current in islice(pairs, last_frame):
                self._stop_if_cancelled()
                self._measure_raft(runner, previous, current)
                self._report(Stage.ANALYSIS, last_frame - 1)

    def _build_result(self, info: VideoInfo, config: DetectionConfig) -> AnalysisResult:
        measured = self.measured
        detection = detect_events(
            FeatureSeries(measured.diff, measured.ssim, measured.motions),
            info.pts_s,
            info.duration_s,
            config,
        )
        if detection.undetermined_intervals:
            count = len(detection.undetermined_intervals)
            measured.warnings.append(f"有 {count} 段無法判定區間，請回看標示的位置。")
        devices = {Method.FARNEBACK: Device.CPU, Method.RAFT_SMALL: self.device}
        methods = {
            method: _build_method_result(method, devices[method], measured, detection)
            for method in Method
        }
        total_analysis_s = time.perf_counter() - self.started
        return AnalysisResult(
            status=detection.status,
            video=info,
            shared=SharedResult(
                diff=measured.diff,
                ssim=measured.ssim,
                thresholds={
                    Feature.DIFF: detection.diff_thresholds,
                    Feature.SSIM_LOSS: detection.ssim_loss_thresholds,
                },
                freeze_events=detection.freeze_events,
                undetermined_intervals=detection.undetermined_intervals,
            ),
            methods=methods,
            timing=Timing(
                total_analysis_s=total_analysis_s,
                model_load_s=measured.model_load.elapsed_s,
                preprocessing_s=measured.preprocessing.elapsed_s,
                analysis_fps=_per_second(info.frame_count, total_analysis_s),
            ),
            warnings=tuple(measured.warnings),
        )


def analyze_video(
    path: Path,
    config: DetectionConfig,
    on_progress: Callable[[Progress], None],
    is_cancelled: Callable[[], bool],
) -> AnalysisResult:
    return _Analysis(path, on_progress, is_cancelled).run(config)


def _print_progress(progress: Progress) -> None:
    if progress.stage == Stage.ANALYSIS:
        print(
            f"\r已完成 {progress.completed_pairs}/{progress.total_pairs} 組影格",
            end="",
            file=sys.stderr,
            flush=True,
        )
    elif progress.stage == Stage.SUMMARIZING:
        print(file=sys.stderr)


def main(arguments: Sequence[str] | None = None) -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser(description="分析一部影片，將結果以 JSON 輸出到標準輸出")
    parser.add_argument("video", type=Path, help="固定幀率 H.264 MP4 影片")
    video_path = parser.parse_args(arguments).video
    try:
        result = analyze_video(video_path, DEFAULT_CONFIG, _print_progress, lambda: False)
    except (VideoError, ModelNotReadyError) as error:
        print(f"\n分析未完成：{error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(file=sys.stderr)
        print_file_error(error, VIDEO_FILE_ADVICE)
        return 1
    except RuntimeError as error:
        print(f"\n分析未完成（{error}）。{RETRY_ADVICE}", file=sys.stderr)
        return 1
    print(json.dumps(result.to_dict(), ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
