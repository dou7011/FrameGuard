import csv
import hashlib
import json
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest

from config import DetectionConfig
from detectors.analyzer import AnalysisResult
from detectors.errors import ERROR_MESSAGES, ErrorCode, VideoError
from detectors.flow import ModelNotReadyError
from experiments import evaluate, measurement, tuning
from experiments.environment import Hardware
from experiments.evaluate import EvaluationError, evaluate_dataset, main
from experiments.pipelines import (
    FIXED_SETTINGS,
    FREEZE_SCALES,
    Condition,
    Pipeline,
    Settings,
    reset_thresholds,
)
from experiments.splits import Split
from tests.experiments.scenes import Scene
from tests.video_factory import paint_textured_walker, write_video

FRAME_COUNT = Scene().frame_count
METRIC_FILES = ("metrics.json", "metrics.csv", "cases.csv")
DELETION = {"kind": "deletion", "frame": 60}
FREEZE = {"kind": "freeze", "start_frame": 50, "end_frame_exclusive": 80}
VERSIONS = {
    "normal": (Scene(), 0, []),
    "deletion_15": (Scene().jump(60), 15, [DELETION]),
    "freeze_15": (Scene().freeze(50, 80), 15, [FREEZE]),
}


class FakeDataset:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.scenes: dict[str, Scene | BaseException] = {}
        self.versions: list[dict[str, object]] = []
        self.analyzed: list[str] = []
        (root / "videos").mkdir(parents=True)

    def add(
        self,
        variant: str,
        scene: Scene | BaseException | None = None,
        split: Split = Split.TEST,
        is_low_discernibility: bool = False,
    ) -> str:
        default_scene, length, events = VERSIONS[variant]
        name = f"{split}{len(self.versions)}_{variant}.mp4"
        self.scenes[name] = scene or default_scene
        (self.root / "videos" / name).write_text(name, encoding="utf-8")
        self.versions.append(
            {
                "file": f"videos/{name}",
                "source_id": "source",
                "split": str(split),
                "variant": variant,
                "is_low_discernibility": is_low_discernibility,
                "modified_length": length,
                "frame_count": FRAME_COUNT,
                "sha256": hashlib.sha256(name.encode()).hexdigest(),
                "events": events,
            }
        )
        return f"videos/{name}"

    def analyze(self, path: Path) -> AnalysisResult:
        self.analyzed.append(path.name)
        scene = self.scenes[path.name]
        if isinstance(scene, BaseException):
            raise scene
        return scene.analysis_result()

    def run(
        self,
        output: str = "out",
        split: Split = Split.TEST,
        settings: Settings = FIXED_SETTINGS,
        tuning: str | None = None,
    ) -> dict:
        document = {"schema_version": 1, "seed": 42, "versions": self.versions}
        (self.root / "annotations.json").write_text(json.dumps(document), encoding="utf-8")
        tuning_path = self.root / tuning / "tuning.json" if tuning else None
        evaluate_dataset(self.root, split, self.root / output, settings, self.analyze, tuning_path)
        return self.load(output, "metrics.json")

    def load(self, output: str, name: str) -> dict:
        return json.loads((self.root / output / name).read_text(encoding="utf-8"))

    def rows(self, name: str, output: str = "out") -> list[dict[str, str]]:
        with (self.root / output / name).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))


@pytest.fixture
def dataset(tmp_path: Path, machine_without_card: None) -> FakeDataset:
    return FakeDataset(tmp_path / "data")


def test_report_scores_each_pipeline_by_event_kind_and_variant(dataset: FakeDataset) -> None:
    for variant in VERSIONS:
        dataset.add(variant)

    pipelines = dataset.run()["pipelines"]

    main_rule = pipelines["raft_small_ssim"]
    assert main_rule["event_kind"] == "deletion"
    assert (main_rule["overall"]["tp"], main_rule["overall"]["fp"]) == (1, 0)
    assert main_rule["by_variant"]["deletion_15"]["f1"] == 1
    assert main_rule["by_variant"]["freeze_15"]["f1"] == "N/A"
    assert pipelines["freeze"]["by_variant"]["freeze_15"]["tp"] == 1


