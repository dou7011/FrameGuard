import argparse
import csv
import json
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
from detectors.video import analysis_size
from experiments.environment import Hardware, source_revision
from experiments.files import hash_file
from experiments.generate_test import ANNOTATIONS_FILE
from experiments.measurement import MeasuredVideo, MeasurementCache, package_versions
from experiments.pipelines import (
    FIXED_SETTINGS,
    PIPELINES_BY_CONDITION,
    Condition,
    Detection,
    LabeledVideo,
    Pipeline,
    Settings,
    detect,
    tune,
)
from experiments.reasons import OUTPUT_FILE_ADVICE
from experiments.scoring import NOT_APPLICABLE, Outcome, Span, match_events, summarize
from experiments.splits import Split

SCHEMA_VERSION = 3
NORMAL_VARIANT = "normal"
ALL_VARIANTS = "all"
CACHE_FOLDER = "measurements"
EVENT_NAMES = {EventKind.DELETION: "刪幀", EventKind.FREEZE: "凍結"}
CONDITION_NAMES = {
    Condition.UNSUPPRESSED_BOUNDARIES: "未抑制凍結邊界",
    Condition.MIN_HALF_SECOND: "凍結至少 0.5 秒",
}
METRIC_COLUMNS = (
    "condition",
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
    "condition",
    "pipeline",
    "event_kind",
    "file",
    "variant",
    "outcome",
    "start_frame",
    "end_frame_exclusive",
)

Analyze = Callable[[Path], AnalysisResult]
Reports = Mapping[Condition, Mapping[str, Mapping[str, object]]]


class EvaluationError(Exception):
    pass


class AnnotationMismatchError(Exception):
    pass


@dataclass(frozen=True)
class Version:
    file: str
    variant: str
    is_low_discernibility: bool
    sha256: str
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
        return cls(
            file=entry["file"],
            variant=entry["variant"],
            is_low_discernibility=bool(entry["is_low_discernibility"]),
            sha256=entry["sha256"],
            events=events,
        )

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
    outcomes: Mapping[Condition, Mapping[Pipeline, Outcome]]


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


