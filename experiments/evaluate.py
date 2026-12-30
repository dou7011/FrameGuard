import argparse
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from config import DEFAULT_CONFIG
from detectors.analyzer import RETRY_ADVICE, AnalysisResult, analyze_video
from detectors.console import print_file_error, use_utf8_output
from detectors.errors import VideoError
from detectors.flow import ModelNotReadyError
from experiments.annotations import AnnotatedVideo, EvaluationError, load_annotated_videos
from experiments.files import hash_file
from experiments.measurement import MeasuredVideo, MeasurementCache
from experiments.output_folder import ANNOTATIONS_FILE
from experiments.pipelines import (
    FIXED_SETTINGS,
    PIPELINES_BY_CONDITION,
    Condition,
    LabeledVideo,
    Settings,
    detect,
)
from experiments.reasons import OUTPUT_FILE_ADVICE
from experiments.reports import Failure, ScoredVideo, write_reports
from experiments.scoring import match_events
from experiments.splits import Split
from experiments.tuning import TUNING_FILE, require_tuned_settings, tune_and_report

CACHE_FOLDER = "measurements"
CONDITION_NAMES = {
    Condition.UNSUPPRESSED_BOUNDARIES: "未抑制凍結邊界",
    Condition.MIN_HALF_SECOND: "凍結至少 0.5 秒",
}

Analyze = Callable[[Path], AnalysisResult]


class AnnotationMismatchError(Exception):
    pass


def analyze_with_product_config(path: Path) -> AnalysisResult:
    return analyze_video(path, DEFAULT_CONFIG, lambda progress: None, lambda: False)


def _describe_failure(error: Exception) -> str:
    if isinstance(error, OSError):
        return (
            f"無法讀寫檔案（{error.strerror or type(error).__name__}）。"
            "請確認影片仍在資料集資料夾、輸出資料夾可以寫入，再重新執行。"
        )
    if isinstance(error, RuntimeError):
        return f"光流計算失敗，分析未完成，原始錯誤見執行畫面。{RETRY_ADVICE}"
    return str(error)


def _require_annotated_content(version: AnnotatedVideo, path: Path) -> None:
    if hash_file(path) != version.sha256:
        raise AnnotationMismatchError(
            "影片內容與標註不同，檔案可能被換過或改過，請重新產生資料集。"
        )


def _measure_all(
    dataset_path: Path, versions: Sequence[AnnotatedVideo], cache: MeasurementCache
) -> tuple[list[tuple[AnnotatedVideo, MeasuredVideo]], list[Failure]]:
    measured: list[tuple[AnnotatedVideo, MeasuredVideo]] = []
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
            message = _describe_failure(error)
            failures.append(Failure(version, message))
            detail = f"（原始錯誤：{error}）" if isinstance(error, RuntimeError) else ""
            outcome = f"失敗：{message}{detail}"
        elapsed_s = time.perf_counter() - started
        print(f" {outcome}，累計 {elapsed_s:.0f} 秒", file=sys.stderr, flush=True)
    return measured, failures


def _score(version: AnnotatedVideo, measured: MeasuredVideo, settings: Settings) -> ScoredVideo:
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


def evaluate_dataset(
    dataset_path: Path,
    split: Split,
    output_path: Path,
    settings: Settings = FIXED_SETTINGS,
    analyze: Analyze = analyze_with_product_config,
    tuning_path: Path | None = None,
) -> dict[str, object]:
    seed, versions = load_annotated_videos(dataset_path, split)
    dataset_sha256 = hash_file(dataset_path / ANNOTATIONS_FILE)
    if tuning_path:
        if split != Split.TEST:
            raise EvaluationError("只有測試組需要核對調參結果，請移除 --tuning。")
        require_tuned_settings(tuning_path, dataset_sha256, settings)
    elif split == Split.TEST:
        print("注意：沒有核對門檻是否來自調參組，可用 --tuning 指定 tuning.json。", file=sys.stderr)
    output_path.mkdir(parents=True, exist_ok=True)
    cache = MeasurementCache(output_path / CACHE_FOLDER, analyze)
    measured, failures = _measure_all(dataset_path, versions, cache)
    if split == Split.TUNE:
        labeled = [LabeledVideo(video, version.events) for version, video in measured]
        settings = tune_and_report(
            labeled, len(failures), settings, dataset_sha256, output_path / TUNING_FILE
        )
    videos = [_score(version, video, settings) for version, video in measured]
    metrics, timing = write_reports(
        output_path, seed, split, settings, videos, failures, bool(tuning_path)
    )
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
