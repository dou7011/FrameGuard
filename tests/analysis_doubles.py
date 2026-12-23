import os
import shutil
import time
from collections.abc import Callable
from pathlib import Path

import pytest

from config import DetectionConfig
from detectors.analyzer import AnalysisCancelledError, Progress, Stage
from detectors.errors import ErrorCode, VideoError
from detectors.flow import ModelNotReadyError

FRAME_COUNT = 17
PAIR_COUNT = FRAME_COUNT - 1
LONG_WAIT_S = 120
SECRET = "secret-detail"


def block_removal(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(path: Path, *arguments: object, **options: object) -> None:
        raise PermissionError(f"{SECRET} {path}")

    monkeypatch.setattr(shutil, "rmtree", refuse)


Report = Callable[[Progress], None]
IsCancelled = Callable[[], bool]


def make_result_data() -> dict[str, object]:
    def make_method() -> dict[str, object]:
        return {
            "device": "cpu",
            "motion": [0.5] * PAIR_COUNT,
            "thresholds": {"motion": [None] * PAIR_COUNT},
            "deletion_events": [],
            "boundary_candidates": [],
            "flow_elapsed_s": 0.1,
            "flow_pairs_per_second": 160.0,
        }

    return {
        "status": "none_detected",
        "video": {
            "width": 320,
            "height": 180,
            "fps": 30.0,
            "frame_count": FRAME_COUNT,
            "duration_s": FRAME_COUNT / 30,
            "pts_s": [index / 30 for index in range(FRAME_COUNT)],
        },
        "shared": {
            "diff": [1.0] * PAIR_COUNT,
            "ssim": [0.9] * PAIR_COUNT,
            "thresholds": {"diff": [None] * PAIR_COUNT, "ssim_loss": [None] * PAIR_COUNT},
            "freeze_events": [],
            "undetermined_intervals": [],
        },
        "methods": {"farneback": make_method(), "raft_small": make_method()},
        "timing": {
            "total_analysis_s": 3.0,
            "model_load_s": 0.5,
            "preprocessing_s": 0.1,
            "analysis_fps": 5.67,
        },
        "warnings": [],
    }


class FakeResult:
    def __init__(self, data: dict[str, object]) -> None:
        self.data = data

    def to_dict(self) -> dict[str, object]:
        return self.data


def report_stage(report: Report, stage: Stage, completed_pairs: int = 0) -> None:
    total_pairs = None if stage == Stage.VALIDATING else PAIR_COUNT
    report(Progress(stage, completed_pairs, total_pairs, completed_pairs / 10, "cpu"))


def report_every_stage(report: Report) -> None:
    report_stage(report, Stage.VALIDATING)
    report_stage(report, Stage.PREPARING_MODEL)
    for completed_pairs in range(PAIR_COUNT + 1):
        report_stage(report, Stage.ANALYSIS, completed_pairs)
    report_stage(report, Stage.SUMMARIZING, PAIR_COUNT)


def succeed(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    assert path.stat().st_size > 0
    report_every_stage(report)
    return FakeResult(make_result_data())


def run_until_cancelled(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    report_stage(report, Stage.ANALYSIS, 1)
    with path.open("rb"):
        while not is_cancelled():
            time.sleep(0.01)
    raise AnalysisCancelledError


def ignore_cancellation(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    report_stage(report, Stage.ANALYSIS, 1)
    with path.open("rb"):
        time.sleep(LONG_WAIT_S)
    raise AssertionError


def work_silently(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    time.sleep(1)
    return FakeResult(make_result_data())


def fail_flow(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    report_stage(report, Stage.ANALYSIS, 3)
    raise RuntimeError(f"{SECRET} {path}")


def lose_model(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    raise ModelNotReadyError(f"{SECRET} {path}")


def run_out_of_memory(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    raise MemoryError(f"{SECRET} {path}")


def reject_frame_rate(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    report_stage(report, Stage.VALIDATING)
    raise VideoError(ErrorCode.VFR_UNSUPPORTED)


def crash(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    report_stage(report, Stage.ANALYSIS, 1)
    os._exit(3)


def return_nan(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    data = make_result_data()
    data["shared"]["diff"][0] = float("nan")
    return FakeResult(data)


def rename_deletion_events(
    path: Path, config: DetectionConfig, report: Report, is_cancelled: IsCancelled
) -> FakeResult:
    data = make_result_data()
    for method in data["methods"].values():
        method["deletions"] = method.pop("deletion_events")
    return FakeResult(data)