@pytest.mark.parametrize("pipeline", ["freeze_diff", "freeze_ssim"])
def test_freeze_baselines_are_scored_as_freeze_events(dataset: FakeDataset, pipeline: str) -> None:
    dataset.add("freeze_15")
    dataset.add("normal", Scene().freeze(50, 80))

    report = dataset.run()["pipelines"][pipeline]

    assert report["event_kind"] == "freeze"
    assert (report["overall"]["tp"], report["overall"]["fp"]) == (1, 1)
    assert report["overall"]["mean_iou"] == 1
    assert report["normal_false_positive_ratio"] == 1
    cases = [
        (row["start_frame"], row["end_frame_exclusive"])
        for row in dataset.rows("cases.csv")
        if (row["condition"], row["pipeline"]) == ("main", pipeline)
    ]
    assert cases == [("50", "80")]


def test_unsuppressed_deletions_are_reported_apart_from_the_main_results(
    dataset: FakeDataset,
) -> None:
    dataset.add("deletion_15")
    frozen = dataset.add("freeze_15", Scene().freeze(50, 80).jump(50).jump(80))

    metrics = dataset.run()

    supplementary = metrics["supplementary"]["unsuppressed_boundaries"]
    assert supplementary.keys() == {
        name for name, report in metrics["pipelines"].items() if report["event_kind"] == "deletion"
    }
    for name, report in supplementary.items():
        assert (report["overall"]["tp"], report["overall"]["fp"]) == (1, 2)
        assert report["by_variant"]["freeze_15"]["fp"] == 2
        assert metrics["pipelines"][name]["overall"]["fp"] == 0
    cases = [
        (row["file"], row["outcome"], row["start_frame"])
        for row in dataset.rows("cases.csv")
        if (row["condition"], row["pipeline"]) == ("unsuppressed_boundaries", "diff")
    ]
    assert cases == [(frozen, "false_positive", "50"), (frozen, "false_positive", "80")]


def test_short_freezes_are_missed_only_in_the_half_second_results(dataset: FakeDataset) -> None:
    dataset.add("freeze_15")
    dataset.add("normal", Scene().freeze(50, 60))

    metrics = dataset.run()

    supplementary = metrics["supplementary"]["min_half_second"]
    assert supplementary.keys() == {"freeze", "freeze_diff", "freeze_ssim"}
    for name, report in supplementary.items():
        assert (report["overall"]["tp"], report["overall"]["fp"]) == (1, 0)
        assert report["normal_false_positive_ratio"] == 0
        assert metrics["pipelines"][name]["overall"]["fp"] == 1


def test_every_supplementary_condition_has_a_display_name() -> None:
    assert evaluate.CONDITION_NAMES.keys() == set(Condition) - {Condition.MAIN}


def test_metric_rows_name_the_condition_of_every_result(dataset: FakeDataset) -> None:
    dataset.add("normal")

    dataset.run()

    rows = [row for row in dataset.rows("metrics.csv") if row["variant"] == "all"]
    assert Counter(row["condition"] for row in rows) == {
        "main": 9,
        "unsuppressed_boundaries": 6,
        "min_half_second": 3,
    }


def test_false_positive_in_normal_video_is_reported_as_ratio(dataset: FakeDataset) -> None:
    dataset.add("normal")
    dataset.add("normal", Scene().jump(60, "diff"))

    pipelines = dataset.run()["pipelines"]

    assert pipelines["diff"]["normal_false_positive_ratio"] == 0.5
    assert pipelines["ssim"]["normal_false_positive_ratio"] == 0
    assert pipelines["diff"]["overall"]["fp"] == 1


def test_normal_ratio_without_normal_videos_is_not_applicable(dataset: FakeDataset) -> None:
    dataset.add("deletion_15")

    pipelines = dataset.run()["pipelines"]

    assert pipelines["diff"]["normal_false_positive_ratio"] == "N/A"


def test_insufficient_evidence_counts_as_a_miss(dataset: FakeDataset) -> None:
    dataset.add("freeze_15", Scene().still())
    dataset.add("normal")

    metrics = dataset.run()

    assert metrics["pipelines"]["freeze"]["overall"]["fn"] == 1
    assert metrics["pipelines"]["freeze"]["overall"]["tp"] == 0
    assert metrics["insufficient_evidence_ratio"] == 0.5


