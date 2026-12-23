import argparse
import csv
import json
import platform
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from config import DEFAULT_CONFIG
from detectors.analyzer import AnalysisResult, analyze_video
from detectors.console import print_file_error, use_utf8_output
from detectors.errors import VideoError
from detectors.events import EventKind, Method, Status
from detectors.flow import ModelNotReadyError
from experiments.generate_test import ANNOTATIONS_FILE
from experiments.measurement import MeasuredVideo, MeasurementCache
from experiments.pipelines import (
    FIXED_SETTINGS,
    Detection,
    LabeledVideo,
    Pipeline,
    Settings,
    TuningResult,
    detect,
    tune,
)
from experiments.reasons import OUTPUT_FILE_ADVICE
from experiments.scoring import NOT_APPLICABLE, Outcome, Span, match_events, summarize
from experiments.splits import Split

SCHEMA_VERSION = 2
NORMAL_VARIANT = "normal"
ALL_VARIANTS = "all"
CACHE_FOLDER = "measurements"
METRIC_COLUMNS = (
    "pipeline",
    "event_kind",
    "variant",
    "tp",
    "fp",
    "fn",
    "precision",
    "recall",
    "f1",
    "matched_pairs",
    "mean_frame_error",
    "mean_start_error",
    "mean_end_error",
    "mean_iou",
)
CASE_COLUMNS = (
    "pipeline",
    "event_kind",
    "file",
    "variant",
    "outcome",
    "start_frame",
    "end_frame_exclusive",
)

Analyze = Callable[[Path], AnalysisResult]


class EvaluationError(Exception):
    pass


@dataclass(frozen=True)
class Version:
    file: str
    variant: str
    is_low_discernibility: bool
    events: Mapping[EventKind, Sequence[Span]]

    @classmethod
    def from_annotation(cls, entry: Mapping[str, object]) -> "Version":
        events: dict[EventKind, list[Span]] = {EventKind.DELETION: [], EventKind.FREEZE: []}
        for event in entry["events"]:
            kind = EventKind(event["kind"])
            if kind == EventKind.DELETION:
                span = (event["frame"], event["frame"])
            else:
                span = (event["start_frame"], event["end_frame_exclusive"])
            events[kind].append(span)
        return cls(entry["file"], entry["variant"], bool(entry["is_low_discernibility"]), events)

    @property
    def event_count(self) -> int:
        return sum(len(spans) for spans in self.events.values())


@dataclass(frozen=True)
class Failure:
    version: Version
    message: str

    def to_document(self) -> dict[str, object]:
        return {
            "file": self.version.file,
            "variant": self.version.variant,
            "event_count": self.version.event_count,
            "message": self.message,
        }


@dataclass(frozen=True)
class ScoredVideo:
    version: Version
    measured: MeasuredVideo
    detection: Detection
    outcomes: Mapping[Pipeline, Outcome]


def analyze_with_product_config(path: Path) -> AnalysisResult:
    return analyze_video(path, DEFAULT_CONFIG, lambda progress: None, lambda: False)


def _load_versions(dataset_path: Path, split: Split) -> tuple[int, list[Version]]:
    path = dataset_path / ANNOTATIONS_FILE
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        versions = [
            Version.from_annotation(entry)
            for entry in document["versions"]
            if entry["split"] == split
        ]
        seed = document["seed"]
    except FileNotFoundError as error:
        raise EvaluationError(
            f"找不到 {ANNOTATIONS_FILE}，請先用 python -m experiments.generate_test 產生資料集。"
        ) from error
    except (ValueError, KeyError, TypeError) as error:
        raise EvaluationError(f"{ANNOTATIONS_FILE} 格式不正確，請重新產生資料集。") from error
    if not versions:
        raise EvaluationError(f"資料集沒有 {split} 組的影片，請確認來源數量與分組。")
    return seed, versions


