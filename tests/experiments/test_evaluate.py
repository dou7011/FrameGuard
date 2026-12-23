import csv
import json
from pathlib import Path

import pytest

from detectors.analyzer import AnalysisResult
from detectors.errors import ERROR_MESSAGES, ErrorCode, VideoError
from detectors.flow import ModelNotReadyError, is_raft_cache_ready
from experiments import evaluate
from experiments.evaluate import EvaluationError, evaluate_dataset, main
from experiments.splits import Split
from tests.experiments.scenes import Scene
from tests.video_factory import paint_textured_walker, write_video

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

    def run(self, output: str = "out", split: Split = Split.TEST) -> dict:
        document = {"schema_version": 1, "seed": 42, "versions": self.versions}
        (self.root / "annotations.json").write_text(json.dumps(document), encoding="utf-8")
        evaluate_dataset(self.root, split, self.root / output, analyze=self.analyze)
        return self.load(output, "metrics.json")

    def load(self, output: str, name: str) -> dict:
        return json.loads((self.root / output / name).read_text(encoding="utf-8"))

    def rows(self, name: str, output: str = "out") -> list[dict[str, str]]:
        with (self.root / output / name).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))


@pytest.fixture
def dataset(tmp_path: Path) -> FakeDataset:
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
    assert timing["analysis_fps"] == 120 / 10
    assert [video["file"] for video in timing["videos"]] != [failed]
    assert len(timing["videos"]) == 1


def test_timing_lists_both_flows_hardware_and_resolution(dataset: FakeDataset) -> None:
    dataset.add("normal")

    dataset.run()

    timing = dataset.load("out", "timing.json")
    assert timing["hardware"]["processor"]
    assert timing["flows"]["farneback"] == {"elapsed_s": 2.0, "pairs_per_second": 119 / 2}
    assert timing["flows"]["raft_small"]["elapsed_s"] == 2.0
    assert timing["videos"][0]["analysis_size"] == "64x48"
    assert timing["videos"][0]["device"] == "cpu"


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

    tuning = dataset.load("tune", "tuning.json")
    assert {"selected", "trials"} <= tuning.keys()
    assert "raft_small_min_delta" in tuning["selected"]["detection"]
    assert not (dataset.root / "test" / "tuning.json").exists()
    assert dataset.load("test", "metrics.json")["settings"]["detection"]["raft_small_min_delta"]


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
def test_real_analysis_gives_identical_metrics_twice(tmp_path: Path) -> None:
    if not is_raft_cache_ready():
        pytest.skip("RAFT Small 權重尚未準備")
    dataset = tmp_path / "data"
    (dataset / "videos").mkdir(parents=True)
    write_video(dataset / "videos" / "clip.mp4", 40, size=(128, 128), paint=paint_textured_walker)
    version = {
        "file": "videos/clip.mp4",
        "split": "test",
        "variant": "normal",
        "is_low_discernibility": False,
        "modified_length": 0,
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
