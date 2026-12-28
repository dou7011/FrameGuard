import csv
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from detectors.events import EventKind, Method, Status
from detectors.video import analysis_size
from experiments.annotations import AnnotatedVideo
from experiments.dataset import NORMAL_VARIANT
from experiments.environment import Hardware, source_revision
from experiments.files import write_json
from experiments.measurement import MeasuredVideo, package_versions
from experiments.pipelines import (
    PIPELINES_BY_CONDITION,
    Condition,
    Detection,
    Pipeline,
    Settings,
)
from experiments.scoring import Outcome, ratio, summarize
from experiments.splits import Split

SCHEMA_VERSION = 3
ALL_VARIANTS = "all"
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

Reports = Mapping[Condition, Mapping[str, Mapping[str, object]]]


@dataclass(frozen=True)
class Failure:
    version: AnnotatedVideo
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
    version: AnnotatedVideo
    measured: MeasuredVideo
    detection: Detection
    outcomes: Mapping[Condition, Mapping[Pipeline, Outcome]]


def _format_size(width: int, height: int) -> str:
    return f"{width}x{height}"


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
        "normal_false_positive_ratio": ratio(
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
        "settings": settings.to_document(),
        "is_tuning_verified": is_tuning_verified,
        "video_count": len(videos) + len(failures),
        "analyzed_count": len(videos),
        "failures": [failure.to_document() for failure in failures],
        "insufficient_evidence_ratio": ratio(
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


def _write_csv(path: Path, columns: Sequence[str], rows: Sequence[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_reports(
    output_path: Path,
    seed: int,
    split: Split,
    settings: Settings,
    videos: Sequence[ScoredVideo],
    failures: Sequence[Failure],
    is_tuning_verified: bool,
) -> tuple[dict[str, object], dict[str, object]]:
    reports = _build_reports(videos)
    metrics = _build_metrics(seed, split, settings, videos, failures, is_tuning_verified, reports)
    write_json(output_path / "metrics.json", metrics)
    _write_csv(output_path / "metrics.csv", METRIC_COLUMNS, _metric_rows(reports))
    _write_csv(output_path / "cases.csv", CASE_COLUMNS, _case_rows(videos))
    timing = _build_timing(videos)
    write_json(output_path / "timing.json", timing)
    return metrics, timing