def _measure_all(
    dataset_path: Path, versions: Sequence[Version], cache: MeasurementCache
) -> tuple[list[tuple[Version, MeasuredVideo]], list[Failure]]:
    measured: list[tuple[Version, MeasuredVideo]] = []
    failures: list[Failure] = []
    started = time.perf_counter()
    for number, version in enumerate(versions, start=1):
        print(f"[{number}/{len(versions)}] {version.file}", file=sys.stderr, end="", flush=True)
        try:
            measured.append((version, cache.measure(dataset_path / version.file)))
            outcome = "完成"
        except ModelNotReadyError:
            print(file=sys.stderr)
            raise
        except (VideoError, OSError, RuntimeError) as error:
            failures.append(Failure(version, str(error)))
            outcome = f"失敗：{error}"
        elapsed_s = time.perf_counter() - started
        print(f" {outcome}，累計 {elapsed_s:.0f} 秒", file=sys.stderr, flush=True)
    return measured, failures


def _score(version: Version, measured: MeasuredVideo, settings: Settings) -> ScoredVideo:
    detection = detect(measured, settings)
    outcomes = {
        pipeline: match_events(
            pipeline.event_kind,
            detection.spans[pipeline],
            version.events[pipeline.event_kind],
        )
        for pipeline in Pipeline
    }
    return ScoredVideo(version, measured, detection, outcomes)


def _ratio(count: int, total: int) -> float | str:
    return count / total if total else NOT_APPLICABLE


def _pipeline_report(pipeline: Pipeline, videos: Sequence[ScoredVideo]) -> dict[str, object]:
    kind = pipeline.event_kind
    by_variant: dict[str, list[Outcome]] = {}
    for video in videos:
        by_variant.setdefault(video.version.variant, []).append(video.outcomes[pipeline])
    normal = by_variant.get(NORMAL_VARIANT, [])
    return {
        "event_kind": str(kind),
        "overall": summarize(kind, [video.outcomes[pipeline] for video in videos]),
        "by_variant": {
            variant: summarize(kind, outcomes) for variant, outcomes in by_variant.items()
        },
        "normal_false_positive_ratio": _ratio(
            sum(bool(outcome.false_positives) for outcome in normal), len(normal)
        ),
    }


def _settings_document(settings: Settings) -> dict[str, object]:
    return {
        "detection": asdict(settings.detection),
        "baseline_min_deltas": {
            str(pipeline): delta for pipeline, delta in settings.baseline_min_deltas.items()
        },
    }


def _build_metrics(
    seed: int,
    split: Split,
    settings: Settings,
    videos: Sequence[ScoredVideo],
    failures: Sequence[Failure],
) -> dict[str, object]:
    statuses = [video.detection.status for video in videos]
    return {
        "schema_version": SCHEMA_VERSION,
        "seed": seed,
        "split": str(split),
        "settings": _settings_document(settings),
        "video_count": len(videos) + len(failures),
        "analyzed_count": len(videos),
        "failures": [failure.to_document() for failure in failures],
        "insufficient_evidence_ratio": _ratio(
            statuses.count(Status.INSUFFICIENT_EVIDENCE), len(videos)
        ),
        "undetermined_interval_count": sum(video.detection.undetermined_count for video in videos),
        "low_discernibility_files": [
            video.version.file for video in videos if video.version.is_low_discernibility
        ],
        "pipelines": {str(pipeline): _pipeline_report(pipeline, videos) for pipeline in Pipeline},
    }


def _build_timing(videos: Sequence[ScoredVideo]) -> dict[str, object]:
    def per_second(count: int, elapsed_s: float) -> float | None:
        return count / elapsed_s if elapsed_s > 0 else None

    pair_count = sum(video.measured.frame_count - 1 for video in videos)
    flows = {}
    for method in Method:
        elapsed_s = sum(video.measured.flow_elapsed_s[method] for video in videos)
        flows[str(method)] = {
            "elapsed_s": elapsed_s,
            "pairs_per_second": per_second(pair_count, elapsed_s),
        }
    total_analysis_s = sum(video.measured.total_analysis_s for video in videos)
    return {
        "hardware": {
            "processor": platform.processor() or platform.machine(),
            "system": platform.platform(),
        },
        "total_analysis_s": total_analysis_s,
        "analysis_fps": per_second(
            sum(video.measured.frame_count for video in videos), total_analysis_s
        ),
        "flows": flows,
        "videos": [
            {
                "file": video.version.file,
                "analysis_size": f"{video.measured.width}x{video.measured.height}",
                "frame_count": video.measured.frame_count,
                "device": video.measured.device,
                "total_analysis_s": video.measured.total_analysis_s,
                "analysis_fps": per_second(
                    video.measured.frame_count, video.measured.total_analysis_s
                ),
                "flow_elapsed_s": {
                    str(method): elapsed_s
                    for method, elapsed_s in video.measured.flow_elapsed_s.items()
                },
            }
            for video in videos
        ],
    }