def test_failed_video_is_listed_and_excluded_from_processing_speed(dataset: FakeDataset) -> None:
    dataset.add("deletion_15")
    failed = dataset.add("deletion_15", VideoError(ErrorCode.DECODE_FAILED))

    metrics = dataset.run()

    assert metrics["failures"] == [
        {
            "file": failed,
            "variant": "deletion_15",
            "event_count": 1,
            "message": ERROR_MESSAGES[ErrorCode.DECODE_FAILED],
        }
    ]
    assert (metrics["video_count"], metrics["analyzed_count"]) == (2, 1)
    timing = dataset.load("out", "timing.json")
    assert [group["analysis_fps"] for group in timing["groups"]] == [120 / 10]
    assert [video["file"] for video in timing["videos"]] != [failed]
    assert len(timing["videos"]) == 1


def test_swapped_videos_of_equal_length_are_failures_without_analysis(
    dataset: FakeDataset,
) -> None:
    dataset.add("deletion_15")
    swapped = [dataset.add("normal"), dataset.add("freeze_15")]
    first, second = (dataset.root / name for name in swapped)
    first_content, second_content = first.read_bytes(), second.read_bytes()
    first.write_bytes(second_content)
    second.write_bytes(first_content)

    metrics = dataset.run()

    assert [failure["file"] for failure in metrics["failures"]] == swapped
    assert all("與標註不同" in failure["message"] for failure in metrics["failures"])
    assert dataset.analyzed == ["test0_deletion_15.mp4"]
    assert metrics["pipelines"]["raft_small_ssim"]["overall"]["tp"] == 1


def test_missing_video_is_a_failure(dataset: FakeDataset) -> None:
    dataset.add("deletion_15")
    missing = dataset.add("normal")
    (dataset.root / missing).unlink()

    metrics = dataset.run()

    [failure] = metrics["failures"]
    assert failure["file"] == missing
    assert "無法讀寫檔案" in failure["message"]
    assert "請確認" in failure["message"]
    assert str(dataset.root) not in failure["message"]


def test_unreadable_video_keeps_the_reason_without_a_system_error_code(
    dataset: FakeDataset,
) -> None:
    dataset.add("deletion_15")
    dataset.add("normal", OSError("disk gone"))

    [failure] = dataset.run()["failures"]

    assert "OSError" in failure["message"]
    assert "None" not in failure["message"]


