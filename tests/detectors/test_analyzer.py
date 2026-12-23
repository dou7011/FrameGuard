import json
from collections.abc import Callable
from itertools import count
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import torch

import detectors.analyzer as analyzer
from config import DEFAULT_CONFIG
from detectors.analyzer import (
    AnalysisCancelledError,
    AnalysisResult,
    Progress,
    Stage,
    analyze_video,
)
from detectors.errors import ErrorCode, VideoError
from detectors.events import Status
from detectors.flow import ModelNotReadyError, is_raft_cache_ready
from tests.video_factory import (
    paint_indexed_frame,
    paint_static_frame,
    paint_textured_walker,
    write_video,
)

FRAME_COUNT = 20
PAIR_COUNT = FRAME_COUNT - 1


class FakeFlows:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.shapes: dict[str, tuple[int, ...]] = {}
        self.device = SimpleNamespace(type="cpu")
        self.is_model_loaded = False
        self.raft_values = {"cpu": 1.0}
        self.before_raft: Callable[[int], None] = lambda pair: None

    def farneback(self, previous: np.ndarray, current: np.ndarray) -> float:
        self.calls.append("farneback")
        self.shapes["farneback"] = current.shape
        return 1.0

    def create_runner(self) -> "FakeFlows":
        self.is_model_loaded = True
        return self

    def compute(self, previous: np.ndarray, current: np.ndarray) -> float:
        self.before_raft(self.calls.count("raft") + 1)
        self.calls.append("raft")
        self.shapes["raft"] = current.shape
        return self.raft_values[self.device.type]


@pytest.fixture
def flows(monkeypatch: pytest.MonkeyPatch) -> FakeFlows:
    fake = FakeFlows()
    monkeypatch.setattr(analyzer, "compute_farneback", fake.farneback)
    monkeypatch.setattr(analyzer, "RaftRunner", fake.create_runner)
    monkeypatch.setattr(analyzer, "choose_device", lambda: fake.device)
    return fake


@pytest.fixture
def moving_video(tmp_path: Path) -> Path:
    return write_video(tmp_path / "private-name.mp4", FRAME_COUNT, paint=paint_indexed_frame)


def analyze(
    path: Path,
    on_progress: Callable[[Progress], None] = lambda progress: None,
    is_cancelled: Callable[[], bool] = lambda: False,
) -> AnalysisResult:
    return analyze_video(path, DEFAULT_CONFIG, on_progress, is_cancelled)


def test_result_matches_the_documented_structure(flows: FakeFlows, moving_video: Path) -> None:
    data = json.loads(json.dumps(analyze(moving_video).to_dict(), allow_nan=False))

    assert set(data) == {"status", "video", "shared", "methods", "timing", "warnings"}
    assert set(data["video"]) == {"width", "height", "fps", "frame_count", "duration_s", "pts_s"}
    assert len(data["video"]["pts_s"]) == FRAME_COUNT
    shared = data["shared"]
    assert {"diff", "ssim", "thresholds", "freeze_events", "undetermined_intervals"} == set(shared)
    assert set(shared["thresholds"]) == {"diff", "ssim_loss"}
    assert set(data["methods"]) == {"farneback", "raft_small"}
    series = [shared["diff"], shared["ssim"], *shared["thresholds"].values()]
    for method in data["methods"].values():
        assert set(method) == {
            "device",
            "motion",
            "thresholds",
            "deletion_events",
            "boundary_candidates",
            "flow_elapsed_s",
            "flow_pairs_per_second",
        }
        assert method["device"] == "cpu"
        series += [method["motion"], method["thresholds"]["motion"]]
    assert {len(values) for values in series} == {PAIR_COUNT}
    assert set(data["timing"]) == {
        "total_analysis_s",
        "model_load_s",
        "preprocessing_s",
        "analysis_fps",
    }


def test_result_does_not_contain_the_local_path(flows: FakeFlows, moving_video: Path) -> None:
    text = json.dumps(analyze(moving_video).to_dict())

    assert moving_video.stem not in text
    assert moving_video.parent.name not in text


def test_total_time_covers_every_measured_part(flows: FakeFlows, moving_video: Path) -> None:
    result = analyze(moving_video)

    timing = result.timing
    flow_s = sum(method.flow_elapsed_s for method in result.methods.values())
    assert timing.preprocessing_s > 0
    assert timing.total_analysis_s >= timing.preprocessing_s + timing.model_load_s + flow_s
    assert timing.analysis_fps == pytest.approx(FRAME_COUNT / timing.total_analysis_s)


def test_pair_is_counted_only_after_both_flows_finish(flows: FakeFlows, moving_video: Path) -> None:
    calls_at_progress: list[tuple[int, int, int]] = []

    def record(progress: Progress) -> None:
        if progress.stage == Stage.ANALYSIS and progress.completed_pairs:
            farneback, raft = flows.calls.count("farneback"), flows.calls.count("raft")
            calls_at_progress.append((progress.completed_pairs, farneback, raft))
            assert progress.total_pairs == PAIR_COUNT

    analyze(moving_video, on_progress=record)

    assert calls_at_progress == [(pair, pair, pair) for pair in range(1, PAIR_COUNT + 1)]