def _metric_rows(metrics: Mapping[str, object]) -> list[dict[str, object]]:
    rows = []
    for pipeline, report in metrics["pipelines"].items():
        for variant, summary in ({ALL_VARIANTS: report["overall"]} | report["by_variant"]).items():
            rows.append(
                {
                    "pipeline": pipeline,
                    "event_kind": report["event_kind"],
                    "variant": variant,
                    **summary,
                }
            )
    return rows


def _case_rows(videos: Sequence[ScoredVideo]) -> list[dict[str, object]]:
    return [
        {
            "pipeline": str(pipeline),
            "event_kind": str(pipeline.event_kind),
            "file": video.version.file,
            "variant": video.version.variant,
            "outcome": outcome,
            "start_frame": start,
            "end_frame_exclusive": end if pipeline == Pipeline.FREEZE else "",
        }
        for pipeline in Pipeline
        for video in videos
        for outcome, spans in (
            ("false_positive", video.outcomes[pipeline].false_positives),
            ("miss", video.outcomes[pipeline].misses),
        )
        for start, end in spans
    ]


def _write_json(path: Path, document: Mapping[str, object]) -> None:
    text = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def _write_csv(path: Path, columns: Sequence[str], rows: Sequence[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _tuning_document(result: TuningResult) -> dict[str, object]:
    return {"selected": _settings_document(result.settings), "trials": list(result.trials)}


def evaluate_dataset(
    dataset_path: Path,
    split: Split,
    output_path: Path,
    settings: Settings = FIXED_SETTINGS,
    analyze: Analyze = analyze_with_product_config,
) -> dict[str, object]:
    seed, versions = _load_versions(dataset_path, split)
    output_path.mkdir(parents=True, exist_ok=True)
    cache = MeasurementCache(output_path / CACHE_FOLDER, analyze)
    measured, failures = _measure_all(dataset_path, versions, cache)
    if split == Split.TUNE:
        labeled = [LabeledVideo(video, version.events) for version, video in measured]
        tuning = tune(labeled, settings)
        settings = tuning.settings
        _write_json(output_path / "tuning.json", _tuning_document(tuning))
    videos = [_score(version, video, settings) for version, video in measured]
    metrics = _build_metrics(seed, split, settings, videos, failures)
    _write_json(output_path / "metrics.json", metrics)
    _write_csv(output_path / "metrics.csv", METRIC_COLUMNS, _metric_rows(metrics))
    _write_csv(output_path / "cases.csv", CASE_COLUMNS, _case_rows(videos))
    _write_json(output_path / "timing.json", _build_timing(videos))
    return metrics


def _print_summary(metrics: Mapping[str, object]) -> None:
    print(f"已分析 {metrics['analyzed_count']}/{metrics['video_count']} 部影片")
    for pipeline, report in metrics["pipelines"].items():
        overall = report["overall"]
        counts = f"TP {overall['tp']}、FP {overall['fp']}、FN {overall['fn']}"
        print(f"{pipeline}：{counts}，F1 {overall['f1']}")


def main(arguments: Sequence[str] | None = None) -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser(description="以調參組選門檻，或在測試組產生各管線的評估報表")
    parser.add_argument("--dataset", type=Path, required=True, help="產生好的資料集資料夾")
    parser.add_argument("--split", type=Split, choices=list(Split), required=True, help="分組")
    parser.add_argument("--output", type=Path, required=True, help="報表輸出資料夾")
    options = parser.parse_args(arguments)
    try:
        metrics = evaluate_dataset(options.dataset, options.split, options.output)
    except (EvaluationError, ModelNotReadyError) as error:
        print(f"評估未完成：{error}", file=sys.stderr)
        return 1
    except OSError as error:
        print_file_error(error, OUTPUT_FILE_ADVICE)
        return 1
    _print_summary(metrics)
    return 0 if metrics["analyzed_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
