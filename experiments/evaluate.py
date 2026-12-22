import argparse
import csv
import json
import platform
import sys
import time
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from config import DEFAULT_CONFIG, DetectionConfig
from detectors.analyzer import AnalysisResult, analyze_video
from detectors.events import (
    EventKind,
    FeatureSeries,
    Method,
    detect_events,
)

PIPELINE_NAMES = ("diff", "ssim", "farneback", "raft_small", "main_a", "main_b")


def candidate_configs() -> dict[str, DetectionConfig]:
    huge = 1.0e9
    return {
        "diff": replace(DEFAULT_CONFIG, farneback_min_delta=huge, raft_small_min_delta=huge),
        "ssim": replace(DEFAULT_CONFIG, farneback_min_delta=huge, raft_small_min_delta=huge),
        "farneback": replace(DEFAULT_CONFIG, raft_small_min_delta=huge),
        "raft_small": replace(DEFAULT_CONFIG, farneback_min_delta=huge),
        "main_a": replace(
            DEFAULT_CONFIG,
            diff_min_delta=0.25,
            ssim_loss_min_delta=0.004,
            farneback_min_delta=0.015,
            raft_small_min_delta=0.04,
        ),
        "main_b": replace(
            DEFAULT_CONFIG,
            diff_min_delta=0.35,
            ssim_loss_min_delta=0.006,
            farneback_min_delta=0.025,
            raft_small_min_delta=0.06,
        ),
    }


@dataclass(frozen=True)
class MatchPair:
    kind: str
    predicted: object
    actual: object
    matched: bool


@dataclass(frozen=True)
class EvaluationFailure:
    video: str
    error: str


def _kind(event: Mapping[str, object]) -> str:
    return str(event.get("kind", ""))


def _deletion_value(event: Mapping[str, object]) -> int:
    value = event.get("frame", 0)
    return int(value)


def _freeze_value(event: Mapping[str, object]) -> tuple[int, int]:
    return (int(event.get("start_frame", 0)), int(event.get("end_frame_exclusive", 0)))


def _event_value(event: Mapping[str, object]) -> object:
    return _freeze_value(event) if _kind(event) == "freeze" else _deletion_value(event)


def _interval_overlap(first: tuple[int, int], second: tuple[int, int]) -> float:
    intersection = max(0, min(first[1], second[1]) - max(first[0], second[0]))
    union = max(first[1], second[1]) - min(first[0], second[0])
    return intersection / union if union > 0 else 0.0


def match_events(
    predicted: Iterable[Mapping[str, object] | object],
    actual: Iterable[Mapping[str, object] | object],
    window_frames: int,
    undetermined: Iterable[Mapping[str, object] | object] = (),
) -> tuple[MatchPair, ...]:
    predicted_rows = list(predicted)
    actual_rows = list(actual)
    undetermined_rows = list(undetermined)

    def to_mapping(row: Mapping[str, object] | object) -> Mapping[str, object]:
        if isinstance(row, Mapping):
            return row
        kind = getattr(row, "kind", None)
        if kind is not None:
            kind_text = str(getattr(kind, "value", kind))
            if kind_text == "deletion":
                return {"kind": kind_text, "frame": getattr(row, "frame", 0)}
            return {
                "kind": kind_text,
                "start_frame": getattr(row, "start_frame", 0),
                "end_frame_exclusive": getattr(row, "end_frame_exclusive", 0),
            }
        raise TypeError("事件必須是 mapping 或事件物件")

    predicted_maps = [to_mapping(row) for row in predicted_rows]
    actual_maps = [to_mapping(row) for row in actual_rows]
    undetermined_maps = [to_mapping(row) for row in undetermined_rows]

    pairs: list[MatchPair] = []
    matched_actual: set[int] = set()
    for predicted_row in predicted_maps:
        kind = _kind(predicted_row)
        candidates: list[tuple[float, int]] = []
        for index, actual_row in enumerate(actual_maps):
            if index in matched_actual or _kind(actual_row) != kind:
                continue
            if kind == "deletion":
                distance = abs(_deletion_value(predicted_row) - _deletion_value(actual_row))
                if distance <= window_frames:
                    candidates.append((float(distance), index))
            elif kind == "freeze":
                predicted_value = _freeze_value(predicted_row)
                actual_value = _freeze_value(actual_row)
                intersection = max(
                    0,
                    min(predicted_value[1], actual_value[1])
                    - max(predicted_value[0], actual_value[0]),
                )
                shorter_length = min(
                    predicted_value[1] - predicted_value[0],
                    actual_value[1] - actual_value[0],
                )
                if shorter_length > 0 and intersection >= shorter_length // 2:
                    candidates.append((float(-intersection / shorter_length), index))
        if candidates:
            _, index = min(candidates)
            matched_actual.add(index)
            matched = True
            actual_row = actual_maps[index]
        else:
            matched = True
            actual_row = None
            matched = False

        if kind == "deletion":
            predicted_value = _deletion_value(predicted_row)
            actual_value = _deletion_value(actual_row) if actual_row is not None else None
        else:
            predicted_value = _freeze_value(predicted_row)
            actual_value = _freeze_value(actual_row) if actual_row is not None else None

        predicted_inconclusive = any(
            _kind(row) == kind
            and (
                kind == "deletion"
                and abs(_deletion_value(row) - int(predicted_value)) <= window_frames
                or kind == "freeze"
                and _interval_overlap(_freeze_value(row), predicted_value) >= 0.5
            )
            for row in undetermined_maps
        )
        if candidates or predicted_inconclusive:
            pairs.append(
                MatchPair(
                    kind,
                    predicted_value,
                    actual_value,
                    matched and not predicted_inconclusive,
                )
            )

    return tuple(pairs)