def test_stages_are_reported_in_order(flows: FakeFlows, moving_video: Path) -> None:
    stages: list[Stage] = []

    analyze(moving_video, on_progress=lambda progress: stages.append(progress.stage))

    assert list(dict.fromkeys(stages)) == list(Stage)


def test_raft_receives_rgb_and_farneback_receives_gray(
    flows: FakeFlows, moving_video: Path
) -> None:
    analyze(moving_video)

    assert flows.shapes == {"farneback": (180, 320), "raft": (180, 320, 3)}


def test_cancellation_after_a_pair_stops_before_the_next_one(
    flows: FakeFlows, moving_video: Path
) -> None:
    completed: list[int] = []

    with pytest.raises(AnalysisCancelledError):
        analyze(
            moving_video,
            on_progress=lambda progress: completed.append(progress.completed_pairs),
            is_cancelled=lambda: bool(completed) and completed[-1] == 5,
        )

    assert flows.calls == ["farneback", "raft"] * 5


def test_cancellation_between_flows_skips_raft(flows: FakeFlows, moving_video: Path) -> None:
    with pytest.raises(AnalysisCancelledError):
        analyze(moving_video, is_cancelled=lambda: bool(flows.calls))

    assert flows.calls == ["farneback"]


def test_cancellation_during_the_last_pair_returns_no_result(
    flows: FakeFlows, moving_video: Path
) -> None:
    with pytest.raises(AnalysisCancelledError):
        analyze(moving_video, is_cancelled=lambda: flows.calls.count("raft") == PAIR_COUNT)


def test_cancellation_before_start_does_not_load_the_model(
    flows: FakeFlows, moving_video: Path
) -> None:
    with pytest.raises(AnalysisCancelledError):
        analyze(moving_video, is_cancelled=lambda: True)

    assert not flows.is_model_loaded


def test_cancellation_while_the_video_is_validated_stops_before_the_model_is_prepared(
    flows: FakeFlows, moving_video: Path
) -> None:
    checks = count(1)
    stages = []

    with pytest.raises(AnalysisCancelledError):
        analyze(
            moving_video,
            on_progress=lambda progress: stages.append(progress.stage),
            is_cancelled=lambda: next(checks) == 5,
        )

    assert stages == [Stage.VALIDATING]
    assert not flows.is_model_loaded


def test_video_can_be_deleted_after_cancellation(flows: FakeFlows, moving_video: Path) -> None:
    with pytest.raises(AnalysisCancelledError):
        analyze(moving_video, is_cancelled=lambda: bool(flows.calls))

    moving_video.unlink()

    assert not moving_video.exists()


def test_raft_failure_fails_the_whole_analysis(flows: FakeFlows, moving_video: Path) -> None:
    def fail(pair: int) -> None:
        raise RuntimeError("CPU推論失敗")

    flows.before_raft = fail

    with pytest.raises(RuntimeError, match="CPU推論失敗"):
        analyze(moving_video)