def _require_tuned_settings(tuning_path: Path, dataset_sha256: str, settings: Settings) -> None:
    try:
        document = json.loads(tuning_path.read_text(encoding="utf-8"))
        selected, tuned_dataset = document["selected"], document["dataset_sha256"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise EvaluationError(
            f"無法讀取調參結果 {tuning_path.name}，請確認路徑，或重新執行調參組。"
        ) from error
    if tuned_dataset != dataset_sha256:
        raise EvaluationError("調參結果來自不同的資料集，請用同一份資料集重新執行調參組。")
    if selected is None:
        raise EvaluationError("調參結果沒有選出門檻，請先確認調參組的影片。")
    if selected != _settings_document(settings):
        raise EvaluationError(
            "目前的門檻與調參結果不一致，請先把選定的門檻寫入設定，再執行測試組。"
        )


def _require_annotated_content(version: Version, path: Path) -> None:
    if hash_file(path) != version.sha256:
        raise AnnotationMismatchError(
            "影片內容與標註不同，檔案可能被換過或改過，請重新產生資料集。"
        )


def _measure_all(
    dataset_path: Path, versions: Sequence[Version], cache: MeasurementCache
) -> tuple[list[tuple[Version, MeasuredVideo]], list[Failure]]:
    measured: list[tuple[Version, MeasuredVideo]] = []
    failures: list[Failure] = []
    started = time.perf_counter()
    for number, version in enumerate(versions, start=1):
        print(f"[{number}/{len(versions)}] {version.file}", file=sys.stderr, end="", flush=True)
        try:
            path = dataset_path / version.file
            _require_annotated_content(version, path)
            video = cache.measure(path)
            measured.append((version, video))
            outcome = "完成（顯示卡失敗，已改用 CPU）" if video.is_cpu_fallback else "完成"
        except ModelNotReadyError:
            print(file=sys.stderr)
            raise
        except (AnnotationMismatchError, VideoError, OSError, RuntimeError) as error:
            failures.append(Failure(version, str(error)))
            outcome = f"失敗：{error}"
        elapsed_s = time.perf_counter() - started
        print(f" {outcome}，累計 {elapsed_s:.0f} 秒", file=sys.stderr, flush=True)
    return measured, failures


def _score(version: Version, measured: MeasuredVideo, settings: Settings) -> ScoredVideo:
    detection = detect(measured, settings)
    outcomes = {
        condition: {
            pipeline: match_events(
                pipeline.event_kind,
                detection.spans[condition][pipeline],
                version.events[pipeline.event_kind],
            )
            for pipeline in PIPELINES_BY_CONDITION[condition]
        }
        for condition in Condition
    }
    return ScoredVideo(version, measured, detection, outcomes)


def _format_size(width: int, height: int) -> str:
    return f"{width}x{height}"


def _ratio(count: int, total: int) -> float | str:
    return count / total if total else NOT_APPLICABLE


def _pipeline_report(
    condition: Condition, pipeline: Pipeline, videos: Sequence[ScoredVideo]
) -> dict[str, object]:
    kind = pipeline.event_kind
    outcomes = [video.outcomes[condition][pipeline] for video in videos]
    by_variant: dict[str, list[Outcome]] = {}
    for video, outcome in zip(videos, outcomes, strict=True):
        by_variant.setdefault(video.version.variant, []).append(outcome)
    normal = by_variant.get(NORMAL_VARIANT, [])
    return {
        "event_kind": str(kind),
        "overall": summarize(kind, outcomes),
        "by_variant": {variant: summarize(kind, items) for variant, items in by_variant.items()},
        "normal_false_positive_ratio": _ratio(
            sum(bool(outcome.false_positives) for outcome in normal), len(normal)
        ),
    }


def _build_reports(videos: Sequence[ScoredVideo]) -> Reports:
    return {
        condition: {
            str(pipeline): _pipeline_report(condition, pipeline, videos)
            for pipeline in PIPELINES_BY_CONDITION[condition]
        }
        for condition in Condition
    }


def _settings_document(settings: Settings) -> dict[str, object]:
    return {
        "detection": asdict(settings.detection),
        "baseline_min_deltas": {
            str(pipeline): delta for pipeline, delta in settings.baseline_min_deltas.items()
        },
        "freeze_baseline_limits": {
            str(pipeline): limit for pipeline, limit in settings.freeze_baseline_limits.items()
        },
    }


def _build_metrics(
    seed: int,
    split: Split,
    settings: Settings,
    videos: Sequence[ScoredVideo],
    failures: Sequence[Failure],
    is_tuning_verified: bool,
    reports: Reports,
) -> dict[str, object]:
    statuses = [video.detection.status for video in videos]
    return {
        "schema_version": SCHEMA_VERSION,
        "seed": seed,
        "split": str(split),
        "settings": _settings_document(settings),
        "is_tuning_verified": is_tuning_verified,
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
        "pipelines": reports[Condition.MAIN],
        "supplementary": {
            str(condition): report
            for condition, report in reports.items()
            if condition != Condition.MAIN
        },
    }


def _per_second(count: int, elapsed_s: float) -> float | None:
    return count / elapsed_s if elapsed_s > 0 else None


def _summarize_speed(videos: Sequence[MeasuredVideo]) -> dict[str, object]:
    pair_count = sum(video.frame_count - 1 for video in videos)
    flows = {}
    for method in Method:
        elapsed_s = sum(video.flow_elapsed_s[method] for video in videos)
        flows[str(method)] = {
            "elapsed_s": elapsed_s,
            "pairs_per_second": _per_second(pair_count, elapsed_s),
        }
    total_analysis_s = sum(video.total_analysis_s for video in videos)
    return {
        "video_count": len(videos),
        "total_analysis_s": total_analysis_s,
        "analysis_fps": _per_second(sum(video.frame_count for video in videos), total_analysis_s),
        "flows": flows,
    }


def _group_by_hardware(videos: Sequence[ScoredVideo]) -> list[dict[str, object]]:
    groups: dict[tuple[Hardware, str], list[MeasuredVideo]] = {}
    for video in videos:
        key = (video.measured.hardware, video.measured.device)
        groups.setdefault(key, []).append(video.measured)
    return [
        {
            "hardware": asdict(hardware),
            "device": device,
            "is_cpu_fallback": measured[0].is_cpu_fallback,
            **_summarize_speed(measured),
        }
        for (hardware, device), measured in groups.items()
    ]


def _build_timing(videos: Sequence[ScoredVideo]) -> dict[str, object]:
    return {
        "source_revision": source_revision(),
        "packages": package_versions(),
        "groups": _group_by_hardware(videos),
        "videos": [
            {
                "file": video.version.file,
                "source_size": _format_size(video.measured.width, video.measured.height),
                "analysis_size": _format_size(
                    *analysis_size(video.measured.width, video.measured.height)
                ),
                "frame_count": video.measured.frame_count,
                "gpu": video.measured.hardware.gpu,
                "device": video.measured.device,
                "is_cpu_fallback": video.measured.is_cpu_fallback,
                "total_analysis_s": video.measured.total_analysis_s,
                "analysis_fps": _per_second(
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


def _metric_rows(reports: Reports) -> list[dict[str, object]]:
    return [
        {
            "condition": str(condition),
            "pipeline": pipeline,
            "event_kind": report["event_kind"],
            "variant": variant,
            **summary,
        }
        for condition, pipelines in reports.items()
        for pipeline, report in pipelines.items()
        for variant, summary in ({ALL_VARIANTS: report["overall"]} | report["by_variant"]).items()
    ]


def _case_rows(videos: Sequence[ScoredVideo]) -> list[dict[str, object]]:
    return [
        {
            "condition": str(condition),
            "pipeline": str(pipeline),
            "event_kind": str(pipeline.event_kind),
            "file": video.version.file,
            "variant": video.version.variant,
            "outcome": outcome,
            "start_frame": start,
            "end_frame_exclusive": end if pipeline.event_kind == EventKind.FREEZE else "",
        }
        for condition in Condition
        for pipeline in PIPELINES_BY_CONDITION[condition]
        for video in videos
        for outcome, spans in (
            ("false_positive", video.outcomes[condition][pipeline].false_positives),
            ("miss", video.outcomes[condition][pipeline].misses),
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


def _find_untuned_kinds(videos: Sequence[LabeledVideo]) -> list[EventKind]:
    return [kind for kind in EVENT_NAMES if not any(video.events[kind] for video in videos)]


def _tuning_warnings(
    videos: Sequence[LabeledVideo], failures: Sequence[Failure], untuned: Sequence[EventKind]
) -> list[str]:
    if not videos:
        return ["調參組沒有成功分析的影片，沒有選出任何門檻。"]
    messages = [
        f"調參組沒有成功分析的{EVENT_NAMES[kind]}影片，{EVENT_NAMES[kind]}門檻維持初始值，不是調參結果。"
        for kind in untuned
    ]
    if failures:
        messages.append(f"調參組有 {len(failures)} 部影片分析失敗，未列入門檻選擇。")
    return messages


def _print_tuning_progress(completed: int, total: int) -> None:
    end = "\n" if completed == total else ""
    print(f"\r調參 {completed}/{total}", end=end, file=sys.stderr, flush=True)


def _tune_and_report(
    videos: Sequence[LabeledVideo],
    failures: Sequence[Failure],
    settings: Settings,
    dataset_sha256: str,
    report_path: Path,
) -> Settings:
    result = None
    if videos:
        print("開始調參，影片多時需要幾分鐘。", file=sys.stderr, flush=True)
        result = tune(videos, settings, _print_tuning_progress)
    untuned = _find_untuned_kinds(videos)
    messages = _tuning_warnings(videos, failures, untuned)
    document = {
        "dataset_sha256": dataset_sha256,
        "selected": _settings_document(result.settings) if result else None,
        "analyzed_count": len(videos),
        "failed_count": len(failures),
        "untuned_event_kinds": [str(kind) for kind in untuned],
        "warnings": messages,
        "trials": list(result.trials) if result else [],
    }
    _write_json(report_path, document)
    for message in messages:
        print(f"注意：{message}", file=sys.stderr)
    return result.settings if result else settings


def evaluate_dataset(
    dataset_path: Path,
    split: Split,
    output_path: Path,
    settings: Settings = FIXED_SETTINGS,
    analyze: Analyze = analyze_with_product_config,
    tuning_path: Path | None = None,
) -> dict[str, object]:
    seed, versions = _load_versions(dataset_path, split)
    dataset_sha256 = hash_file(dataset_path / ANNOTATIONS_FILE)
    if tuning_path:
        if split != Split.TEST:
            raise EvaluationError("只有測試組需要核對調參結果，請移除 --tuning。")
        _require_tuned_settings(tuning_path, dataset_sha256, settings)
    elif split == Split.TEST:
        print("注意：沒有核對門檻是否來自調參組，可用 --tuning 指定 tuning.json。", file=sys.stderr)
    output_path.mkdir(parents=True, exist_ok=True)
    cache = MeasurementCache(output_path / CACHE_FOLDER, analyze)
    measured, failures = _measure_all(dataset_path, versions, cache)
    if split == Split.TUNE:
        labeled = [LabeledVideo(video, version.events) for version, video in measured]
        settings = _tune_and_report(
            labeled, failures, settings, dataset_sha256, output_path / "tuning.json"
        )
    videos = [_score(version, video, settings) for version, video in measured]
    reports = _build_reports(videos)
    metrics = _build_metrics(seed, split, settings, videos, failures, bool(tuning_path), reports)
    _write_json(output_path / "metrics.json", metrics)
    _write_csv(output_path / "metrics.csv", METRIC_COLUMNS, _metric_rows(reports))
    _write_csv(output_path / "cases.csv", CASE_COLUMNS, _case_rows(videos))
    timing = _build_timing(videos)
    _write_json(output_path / "timing.json", timing)
    if len(timing["groups"]) > 1:
        print(
            f"注意：耗時來自 {len(timing['groups'])} 組不同的硬體或裝置，已分開統計。",
            file=sys.stderr,
        )
    return metrics


def _print_reports(reports: Mapping[str, Mapping[str, object]]) -> None:
    for pipeline, report in reports.items():
        overall = report["overall"]
        counts = f"TP {overall['tp']}、FP {overall['fp']}、FN {overall['fn']}"
        print(f"{pipeline}：{counts}，F1 {overall['f1']}")


def _print_summary(metrics: Mapping[str, object]) -> None:
    print(f"已分析 {metrics['analyzed_count']}/{metrics['video_count']} 部影片")
    _print_reports(metrics["pipelines"])
    for condition, reports in metrics["supplementary"].items():
        print(f"補充結果：{CONDITION_NAMES[Condition(condition)]}")
        _print_reports(reports)


def main(arguments: Sequence[str] | None = None) -> int:
    use_utf8_output()
    parser = argparse.ArgumentParser(description="以調參組選門檻，或在測試組產生各管線的評估報表")
    parser.add_argument("--dataset", type=Path, required=True, help="產生好的資料集資料夾")
    parser.add_argument("--split", type=Split, choices=list(Split), required=True, help="分組")
    parser.add_argument("--output", type=Path, required=True, help="報表輸出資料夾")
    parser.add_argument(
        "--tuning", type=Path, help="調參組輸出的 tuning.json，執行測試組前核對門檻"
    )
    options = parser.parse_args(arguments)
    try:
        metrics = evaluate_dataset(
            options.dataset, options.split, options.output, tuning_path=options.tuning
        )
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