def calculate_metrics(tp: int, fp: int, fn: int) -> dict[str, int | float | str]:
    precision_denominator = tp + fp
    recall_denominator = tp + fn
    precision = tp / precision_denominator if precision_denominator else None
    recall = tp / recall_denominator if recall_denominator else None
    f1_denominator = 2 * tp + fp + fn
    f1 = (2 * tp / f1_denominator) if f1_denominator > 0 else None
    if precision_denominator == 0:
        precision = "N/A"
    if recall_denominator == 0:
        recall = "N/A"
    if f1_denominator == 0:
        f1 = "N/A"
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def select_pipeline(report: Mapping[str, object]) -> str:
    scores = {name: 0.0 for name in PIPELINE_NAMES}
    for row in report.get("videos", ()):
        pipelines = row.get("pipelines", {}) if isinstance(row, Mapping) else {}
        for name in PIPELINE_NAMES:
            pipeline = pipelines.get(name, {})
            events = pipeline.get("events", {})
            for metrics in events.values():
                f1 = metrics.get("f1")
                if isinstance(f1, int | float):
                    scores[name] += float(f1)
    return max(PIPELINE_NAMES, key=lambda name: scores[name])


def calculate_location_metrics(pairs: Iterable[MatchPair]) -> dict[str, float | str]:
    deletion_errors: list[float] = []
    freeze_ious: list[float] = []
    start_errors: list[float] = []
    end_errors: list[float] = []
    for pair in pairs:
        if not pair.matched:
            continue
        if pair.kind == "deletion":
            deletion_errors.append(float(abs(int(pair.predicted) - int(pair.actual))))
        elif pair.kind == "freeze":
            predicted = pair.predicted
            actual = pair.actual
            start_error = abs(predicted[0] - actual[0])
            end_error = abs(predicted[1] - actual[1])
            start_errors.append(float(start_error))
            end_errors.append(float(end_error))
            intersection = max(0, min(predicted[1], actual[1]) - max(predicted[0], actual[0]))
            union = max(predicted[1], actual[1]) - min(predicted[0], actual[0])
            freeze_ious.append(intersection / union if union > 0 else 0.0)

    def mean_or_na(values: list[float]) -> float | str:
        return sum(values) / len(values) if values else "N/A"

    return {
        "deletion_mae_frames": mean_or_na(deletion_errors),
        "freeze_mean_iou": mean_or_na(freeze_ious),
        "freeze_mean_start_error": mean_or_na(start_errors),
        "freeze_mean_end_error": mean_or_na(end_errors),
    }


def summarize_failures(failures: Iterable[EvaluationFailure]) -> tuple[dict[str, str], ...]:
    return tuple({"video": failure.video, "error": failure.error} for failure in failures)