def test_broken_analysis_is_reported_in_chinese_and_detailed_on_the_console(
    dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    detail = "D:\\a\\optflowgf.cpp:1116: error: Assertion failed"
    dataset.add("deletion_15")
    dataset.add("normal", RuntimeError(f"Farneback 計算失敗：{detail}"))

    [failure] = dataset.run()["failures"]

    assert "光流計算失敗" in failure["message"]
    assert "重試" in failure["message"]
    assert detail not in failure["message"]
    assert detail in capsys.readouterr().err


def test_timing_lists_both_flows_hardware_and_versions(dataset: FakeDataset) -> None:
    dataset.add("normal")

    dataset.run()

    timing = dataset.load("out", "timing.json")
    [group] = timing["groups"]
    assert group["hardware"]["processor"]
    assert group["flows"]["farneback"] == {"elapsed_s": 2.0, "pairs_per_second": 119 / 2}
    assert group["flows"]["raft_small"]["elapsed_s"] == 2.0
    assert timing["videos"][0]["device"] == "cpu"
    assert timing["packages"].keys() >= {"torch", "torchvision"}
    assert timing["source_revision"].keys() == {"commit", "has_uncommitted_changes"}


@pytest.mark.parametrize(
    ("source_size", "analysis_size"), [((1280, 720), "320x180"), ((64, 48), "64x48")]
)
def test_timing_reports_the_size_that_was_really_analyzed(
    dataset: FakeDataset, source_size: tuple[int, int], analysis_size: str
) -> None:
    dataset.add("normal", Scene(size=source_size))

    dataset.run()

    [video] = dataset.load("out", "timing.json")["videos"]
    assert video["source_size"] == "x".join(map(str, source_size))
    assert video["analysis_size"] == analysis_size


def test_speed_is_never_averaged_across_different_hardware(
    dataset: FakeDataset, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    card = Hardware("cpu", "card", "system")
    cards = iter([card, card, Hardware("cpu", "other card", "system")])
    monkeypatch.setattr(measurement, "current_hardware", lambda: next(cards))
    dataset.add("normal", Scene(device="cuda"))
    dataset.add("normal")
    dataset.add("normal", Scene(device="cuda"))

    dataset.run()

    groups = dataset.load("out", "timing.json")["groups"]
    assert [
        (group["hardware"]["gpu"], group["device"], group["is_cpu_fallback"], group["video_count"])
        for group in groups
    ] == [("card", "cuda", False, 1), ("card", "cpu", True, 1), ("other card", "cuda", False, 1)]
    messages = capsys.readouterr().err
    assert "test1_normal.mp4 完成（顯示卡失敗，已改用 CPU）" in messages
    assert "3 組不同的硬體或裝置" in messages


def test_cases_list_false_positives_and_misses(dataset: FakeDataset) -> None:
    missed = dataset.add("deletion_15", Scene())
    wrong = dataset.add("normal", Scene().jump(60, "diff"))

    dataset.run()

    cases = [
        (row["pipeline"], row["file"], row["outcome"], row["start_frame"])
        for row in dataset.rows("cases.csv")
    ]
    assert ("raft_small_ssim", missed, "miss", "60") in cases
    assert ("diff", wrong, "false_positive", "60") in cases
    assert ("ssim", wrong, "false_positive", "60") not in cases


def test_low_discernibility_versions_are_listed_and_still_scored(dataset: FakeDataset) -> None:
    faint = dataset.add("deletion_15", Scene(), is_low_discernibility=True)

    metrics = dataset.run()

    assert metrics["low_discernibility_files"] == [faint]
    assert metrics["pipelines"]["diff"]["overall"]["fn"] == 1


def test_only_requested_split_is_analyzed(dataset: FakeDataset) -> None:
    dataset.add("normal", split=Split.TUNE)
    dataset.add("normal", split=Split.TEST)

    dataset.run()

    assert dataset.analyzed == ["test1_normal.mp4"]


def test_tuning_report_is_written_only_for_the_tuning_split(dataset: FakeDataset) -> None:
    for split in Split:
        dataset.add("deletion_15", split=split)
        dataset.add("freeze_15", split=split)

    dataset.run("tune", Split.TUNE)
    dataset.run("test", Split.TEST)

    report = dataset.load("tune", "tuning.json")
    assert {"selected", "trials"} <= report.keys()
    assert "raft_small_min_delta" in report["selected"]["detection"]
    assert report["selected"]["freeze_baseline_limits"].keys() == {"freeze_diff", "freeze_ssim"}
    assert not (dataset.root / "test" / "tuning.json").exists()
    assert dataset.load("test", "metrics.json")["settings"]["detection"]["raft_small_min_delta"]


def test_tuning_without_any_analyzed_video_selects_nothing(
    dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    dataset.add("deletion_15", VideoError(ErrorCode.DECODE_FAILED), split=Split.TUNE)

    dataset.run(split=Split.TUNE)

    report = dataset.load("out", "tuning.json")
    assert report["selected"] is None
    assert report["trials"] == []
    assert report["untuned_event_kinds"] == ["deletion", "freeze"]
    assert "沒有成功分析的影片" in capsys.readouterr().err


def test_tuning_marks_event_kinds_without_samples_and_failed_videos(
    dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    dataset.add("deletion_15", split=Split.TUNE)
    dataset.add("freeze_15", VideoError(ErrorCode.DECODE_FAILED), split=Split.TUNE)

    dataset.run(split=Split.TUNE)

    report = dataset.load("out", "tuning.json")
    assert report["selected"]
    assert (report["analyzed_count"], report["failed_count"]) == (1, 1)
    assert report["untuned_event_kinds"] == ["freeze"]
    messages = capsys.readouterr().err
    assert all(message in messages for message in report["warnings"])
    assert any("凍結" in message for message in report["warnings"])
    assert any("1 部" in message for message in report["warnings"])


def test_complete_tuning_has_no_warnings_and_shows_progress(
    dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    dataset.add("deletion_15", split=Split.TUNE)
    dataset.add("freeze_15", split=Split.TUNE)

    dataset.run(split=Split.TUNE)

    report = dataset.load("out", "tuning.json")
    total = len(report["trials"])
    assert (report["warnings"], report["untuned_event_kinds"]) == ([], [])
    messages = capsys.readouterr().err
    assert "開始調參" in messages
    assert f"調參 {total}/{total}" in messages


def tuned_settings(dataset: FakeDataset) -> Settings:
    selected = dataset.load("tune", "tuning.json")["selected"]
    return Settings(
        detection=DetectionConfig(**selected["detection"]),
        baseline_min_deltas={
            Pipeline(name): value for name, value in selected["baseline_min_deltas"].items()
        },
        freeze_baseline_limits={
            Pipeline(name): value for name, value in selected["freeze_baseline_limits"].items()
        },
    )


@pytest.fixture
def tuned_dataset(dataset: FakeDataset) -> FakeDataset:
    for split in Split:
        dataset.add("deletion_15", split=split)
        dataset.add("freeze_15", split=split)
    dataset.run("tune", Split.TUNE)
    dataset.analyzed.clear()
    return dataset


def test_test_split_accepts_the_thresholds_selected_by_tuning(
    tuned_dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    settings = tuned_settings(tuned_dataset)
    capsys.readouterr()

    metrics = tuned_dataset.run("test", settings=settings, tuning="tune")

    assert metrics["is_tuning_verified"] is True
    assert "沒有核對" not in capsys.readouterr().err


def test_test_split_rejects_thresholds_that_were_not_selected_by_tuning(
    tuned_dataset: FakeDataset,
) -> None:
    selected = tuned_settings(tuned_dataset)
    changed = replace(selected, detection=replace(selected.detection, raft_small_min_delta=0.123))

    with pytest.raises(EvaluationError, match="門檻"):
        tuned_dataset.run("test", settings=changed, tuning="tune")

    assert tuned_dataset.analyzed == []


def test_test_split_rejects_tuning_made_with_other_rules(
    tuned_dataset: FakeDataset, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = tuned_settings(tuned_dataset)
    monkeypatch.setattr(tuning, "hash_rules", lambda: "changed")

    with pytest.raises(EvaluationError, match="規則"):
        tuned_dataset.run("test", settings=settings, tuning="tune")

    assert tuned_dataset.analyzed == []


def test_rules_version_covers_detection_and_scoring_but_not_the_adopted_thresholds() -> None:
    assert {
        "detectors/events.py",
        "detectors/flow.py",
        "experiments/pipelines.py",
        "experiments/scoring.py",
    } <= set(tuning.RULE_FILES)
    assert "config.py" not in tuning.RULE_FILES
    assert all((tuning.PROJECT_FOLDER / name).is_file() for name in tuning.RULE_FILES)


def test_tuning_warns_when_a_threshold_sits_at_the_edge_of_the_search_range(
    dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    top = (
        reset_thresholds(FIXED_SETTINGS).freeze_baseline_limits[Pipeline.FREEZE_DIFF]
        * (FREEZE_SCALES[-1])
    )
    scene = Scene().freeze(50, 80)
    for frame in range(51, 80):
        scene.spike(frame, diff=top * 0.99)
    dataset.add("deletion_15", split=Split.TUNE)
    dataset.add("freeze_15", scene, split=Split.TUNE)

    dataset.run(split=Split.TUNE)

    document = dataset.load("out", "tuning.json")
    edges = {(edge["pipeline"], edge["name"]) for edge in document["edge_thresholds"]}
    assert ("freeze_diff", "limit") in edges
    warnings = [message for message in document["warnings"] if "搜尋範圍邊緣" in message]
    assert len(warnings) == len(document["edge_thresholds"])
    assert all(message in capsys.readouterr().err for message in warnings[:1])


def test_test_split_rejects_tuning_from_another_dataset(tuned_dataset: FakeDataset) -> None:
    settings = tuned_settings(tuned_dataset)
    tuned_dataset.add("normal")

    with pytest.raises(EvaluationError, match="資料集"):
        tuned_dataset.run("test", settings=settings, tuning="tune")


def test_test_split_rejects_tuning_that_selected_nothing(dataset: FakeDataset) -> None:
    dataset.add("deletion_15", VideoError(ErrorCode.DECODE_FAILED), split=Split.TUNE)
    dataset.add("deletion_15")
    dataset.run("tune", Split.TUNE)

    with pytest.raises(EvaluationError, match="沒有選出門檻"):
        dataset.run("test", tuning="tune")


@pytest.mark.parametrize("content", [None, "{", "[]", "{}"])
def test_unreadable_tuning_report_is_explained(dataset: FakeDataset, content: str | None) -> None:
    dataset.add("normal")
    if content is not None:
        (dataset.root / "tune").mkdir()
        (dataset.root / "tune" / "tuning.json").write_text(content, encoding="utf-8")

    with pytest.raises(EvaluationError, match="tuning.json"):
        dataset.run("test", tuning="tune")


def test_tuning_split_cannot_be_checked_against_a_tuning_report(
    tuned_dataset: FakeDataset,
) -> None:
    with pytest.raises(EvaluationError, match="測試組"):
        tuned_dataset.run("again", Split.TUNE, tuning="tune")


def test_test_split_without_tuning_report_says_thresholds_are_unchecked(
    dataset: FakeDataset, capsys: pytest.CaptureFixture[str]
) -> None:
    dataset.add("normal")

    metrics = dataset.run()

    assert metrics["is_tuning_verified"] is False
    assert "沒有核對" in capsys.readouterr().err


def test_metric_files_are_identical_across_separate_runs(dataset: FakeDataset) -> None:
    for variant in VERSIONS:
        dataset.add(variant)

    dataset.run("first")
    dataset.run("second")

    for name in METRIC_FILES:
        first, second = (dataset.root / run / name for run in ("first", "second"))
        assert first.read_bytes() == second.read_bytes()


def test_interrupted_run_continues_from_measured_videos(dataset: FakeDataset) -> None:
    dataset.add("normal")
    dataset.add("normal", KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        dataset.run()
    dataset.scenes["test1_normal.mp4"] = Scene()

    dataset.run()

    assert dataset.analyzed.count("test0_normal.mp4") == 1


def test_nothing_is_written_outside_the_output_folder(dataset: FakeDataset) -> None:
    dataset.add("normal")
    before = {path for path in dataset.root.rglob("*") if path.is_file()}

    dataset.run()

    created = {path for path in dataset.root.rglob("*") if path.is_file()} - before
    created -= {dataset.root / "annotations.json"}
    assert created
    assert all(path.is_relative_to(dataset.root / "out") for path in created)


def test_missing_model_stops_the_run(dataset: FakeDataset) -> None:
    dataset.add("normal", ModelNotReadyError("MODEL_NOT_READY"))
    dataset.add("normal")

    with pytest.raises(ModelNotReadyError):
        dataset.run()

    assert len(dataset.analyzed) == 1


def test_empty_split_is_rejected(dataset: FakeDataset) -> None:
    dataset.add("normal", split=Split.TUNE)

    with pytest.raises(EvaluationError):
        dataset.run()


def test_missing_dataset_exits_with_a_chinese_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    arguments = ["--dataset", str(tmp_path / "none"), "--split", "test"]

    assert main([*arguments, "--output", str(tmp_path / "out")]) == 1
    assert "annotations.json" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


@pytest.mark.real_raft
@pytest.mark.usefixtures("raft_weights")
def test_real_analysis_gives_identical_metrics_twice(tmp_path: Path) -> None:
    dataset = tmp_path / "data"
    (dataset / "videos").mkdir(parents=True)
    path = write_video(
        dataset / "videos" / "clip.mp4", 40, size=(128, 128), paint=paint_textured_walker
    )
    version = {
        "file": "videos/clip.mp4",
        "split": "test",
        "variant": "normal",
        "is_low_discernibility": False,
        "modified_length": 0,
        "frame_count": 40,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "events": [],
    }
    document = {"schema_version": 1, "seed": 42, "versions": [version]}
    (dataset / "annotations.json").write_text(json.dumps(document), encoding="utf-8")

    for run in ("first", "second"):
        evaluate.evaluate_dataset(dataset, Split.TEST, tmp_path / run)

    for name in METRIC_FILES:
        assert (tmp_path / "first" / name).read_bytes() == (tmp_path / "second" / name).read_bytes()
    metrics = json.loads((tmp_path / "first" / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["analyzed_count"] == 1