def test_missing_model_is_reported_as_not_ready(
    flows: FakeFlows, moving_video: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail() -> None:
        raise ModelNotReadyError("MODEL_NOT_READY")

    monkeypatch.setattr(analyzer, "RaftRunner", fail)

    with pytest.raises(ModelNotReadyError):
        analyze(moving_video)


def test_unsupported_video_is_rejected_before_loading_the_model(
    flows: FakeFlows, tmp_path: Path
) -> None:
    path = write_video(tmp_path / "short.mp4", 10)

    with pytest.raises(VideoError) as caught:
        analyze(path)

    assert caught.value.code == ErrorCode.VIDEO_TOO_SHORT
    assert not flows.is_model_loaded


def switch_to_cpu_at(flows: FakeFlows, switch_pair: int) -> None:
    flows.device = SimpleNamespace(type="cuda")

    def switch_device(pair: int) -> None:
        if pair == switch_pair:
            flows.device = SimpleNamespace(type="cpu")

    flows.before_raft = switch_device
    flows.raft_values = {"cuda": 2.0, "cpu": 1.0}


@pytest.mark.parametrize("switch_pair", [1, 5, PAIR_COUNT])
def test_switching_to_cpu_recomputes_every_raft_pair(
    flows: FakeFlows, moving_video: Path, switch_pair: int
) -> None:
    switch_to_cpu_at(flows, switch_pair)

    result = analyze(moving_video)

    raft = result.methods["raft_small"]
    assert raft.device == "cpu"
    assert raft.motion == [1.0] * PAIR_COUNT
    assert flows.calls.count("farneback") == PAIR_COUNT
    assert any("CPU" in warning and "重新計算" in warning for warning in result.warnings)


def test_card_that_cannot_load_the_model_is_reported_once(
    flows: FakeFlows, moving_video: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(analyzer, "choose_device", lambda: SimpleNamespace(type="cuda"))

    result = analyze(moving_video)

    assert result.methods["raft_small"].device == "cpu"
    assert flows.calls.count("raft") == PAIR_COUNT
    assert [warning for warning in result.warnings if "CPU" in warning] == [
        "顯示卡無法載入 RAFT 模型，已改用 CPU 運算。"
    ]


def test_progress_never_goes_back_while_raft_is_recomputed(
    flows: FakeFlows, moving_video: Path
) -> None:
    switch_to_cpu_at(flows, 5)
    completed: list[int] = []

    analyze(moving_video, on_progress=lambda progress: completed.append(progress.completed_pairs))

    assert completed == sorted(completed)
    assert completed[-1] == PAIR_COUNT


def test_cancellation_while_raft_is_recomputed_stops_immediately(
    flows: FakeFlows, moving_video: Path
) -> None:
    switch_to_cpu_at(flows, 10)

    with pytest.raises(AnalysisCancelledError):
        analyze(moving_video, is_cancelled=lambda: flows.calls.count("raft") == 13)

    assert flows.calls.count("raft") == 13


def test_static_video_is_insufficient_evidence_with_a_warning(
    flows: FakeFlows, tmp_path: Path
) -> None:
    result = analyze(write_video(tmp_path / "still.mp4", 40, paint=paint_static_frame))

    assert result.status == Status.INSUFFICIENT_EVIDENCE
    assert result.shared.undetermined_intervals
    assert any("無法判定區間" in warning for warning in result.warnings)


def test_narrowest_supported_video_has_only_numeric_similarity(
    flows: FakeFlows, tmp_path: Path
) -> None:
    path = write_video(tmp_path / "narrow.mp4", FRAME_COUNT, size=(640, 14))

    result = analyze(path)

    assert all(isinstance(value, float) for value in result.shared.ssim)
    assert None not in result.shared.thresholds["ssim_loss"]


def test_command_line_blames_the_model_when_its_weights_cannot_be_read(
    moving_video: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    checkpoints = tmp_path / "hub" / "checkpoints"
    checkpoints.mkdir(parents=True)
    (checkpoints / "raft_small_C_T_V2-01064c6d.pth").write_bytes(b"broken")
    monkeypatch.setattr(torch.hub, "get_dir", lambda: str(tmp_path / "hub"))

    assert analyzer.main([str(moving_video)]) == 1

    output = capsys.readouterr()
    assert output.out == ""
    assert "權重" in output.err
    assert "影片路徑" not in output.err


def test_command_line_prints_only_the_result_json(
    flows: FakeFlows, moving_video: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert analyzer.main([str(moving_video)]) == 0

    data = json.loads(capsys.readouterr().out)
    assert data["video"]["frame_count"] == FRAME_COUNT
    assert set(data["methods"]) == {"farneback", "raft_small"}


def test_command_line_explains_an_unsupported_video(
    flows: FakeFlows, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_video(tmp_path / "short.mp4", 10)

    assert analyzer.main([str(path)]) == 1

    output = capsys.readouterr()
    assert output.out == ""
    assert "有效影格少於" in output.err


def test_command_line_explains_a_missing_file(
    flows: FakeFlows, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert analyzer.main([str(tmp_path / "missing.mp4")]) == 1

    output = capsys.readouterr()
    assert output.out == ""
    assert "missing.mp4" in output.err
    assert "影片路徑" in output.err


def test_command_line_reports_a_failed_method_without_a_result(
    flows: FakeFlows, moving_video: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail(pair: int) -> None:
        raise RuntimeError("CPU推論失敗")

    flows.before_raft = fail

    assert analyzer.main([str(moving_video)]) == 1

    output = capsys.readouterr()
    assert output.out == ""
    assert "分析未完成" in output.err


@pytest.mark.real_raft
def test_deleted_clip_is_analyzed_by_both_real_flows(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    record_property: Callable[[str, object], None],
) -> None:
    if not is_raft_cache_ready():
        pytest.fail("RAFT 權重尚未準備，請先執行 python -m scripts.prepare_model")
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

    def paint_with_deletion(index: int, width: int, height: int) -> np.ndarray:
        return paint_textured_walker(index if index < 24 else index + 15, width, height)

    path = write_video(tmp_path / "deleted.mp4", 45, size=(160, 96), paint=paint_with_deletion)

    data = json.loads(json.dumps(analyze(path).to_dict(), allow_nan=False))

    assert len(data["video"]["pts_s"]) == 45
    assert len(data["shared"]["diff"]) == len(data["shared"]["ssim"]) == 44
    for name, method in data["methods"].items():
        assert method["device"] == "cpu"
        assert len(method["motion"]) == 44
        assert max(method["motion"]) > 0
        assert method["flow_elapsed_s"] > 0
        frames = [event["frame"] for event in method["deletion_events"]]
        record_property(f"{name}_deletion_frames", frames)
        print(f"{name}: 刪幀接點 24，檢出 {frames}")
    assert data["methods"]["farneback"]["motion"] != data["methods"]["raft_small"]["motion"]