def _event_maps(events: Iterable[object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for event in events:
        kind = str(
            getattr(
                getattr(event, "kind", EventKind.UNDETERMINED),
                "value",
                getattr(event, "kind", "undetermined"),
            )
        )
        if kind == "deletion":
            rows.append({"kind": "deletion", "frame": getattr(event, "frame", 0)})
        elif kind == "freeze":
            rows.append(
                {
                    "kind": "freeze",
                    "start_frame": getattr(event, "start_frame", 0),
                    "end_frame_exclusive": getattr(event, "end_frame_exclusive", 0),
                }
            )
    return rows


def _method_events(
    result: AnalysisResult,
    method: Method,
) -> tuple[
    list[dict[str, object]],
    list[dict[str, object]],
    list[dict[str, object]],
]:
    deletions = _event_maps(result.methods[method].deletion_events)
    freezes = _event_maps(result.shared.freeze_events)
    undetermined = _event_maps(result.shared.undetermined_intervals)
    return deletions, freezes, undetermined


def evaluate_video(
    video_path: Path,
    actual_events: Iterable[Mapping[str, object]],
    pipeline_names: Sequence[str] = PIPELINE_NAMES,
) -> dict[str, object]:
    started = time.perf_counter()
    failures: list[EvaluationFailure] = []
    try:
        result = analyze_video(video_path, DEFAULT_CONFIG, lambda progress: None, lambda: False)
        elapsed = time.perf_counter() - started
    except Exception as error:
        elapsed = time.perf_counter() - started
        failures.append(EvaluationFailure(video_path.name, str(error)))
        return {
            "video": video_path.name,
            "failures": summarize_failures(failures),
            "elapsed_s": elapsed,
            "analysis_fps": None,
        }

    actual = list(actual_events)
    method_metrics: dict[str, object] = {}
    pipeline_metrics: dict[str, object] = {}
    series = FeatureSeries(
        result.shared.diff,
        result.shared.ssim,
        {method: result.methods[method].motion for method in Method},
    )
    configs = candidate_configs()
    for pipeline in pipeline_names:
        config = configs[pipeline]
        detection = detect_events(series, result.video.pts_s, result.video.duration_s, config)
        predicted = [
            *_event_maps(detection.methods[Method.FARNEBACK].deletion_events),
            *_event_maps(detection.freeze_events),
        ]
        pairs = match_events(predicted, actual, 3, _event_maps(detection.undetermined_intervals))
        counts: dict[str, dict[str, int]] = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
        for kind in ("deletion", "freeze"):
            tp = sum(1 for pair in pairs if pair.kind == kind and pair.matched)
            predicted_count = sum(1 for row in predicted if _kind(row) == kind)
            actual_count = sum(1 for row in actual if _kind(row) == kind)
            counts[kind] = {
                "tp": tp,
                "fp": predicted_count - tp,
                "fn": actual_count - tp,
            }
        by_kind = {kind: calculate_metrics(**values) for kind, values in counts.items()}
        for kind in ("deletion", "freeze"):
            by_kind.setdefault(kind, calculate_metrics(0, 0, 0))
        pipeline_metrics[pipeline] = {
            "events": by_kind,
            **calculate_location_metrics(pairs),
            "evidence_insufficient_intervals": len(_event_maps(detection.undetermined_intervals)),
        }

    for method in Method:
        predicted_deletions, predicted_freezes, undetermined = _method_events(result, method)
        predicted = [*predicted_deletions, *predicted_freezes]
        pairs = match_events(predicted, actual, 3, undetermined)
        counts = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
        for kind in ("deletion", "freeze"):
            tp = sum(1 for pair in pairs if pair.kind == kind and pair.matched)
            predicted_count = sum(1 for row in predicted if _kind(row) == kind)
            actual_count = sum(1 for row in actual if _kind(row) == kind)
            counts[kind] = {
                "tp": tp,
                "fp": predicted_count - tp,
                "fn": actual_count - tp,
            }
        by_kind = {kind: calculate_metrics(**values) for kind, values in counts.items()}
        for kind in ("deletion", "freeze"):
            by_kind.setdefault(kind, calculate_metrics(0, 0, 0))
        method_metrics[str(method)] = {
            "events": by_kind,
            "flow_elapsed_s": result.methods[method].flow_elapsed_s,
        }

    return {
        "video": video_path.name,
        "failures": summarize_failures(failures),
        "elapsed_s": elapsed,
        "analysis_fps": result.timing.analysis_fps,
        "methods": method_metrics,
        "pipelines": pipeline_metrics,
        "hardware": platform.processor() or "unknown",
        "resolution": f"{result.video.width}x{result.video.height}",
    }


def evaluate_dataset(
    dataset_path: Path,
    split: str,
    output_path: Path,
    tune_report: Path | None = None,
) -> dict[str, object]:
    annotations = json.loads((dataset_path / "annotations.json").read_text(encoding="utf-8"))
    videos = [row for row in annotations["versions"] if row["split"] == split]
    failures: list[dict[str, str]] = []
    rows: list[dict[str, object]] = []
    successful_elapsed: list[float] = []
    modified_length_metrics: dict[str, dict[str, dict[str, dict[str, int]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0}))
    )
    pipeline_names: Sequence[str] = PIPELINE_NAMES
    if split == "test" and tune_report is not None:
        tune_document = json.loads(tune_report.read_text(encoding="utf-8"))
        selected = str(tune_document["selected_pipeline"])
        pipeline_names = (selected,)
    for row in videos:
        file_name = row["file"]
        if not file_name:
            continue
        result = evaluate_video(dataset_path / file_name, row["events"], pipeline_names)
        result["variant"] = row.get("variant", "")
        result["modified_length"] = row.get("modified_length", 0)
        result["is_low_discernibility"] = row.get("is_low_discernibility", False)
        rows.append(result)
        if result["failures"]:
            failures.extend(result["failures"])
        elif isinstance(result["elapsed_s"], float):
            successful_elapsed.append(result["elapsed_s"])

    normal_rows = [row for row in rows if row.get("variant") == "normal"]
    normal_false_positive_count = 0
    for row in normal_rows:
        if any(
            pipeline.get("events", {}).get(kind, {}).get("fp", 0) > 0
            for pipeline in row.get("pipelines", {}).values()
            for kind in ("deletion", "freeze")
        ):
            normal_false_positive_count += 1
    normal_false_positive_ratio = (
        normal_false_positive_count / len(normal_rows) if normal_rows else "N/A"
    )

    evidence_total = sum(
        pipeline.get("evidence_insufficient_intervals", 0)
        for row in rows
        for pipeline in row.get("pipelines", {}).values()
    )
    evidence_insufficient_ratio = evidence_total / len(rows) if rows else "N/A"

    for row in rows:
        length = str(row.get("modified_length", 0))
        for pipeline, pipeline_data in row.get("pipelines", {}).items():
            for kind, metrics in pipeline_data.get("events", {}).items():
                bucket = modified_length_metrics[length][pipeline][kind]
                for key in ("tp", "fp", "fn"):
                    bucket[key] += int(metrics.get(key, 0))

    by_modified_length: dict[str, dict[str, dict[str, dict[str, int | float | str]]]] = {}
    for length, pipelines in modified_length_metrics.items():
        by_modified_length[length] = {}
        for pipeline, kinds in pipelines.items():
            by_modified_length[length][pipeline] = {
                kind: calculate_metrics(**counts) for kind, counts in kinds.items()
            }

    report: dict[str, object] = {
        "schema_version": 1,
        "split": split,
        "seed": annotations["seed"],
        "hardware": platform.processor() or "unknown",
        "videos": rows,
        "failures": failures,
        "processing_elapsed_s": sum(successful_elapsed),
        "normal_false_positive_ratio": normal_false_positive_ratio,
        "evidence_insufficient_ratio": evidence_insufficient_ratio,
        "by_modified_length": dict(by_modified_length),
    }
    if split == "tune":
        selected = select_pipeline(report)
        report["selected_pipeline"] = selected
        report["selected_config"] = asdict(candidate_configs()[selected])
    output_path.mkdir(parents=True, exist_ok=True)
    (output_path / "evaluation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    with (output_path / "evaluation.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "video",
                "method",
                "kind",
                "tp",
                "fp",
                "fn",
                "precision",
                "recall",
                "f1",
                "elapsed_s",
            ],
        )
        writer.writeheader()
        for row in rows:
            for pipeline, pipeline_data in row.get("pipelines", {}).items():
                for kind, metrics in pipeline_data["events"].items():
                    writer.writerow(
                        {
                            "video": row["video"],
                            "method": pipeline,
                            "kind": kind,
                            **metrics,
                            "elapsed_s": row["elapsed_s"],
                        }
                    )
            for method, method_data in row.get("methods", {}).items():
                for kind, metrics in method_data["events"].items():
                    writer.writerow(
                        {
                            "video": row["video"],
                            "method": method,
                            "kind": kind,
                            **metrics,
                            "elapsed_s": row["elapsed_s"],
                        }
                    )
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="以固定小規模資料集評估影片事件偵測")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--split", choices=("tune", "test"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tune-report", type=Path, help="測試組使用的調參報告")
    args = parser.parse_args(argv)
    try:
        evaluate_dataset(args.dataset, args.split, args.output, args.tune_report)
    except (KeyError, FileNotFoundError, json.JSONDecodeError, OSError) as error:
        print(f"評估失敗：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
